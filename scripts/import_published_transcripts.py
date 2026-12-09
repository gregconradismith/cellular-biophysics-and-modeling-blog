"""Import only published canonical narration and sanitized timing data.

Run with --source-root pointing to the separate private instructor checkout.
No audio, slides, private history or raw publication records are exported.
"""
import argparse, hashlib, json, re, subprocess
from pathlib import Path

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--source-root',type=Path,required=True)
args=parser.parse_args()
root=Path(__file__).resolve().parents[1]
source=args.source_root.resolve()
ledger=json.loads((source/'tools/narration-opening/delivery-status.json').read_text())
lectures=json.loads((root/'content/lectures.json').read_text())
deliveries={str(row['lecture']):row for row in ledger['lectures']}
records=[]
for lecture in lectures:
    identifier=lecture['id']; delivery=deliveries[identifier]
    directory=source/delivery['opening_delivery']
    publication=json.loads((directory/'publication.json').read_text())
    assert publication['status']=='published_and_blackboard_linked'
    assert delivery['new_youtube_url'].rsplit('/',1)[-1]==lecture['youtube_id']
    manuscripts=list(directory.glob('*narration.txt')); assert len(manuscripts)==1
    manuscript=manuscripts[0]; raw=manuscript.read_bytes()
    digest=hashlib.sha256(raw).hexdigest()
    assert digest==publication['complete_transcript_sha256'],identifier
    text=raw.decode('utf-8')
    headings=list(re.finditer(r'^=== (OPENING|PAGE\s+(\d+)) \| (.*?) ===\s*$',text,re.M))
    timeline_path=directory/'output/slide-timings.json'
    timeline=json.loads(timeline_path.read_text())
    assert [int(h[2] or 0) for h in headings]==[t.get('pdf_page',0) for t in timeline]
    sections=[]
    for index,(heading,timing) in enumerate(zip(headings,timeline)):
        end=headings[index+1].start() if index+1<len(headings) else len(text)
        paragraphs=[p.strip() for p in re.split(r'\n\s*\n',text[heading.end():end].strip()) if p.strip()]
        sections.append({'page':int(heading[2] or 0),'title':heading[3],
                         'start_seconds':int(timing['start_seconds']),
                         'duration_seconds':timing['duration_seconds'],
                         'narrated':timing.get('narrated',True),'paragraphs':paragraphs})
    assert sections[0]['page']==0 and sections[0]['start_seconds']==0
    assert all(s['start_seconds']<publication['duration_seconds'] for s in sections)
    stem='lecture'+identifier
    (root/'content/transcripts'/f'{stem}.txt').write_bytes(raw)
    (root/'content/transcripts'/f'{stem}-sections.json').write_text(json.dumps(sections,ensure_ascii=False,indent=2)+'\n')
    lecture['study_route']=lecture['study_route'] or '/lectures/lecture-'+identifier.lower()+'/'
    records.append({'lecture':identifier,'canonical_file':f'content/transcripts/{stem}.txt',
                    'canonical_sha256':digest,'sections_file':f'content/transcripts/{stem}-sections.json',
                    'sections_sha256':hashlib.sha256((root/'content/transcripts'/f'{stem}-sections.json').read_bytes()).hexdigest(),
                    'section_count':len(sections),'source_manuscript':str(manuscript.relative_to(source)),
                    'source_timeline_sha256':hashlib.sha256(timeline_path.read_bytes()).hexdigest(),
                    'youtube_id':lecture['youtube_id'],'duration_seconds':publication['duration_seconds']})
(root/'content/lectures.json').write_text(json.dumps(lectures,ensure_ascii=False,indent=2)+'\n')
(root/'docs/transcript-import.json').write_text(json.dumps({'source_repository':'nsci-apsc351-cellular-biophysics-and-modeling-instructor',
    'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip(),
    'selection':'Published with-opening canonical manuscripts and sanitized section timings only.',
    'lectures':records},ensure_ascii=False,indent=2)+'\n')
print(f'Imported {len(records)} published manuscripts; {sum(r["section_count"] for r in records)} sections.')
