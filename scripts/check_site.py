"""Check generated links, public asset boundaries and narration fidelity."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote,urljoin
from collections import Counter
import json,re,hashlib,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'dist';failures=[];references=0
SITE=json.loads((ROOT/'content/site.json').read_text())
SITE_PATH=urlsplit(SITE['url']).path.rstrip('/')+'/'
class Page(HTMLParser):
    def __init__(self):super().__init__();self.links=[];self.ids=set();self.headings=0;self.meta={};self.title=[];self.in_title=False;self.anchors=[];self.canonicals=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='title':self.in_title=True
        if tag=='meta':self.meta.setdefault(a.get('name') or a.get('property'),[]).append(a.get('content'))
        if tag=='a':self.anchors.append(a)
        if tag=='link' and a.get('rel')=='canonical':self.canonicals.append(a.get('href'))
        if 'id' in a:self.ids.add(a['id'])
        if tag=='h1':self.headings+=1
        for key in ('src','href','action'):
            if a.get(key):self.links.append(a[key])
    def handle_data(self,data):
        if self.in_title:self.title.append(data)
    def handle_endtag(self,tag):
        if tag=='title':self.in_title=False
parsers={}
for path in OUT.rglob('*.html'):
    p=Page();p.feed(path.read_text());parsers[path]=p
    if p.headings!=1:failures.append(f'{path}: expected one h1, got {p.headings}')
# Published previews use per-page source metadata and permanent absolute URLs.
descriptions=[]
for path,parser in parsers.items():
    title=''.join(parser.title)
    description=parser.meta['description'];assert len(description)==1 and description[0]
    descriptions.append(description[0])
    assert parser.meta['og:title']==[title]
    assert parser.meta['og:description']==description
    assert parser.meta['og:url']==parser.canonicals and len(parser.canonicals)==1
    assert parser.meta['og:type']==['website'] and parser.meta['og:site_name']==[SITE['title']]
    assert parser.meta['og:image']==[SITE['url']+'/theme/assets/course-banner.jpeg']
    assert parser.meta['og:image:alt']==['Cellular Biophysics and Modeling course banner']
    relative=path.relative_to(OUT).as_posix()
    route='/' if relative=='index.html' else '/'+relative.removesuffix('index.html')
    assert parser.canonicals==[SITE['url']+route],path
assert len(set(descriptions))==len(parsers)
assert ''.join(parsers[OUT/'index.html'].title)==SITE['title']+' | NSCI/APSC 351'
assert (OUT/'theme/assets/course-banner.jpeg').is_file()
reading_name_checks=0
def check_reading_names(entry,citation):
    global reading_name_checks
    links=re.search(r'<span class="reading-links">(.*?)</span>',entry,re.S)
    assert links
    parser=Page();parser.feed(links[1])
    for link in parser.anchors:
        assert link.get('aria-label')==link['title']+' — '+citation,link
        reading_name_checks+=1
# Only the homepage retains the full phone masthead; all pages remain static HTML.
for path in parsers:
    expected = 'home-page' if path == OUT/'index.html' else 'interior-page'
    assert f'<body class="{expected}"' in path.read_text(), path
reading_html=(OUT/'readings/index.html').read_text()
bibliography_html=(OUT/'bibliography/index.html').read_text()
assert 'Reading list: All units · All readings and resources · 158 entries.' in reading_html
assert 'Bibliography: All authors and titles · 118 of 118 works and resources.' in bibliography_html
assert 'id="reading-print-summary"' in reading_html and 'id="bibliography-print-summary"' in bibliography_html
for path,p in parsers.items():
    for raw in p.links:
        u=urlsplit(raw)
        if u.scheme or u.netloc:continue
        references+=1
        if u.path.startswith('/'):
            if not u.path.startswith(SITE_PATH):failures.append(f'Outside course base path: {raw}');continue
            target=(OUT/unquote(u.path[len(SITE_PATH):])).resolve()
        else:
            target=(path.parent/unquote(u.path)).resolve() if u.path else path
        if OUT.resolve() not in target.parents and target!=OUT.resolve():failures.append(f'Escapes output: {raw}');continue
        if target.is_dir():target=target/'index.html'
        if not target.exists():failures.append(f'Missing {raw} in {path.relative_to(OUT)}')
        elif u.fragment and target in parsers and unquote(u.fragment) not in parsers[target].ids:failures.append(f'Missing fragment {raw}')
# A root-level 404 check alone misses links resolved at a mistyped nested URL.
error_links=parsers[OUT/'404.html'].links
for missing in ('missing-page','lectures/missing-page/','units/3/missing/deeper.html'):
    request_url=SITE['url']+'/'+missing
    for raw in error_links:
        if raw.startswith('#'):continue  # The error document's own skip-link fragment.
        parsed=urlsplit(raw)
        if parsed.scheme or parsed.netloc:continue
        resolved=urlsplit(urljoin(request_url,raw))
        assert parsed.path.startswith(SITE_PATH), f'404 link depends on requested depth: {raw}'
        assert resolved.path.startswith(SITE_PATH) and resolved.path[len(SITE_PATH):]==parsed.path[len(SITE_PATH):]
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
from html import escape
imports=json.loads((ROOT/'docs/transcript-import.json').read_text())['lectures']
resources=json.loads((ROOT/'content/resources.json').read_text())
primer=json.loads((ROOT/'content/primer-access.json').read_text())
section_count=0
for lecture,record in zip(lectures,imports):
    identifier=lecture['id']; assert record['lecture']==identifier
    stem='lecture'+identifier
    manuscript=ROOT/record['canonical_file']
    assert hashlib.sha256(manuscript.read_bytes()).hexdigest()==record['canonical_sha256']
    assert (OUT/'downloads'/f'{stem}-narration.txt').read_bytes()==manuscript.read_bytes()
    section_file=ROOT/record['sections_file']
    assert hashlib.sha256(section_file.read_bytes()).hexdigest()==record['sections_sha256']
    sections=json.loads(section_file.read_text()); section_count+=len(sections)
    assert len(sections)==record['section_count']
    headers=list(re.finditer(r'^=== (OPENING|PAGE\s+(\d+)) \| (.*?) ===\s*$',manuscript.read_text(),re.M))
    assert len(headers)==len(sections)
    text=(OUT/lecture['study_route'].strip('/')/'index.html').read_text()
    for index,(heading,section) in enumerate(zip(headers,sections)):
        end=headers[index+1].start() if index+1<len(headers) else len(manuscript.read_text())
        paragraphs=[p.strip() for p in re.split(r'\n\s*\n',manuscript.read_text()[heading.end():end].strip()) if p.strip()]
        assert section['page']==int(heading[2] or 0) and section['title']==heading[3]
        assert section['paragraphs']==paragraphs
        assert all('<p>'+escape(p)+'</p>' in text for p in paragraphs)
        assert f'&amp;t={section["start_seconds"]}s' in text
        assert f'data-start-seconds="{section["start_seconds"]}"' in text
        assert f'class="video-external" href="https://www.youtube.com/watch?v={lecture["youtube_id"]}&amp;t={section["start_seconds"]}s"' in text
        assert section['start_seconds']<record['duration_seconds']
    assert lecture['slides_url'] in text and lecture['youtube_id'] in text
    caption=ROOT/'content/captions'/f'{stem}.srt'
    assert (OUT/'downloads'/f'{stem}.srt').read_bytes()==caption.read_bytes()
    assert f'downloads/{stem}.srt' in text and 'Student PDFs · Blackboard' in text
    assert 'separate repository access' in text
    assert 'Fall 2026' in text
    assert lecture['slides_pages']==len(sections)-1
    for reading in resources[identifier]['core_readings']+resources[identifier]['recommended_readings']+resources[identifier].get('optional_resources',[])+resources[identifier].get('additional_originals',[]):
        if reading.get('doi_url','').startswith('https://doi.org/'+primer['doi']):
            doi=reading['doi_url'].removeprefix('https://doi.org/')
            chapter=re.search(r'Chapter (\d+):',reading['citation'])
            key=chapter[1] if chapter else 'preface' if 'Preface' in reading['citation'] else None
            expected=primer['chapters'][key]['doi'] if key else doi
            # Check this reading's own links, including supplemental chapter notes.
            entry=next(li for li in re.findall(r'<li\b[^>]*>(.*?)</li>',text,re.S) if escape(reading['citation']) in li)
            assert primer['catalog_url'] in entry and primer['institution_doi_base']+expected in entry
            assert 'href="'+escape(reading['doi_url'])+'"' not in entry
        if reading.get('public_full_text_url'):
            entry=next(li for li in re.findall(r'<li\b[^>]*>(.*?)</li>',text,re.S) if escape(reading['citation']) in li)
            assert f'href="{escape(reading["public_full_text_url"])}"' in entry
            assert '[Full text]' in entry and 'aria-label="'+escape('Public full text (unannotated) — '+reading['citation'])+'"' in entry
        if not reading.get('pdf_url'):continue
        assert reading['pdf_url'].startswith('https://github.com/gregconradismith/cellular-biophysics-and-modeling-private/blob/main/')
        assert escape(reading['pdf_url']) in text
        if reading.get('doi_url') and not reading['doi_url'].startswith('https://doi.org/'+primer['doi']):assert escape(reading['doi_url']) in text
    assert 'aria-label="On this lecture page"' in text
    for target in ('lecture-video','lecture-readings','lecture-transcript'):
        assert f'href="#{target}"' in text and f'id="{target}" tabindex="-1"' in text
    assert 'id="site-navigation"' in text and 'Unit 1' in text and 'Unit 3' in text
assert len(resources)==len(lectures)==len(imports)==24
# Search links are generated in JSON rather than HTML; check their destinations too.
search_index=json.loads((OUT/'search-index.json').read_text())
passage_routes=[]
lecture_units={l['study_route']:l['unit'] for l in lectures}
for row in search_index:
    route=urlsplit(row['route'])
    target=OUT/route.path.strip('/')/'index.html' if route.path!='/' else OUT/'index.html'
    assert target in parsers, f'Missing search page: {row["route"]}'
    if route.fragment:assert unquote(route.fragment) in parsers[target].ids, f'Missing search passage: {row["route"]}'
    assert row.get('unit') in (None,1,2,3), f'Invalid search unit: {row["route"]}'
    if route.path in lecture_units:assert row['unit']==lecture_units[route.path], f'Wrong lecture unit: {row["route"]}'
    if row.get('kind')=='transcript':passage_routes.append(row['route'])
reading_rows=[row for row in search_index if row.get('kind')=='reading']
expected_readings=[(l,r) for l in lectures for group in ('core_readings','optional_resources','recommended_readings','additional_originals') for r in resources[l['id']].get(group,[])]
assert len(reading_rows)==len(expected_readings)==158
assert len({r['reading_id'] for _,r in expected_readings})==len(expected_readings)
reading_html=(OUT/'readings/index.html').read_text()
assert 'id="reading-index" tabindex="-1"' in reading_html
assert reading_html.count('href="#reading-index"')==25
# Required-only view follows the catalog's original first (core) group.
assert 'id="reading-filters" hidden' in reading_html
assert 'id="required-readings-only" type="checkbox"' in reading_html
assert 'id="reading-unit"' in reading_html
assert reading_html.count('class="reading-lecture"')==25
for lecture in lectures:
    assert f'class="reading-lecture" data-reading-unit="{lecture["unit"]}" id="lecture-{lecture["id"].lower()}"' in reading_html
assert 'class="reading-lecture" data-reading-unit="3" id="lecture-19c"' in reading_html
for lecture,reading in expected_readings:
    required = reading in resources[lecture['id']]['core_readings']
    value = 'true' if required else 'false'
    group = next(group for group in re.findall(r'<section class="reading-group"[^>]*>.*?</section>',reading_html,re.S) if f'id="{reading["reading_id"]}"' in group)
    assert f'data-reading-required="{value}"' in group
assert sum(len(value['core_readings']) for value in resources.values())==62
assert 'id="search-type" name="type"' in (OUT/'search/index.html').read_text()
assert len([row for row in search_index if row.get('kind')=='lecture'])==25
for lecture,reading in expected_readings:
    identifier=reading['reading_id'];assert re.fullmatch(r'reading-[a-z0-9-]+',identifier)
    row=next(row for row in reading_rows if row['reading_id']==identifier)
    assert row['route']=='/readings/#'+identifier and row['lecture_id']==lecture['id'] and row['unit']==lecture['unit']
    assert reading['citation'] in row['title'] and reading['citation'] in row['text']
    resource=resources[lecture['id']]
    expected_category=next(label for label,group in [(resource['core_label'],resource['core_readings']),('Resources (optional)',resource.get('optional_resources',[])),(resource.get('recommended_label','Recommended reading and full articles'),resource['recommended_readings']),('Additional materials (unannotated originals)',resource.get('additional_originals',[]))] if reading in group)
    assert row['reading_category']==expected_category
    assert reading_html.count(f'id="{identifier}"')==1
    lecture_html=(OUT/lecture['study_route'].strip('/')/'index.html').read_text()
    assert lecture_html.count(f'id="{identifier}"')==1
    for html in (reading_html,lecture_html):
        entry=next(li for li in re.findall(r'<li\b[^>]*>.*?</li>',html,re.S) if f'id="{identifier}"' in li)
        check_reading_names(entry,reading['citation'])
# The author view must cover every assignment exactly once without merging editions.
bibliography=json.loads((ROOT/'content/bibliography.json').read_text())['works']
bib_html=(OUT/'bibliography/index.html').read_text()
all_reading_ids={record['reading_id'] for _,record in expected_readings}
assert Counter(identifier for work in bibliography for identifier in work['reading_ids'])==Counter(all_reading_ids)
assert len({work['id'] for work in bibliography})==len(bibliography)
by_reading={record['reading_id']:lecture for lecture,record in expected_readings}
for work in bibliography:
    assert bib_html.count(f'id="{work["id"]}"')==1
    entry=next(item for item in re.findall(r'<li\b[^>]*>.*?</li>',bib_html,re.S) if f'id="{work["id"]}"' in item)
    assert escape(work['citation']) in entry
    check_reading_names(entry,work['citation'])
    assert f'data-bibliography-text="{escape((work["sort_author"] or "") + " " + work["citation"])}"' in entry
    primer_records=[reading for _,reading in expected_readings if reading['reading_id'] in work['reading_ids'] and reading.get('doi_url','').startswith('https://doi.org/'+primer['doi'])]
    if primer_records:
        assert primer['catalog_url'] in entry and primer['institution_doi_base'] in entry
        assert '[SWEM]' in entry and '[Chapter]' in entry
    assigned={by_reading[identifier]['id'] for identifier in work['reading_ids']}
    assert len(re.findall(r'<a href="[^"]*readings/#',entry))==len(assigned)
    for lecture_id in assigned:
        candidates=[identifier for identifier in work['reading_ids'] if by_reading[identifier]['id']==lecture_id]
        assert any(f'readings/#{identifier}"' in entry for identifier in candidates)
        assert f'>Lecture {lecture_id}</a>' in entry
assert next(work for work in bibliography if 'reading-10-2' in work['reading_ids'])['reading_ids']==['reading-10-2','reading-15-2']
assert 'reading-17a-1' not in next(work for work in bibliography if 'reading-10-2' in work['reading_ids'])['reading_ids']
assert not any(row['route']=='/bibliography/' for row in search_index), 'Citations already have individual search hits'
assert 'bibliography/' in reading_html and 'readings/' in bib_html
assert 'id="bibliography-filter"' in bib_html and 'aria-label="Filter bibliography" hidden' in bib_html
assert 'id="bibliography-filter-status" role="status"' in bib_html
assert bib_html.count('data-bibliography-entry')==len(bibliography)
for html in (reading_html,bib_html):
    assert html.count('data-print-list')==1
    assert '<button type="button" class="reading-print-button" data-print-list>Print / Save PDF</button>' in html
    assert 'Prints the current selection. Choose Save as PDF in the print dialog.' in html
for lecture in lectures:
    parser=parsers[OUT/lecture['study_route'].strip('/')/'index.html']
    assert 'Lecture '+lecture['id']+': '+lecture['title'] in parser.meta['description'][0]
models_html=(OUT/'models/index.html').read_text()
for lecture in lectures:
    for reading in resources[lecture['id']].get('optional_resources',[]):
        if reading.get('source_title'):assert escape(reading['source_url']) in models_html
expected_passage_routes=[l['study_route']+f'#section-{s["page"]}' for l in lectures for s in json.loads((ROOT/'content/transcripts'/f'lecture{l["id"]}-sections.json').read_text())]
assert Counter(passage_routes)==Counter(expected_passage_routes), 'Search must cover every canonical passage exactly once'
for row in json.loads((ROOT/'docs/provenance.json').read_text())['assets']:
    path=ROOT/row['file'];assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256']
for path in parsers:
    s=path.read_text()
    assert escape(primer['catalog_url']) in s, f'Missing textbook library route: {path}'
    assert not re.search(r'href="https://doi.org/10.1017/9780511793905',s), f'Unproxied primer link: {path}'
    if any(word in s for word in ('@@BASE@@','wp-login.php','api_key','wp-admin/','password-protected')):failures.append(f'Unresolved or prohibited markup: {path}')
report={'status':'passed' if not failures else 'failed','html_routes':len(parsers),'local_html_references_checked':references,'lecture_video_ids_verified':24,'complete_study_pages_verified':len(lectures),'canonical_transcript_sections_verified':section_count,'search_passage_destinations_verified':len(passage_routes),'canonical_download_bytes_exact':True,'page_metadata_verified':len(parsers),'reading_link_names_verified':reading_name_checks,'print_actions_verified':2,'public_reading_pdfs':0,'all_manifest_asset_hashes_match':True,'failures':failures}
(ROOT/'docs/validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2));raise SystemExit(bool(failures))
