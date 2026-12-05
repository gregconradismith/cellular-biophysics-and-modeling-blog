"""Check generated links, public asset boundaries and narration fidelity."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
from collections import Counter
import json,re,hashlib,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'dist';failures=[];references=0
class Page(HTMLParser):
    def __init__(self):super().__init__();self.links=[];self.ids=set();self.headings=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.add(a['id'])
        if tag=='h1':self.headings+=1
        for key in ('src','href'):
            if a.get(key):self.links.append(a[key])
parsers={}
for path in OUT.rglob('*.html'):
    p=Page();p.feed(path.read_text());parsers[path]=p
    if p.headings!=1:failures.append(f'{path}: expected one h1, got {p.headings}')
for path,p in parsers.items():
    for raw in p.links:
        u=urlsplit(raw)
        if u.scheme or u.netloc:continue
        references+=1;target=(path.parent/unquote(u.path)).resolve() if u.path else path
        if OUT.resolve() not in target.parents and target!=OUT.resolve():failures.append(f'Escapes output: {raw}');continue
        if target.is_dir():target=target/'index.html'
        if not target.exists():failures.append(f'Missing {raw} in {path.relative_to(OUT)}')
        elif u.fragment and target in parsers and unquote(u.fragment) not in parsers[target].ids:failures.append(f'Missing fragment {raw}')
for path in OUT.rglob('*.css'):
    for raw in re.findall(r'url\(([^)]+)\)',path.read_text()):
        raw=raw.strip('\"\' ')
        if raw.startswith('data:'):continue
        u=urlsplit(raw)
        if not u.scheme and not (path.parent/unquote(u.path)).exists():failures.append(f'Missing CSS asset {raw}')
for path in OUT.rglob('*'):
    if path.is_file() and path.suffix.lower() in ('.pdf','.key','.docx','.wav','.mp3','.mp4','.m4a','.zip','.gz','.csv'):failures.append(f'Unexpected non-public/production payload: {path}')
for name in ('feed.xml','sitemap.xml'):ET.parse(OUT/name)
lectures=json.loads((ROOT/'content/lectures.json').read_text());assert len(lectures)==24 and len({x['youtube_id'] for x in lectures})==24
assert all(re.fullmatch('[A-Za-z0-9_-]{11}',x['youtube_id']) and x['blackboard_url'].startswith('https://blackboard.wm.edu/ultra/') for x in lectures)
assert hashlib.sha256((OUT/'downloads/lecture3-narration.txt').read_bytes()).hexdigest()==hashlib.sha256((ROOT/'content/transcripts/lecture3.txt').read_bytes()).hexdigest()
sections=json.loads((ROOT/'content/transcripts/lecture3-sections.json').read_text());text=(OUT/'lectures/compartment-modeling/index.html').read_text()
from html import escape
for section in sections:
    assert all('<p>'+escape(p)+'</p>' in text for p in section['paragraphs'])
    assert f'&amp;t={section["start_seconds"]}s' in text
for row in json.loads((ROOT/'docs/provenance.json').read_text())['assets']:
    path=ROOT/row['file'];assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256']
for path in parsers:
    s=path.read_text()
    if any(word in s for word in ('@@BASE@@','wp-login.php','api_key','wp-admin/','password-protected')):failures.append(f'Unresolved or prohibited markup: {path}')
report={'status':'passed' if not failures else 'failed','html_routes':len(parsers),'local_html_references_checked':references,'lecture_video_ids_verified':24,'canonical_transcript_sections_verified':len(sections),'canonical_download_bytes_exact':True,'public_reading_pdfs':0,'all_manifest_asset_hashes_match':True,'failures':failures}
(ROOT/'docs/validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2));raise SystemExit(bool(failures))
