"""Check generated links, public asset boundaries and narration fidelity."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote,urljoin
from collections import Counter
import json,re,hashlib,xml.etree.ElementTree as ET
from bibliography_citations import load_bibliography
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'dist';failures=[];references=0
SITE=json.loads((ROOT/'content/site.json').read_text())
SITE_PATH=urlsplit(SITE['url']).path.rstrip('/')+'/'
lectures=json.loads((ROOT/'content/lectures.json').read_text())
assigned=json.loads((ROOT/'content/assigned-talks.json').read_text())
resources=json.loads((ROOT/'content/resources.json').read_text())
resources[assigned['id']]={
    'core_label':'Required reading','core_readings':[],
    'recommended_label':'Recommended reading (optional companions to the talks)',
    'recommended_readings':assigned['recommended_readings'],
}
course_sequence=[]
for lecture in lectures:
    course_sequence.append(lecture)
    if lecture['id']=='19B':course_sequence.append(assigned)
bibliography=load_bibliography(ROOT)
silent_rows=json.loads((ROOT/'content/transcript-silence.json').read_text())['sections']
silent_sections={(row['lecture_id'],row['page']):row for row in silent_rows}
assert len(silent_rows)==len(silent_sections)==23
assert all(row['narrated'] is False and row['page']>0 and row['silent_seconds']>0 for row in silent_rows)
silent_labels_checked=set()
blackboard_first_reading_pairs=0
expected_readings=[(l,r) for l in course_sequence for group in ('core_readings','optional_resources','recommended_readings','additional_originals') for r in resources[l['id']].get(group,[])]
assert len(expected_readings)==160 and len(bibliography)==120
assert len(course_sequence)==25 and len(lectures)==24
assert len({l['youtube_id'] for l in lectures})==24

class Page(HTMLParser):
    def __init__(self):super().__init__();self.links=[];self.ids=set();self.headings=0;self.meta={};self.title=[];self.in_title=False;self.anchors=[];self.canonicals=[];self.submenus=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='title':self.in_title=True
        if tag=='meta':self.meta.setdefault(a.get('name') or a.get('property'),[]).append(a.get('content'))
        if tag=='a':self.anchors.append(a)
        if tag=='ul' and 'sub-menu' in a.get('class','').split():self.submenus.append(a)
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
# All submenu targets have stable, unique IDs for runtime expansion controls.
expected_submenu_ids={'submenu-home','submenu-unit-1','submenu-unit-2','submenu-unit-3','submenu-resources'}
for path,parser in parsers.items():
    assert Counter(menu.get('id') for menu in parser.submenus)==Counter(expected_submenu_ids),path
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
# Every page represented in the course menu identifies its own link. This
# covers the About/Resources children and preserves the existing home, unit,
# and lecture indicators without changing menu labels or destinations.
menu_routes=['/','/course/','/resources/','/readings/','/bibliography/','/videos/','/models/','/search/']
menu_routes += [f'/units/{unit["id"]}/' for unit in SITE['units']]
menu_routes += [lecture['study_route'] for lecture in lectures]+[assigned['study_route']]
for route in menu_routes:
    path=OUT/route.lstrip('/')/'index.html'
    navigation=re.search(r'<nav\b[^>]*\bid="site-navigation"[^>]*>.*?</nav>',path.read_text(),re.S)
    assert navigation, f'Missing main navigation on {route}'
    parser=Page();parser.feed(navigation[0])
    current=[anchor for anchor in parser.anchors if anchor.get('aria-current')=='page']
    assert len(current)==1, f'Expected exactly one current menu link on {route}: {current}'
    assert urljoin(SITE['url']+route,current[0]['href'])==SITE['url']+route, (route,current[0])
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
assert f'Reading list: All units · All readings and resources · {len(expected_readings)+1} entries.' in reading_html
assert f'Bibliography: All authors and titles · {len(bibliography)} of {len(bibliography)} works and resources.' in bibliography_html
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
assert len(lectures)==24 and len({x['youtube_id'] for x in lectures})==24
assert all(re.fullmatch('[A-Za-z0-9_-]{11}',x['youtube_id']) and x['blackboard_url'].startswith('https://blackboard.wm.edu/ultra/') for x in lectures)
from html import escape
imports=json.loads((ROOT/'docs/transcript-import.json').read_text())['lectures']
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
        fragment=re.search(r'<details\b[^>]*id="section-'+str(section['page'])+r'".*?</details>',text,re.S)
        assert fragment, (identifier,section['page'])
        is_silent=(identifier,section['page']) in silent_sections
        assert is_silent == (not paragraphs), (identifier,section['page'])
        assert fragment[0].count('<p class="transcript-silence">No spoken narration</p>')==int(is_silent)
        if is_silent:silent_labels_checked.add((identifier,section['page']))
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
        assert reading['pdf_url'].startswith('https://github.com/gregconradismith/nsci-apsc351-cellular-biophysics-and-modeling-private/blob/main/')
        assert escape(reading['pdf_url']) in text
        if reading.get('doi_url') and not reading['doi_url'].startswith('https://doi.org/'+primer['doi']):assert escape(reading['doi_url']) in text
    assert 'aria-label="On this lecture page"' in text
    for target in ('lecture-video','lecture-readings','lecture-transcript'):
        assert f'href="#{target}"' in text and f'id="{target}" tabindex="-1"' in text
    assert 'id="site-navigation"' in text and 'Unit 1' in text and 'Unit 3' in text
assert len(resources)==len(course_sequence)==25 and len(lectures)==len(imports)==24
# Search links are generated in JSON rather than HTML; check their destinations too.
search_index=json.loads((OUT/'search-index.json').read_text())
passage_routes=[]
lecture_units={l['study_route']:l['unit'] for l in course_sequence}
for row in search_index:
    route=urlsplit(row['route'])
    target=OUT/route.path.strip('/')/'index.html' if route.path!='/' else OUT/'index.html'
    assert target in parsers, f'Missing search page: {row["route"]}'
    if route.fragment:assert unquote(route.fragment) in parsers[target].ids, f'Missing search passage: {row["route"]}'
    assert row.get('unit') in (None,1,2,3), f'Invalid search unit: {row["route"]}'
    if route.path in lecture_units:assert row['unit']==lecture_units[route.path], f'Wrong lecture unit: {row["route"]}'
    if row.get('kind')=='transcript':passage_routes.append(row['route'])
reading_rows=[row for row in search_index if row.get('kind')=='reading']
assert len(reading_rows)==len(expected_readings)==160
assert len({r['reading_id'] for _,r in expected_readings})==len(expected_readings)
reading_html=(OUT/'readings/index.html').read_text()
assert 'id="reading-index" tabindex="-1"' in reading_html
assert reading_html.count('href="#reading-index"')==len(course_sequence)
# Required-only view follows the catalog's original first (core) group.
assert 'id="reading-filters" hidden' in reading_html
assert 'id="required-readings-only" type="checkbox"' in reading_html
assert 'id="reading-unit"' in reading_html
assert reading_html.count('class="reading-lecture"')==len(course_sequence)
assert silent_labels_checked==set(silent_sections)
assert sum(path.read_text().count('<p class="transcript-silence">No spoken narration</p>') for path in parsers)==23
for lecture in course_sequence:
    assert f'class="reading-lecture" data-reading-unit="{lecture["unit"]}" id="lecture-{lecture["id"].lower()}"' in reading_html
assert 'class="reading-lecture" data-reading-unit="3" id="lecture-19c"' in reading_html
# Required viewing is one separate resource entry, preserving the existing
# reading/resource catalog and search denominator and the existing required-only mechanism.
viewing_id = 'required-viewing-' + assigned['id'].lower()
viewing_group = next(group for group in re.findall(r'<section class="reading-group"[^>]*>.*?</section>', reading_html, re.S) if f'id="{viewing_id}"' in group)
assert 'data-reading-required="true"' in viewing_group and '<h3>Required viewing</h3>' in viewing_group
assert viewing_group.count('<li ')==1 and 'Sherman and Connors talks' in viewing_group
assert any(urlsplit(anchor['href']).path.endswith(assigned['study_route']) and urlsplit(anchor['href']).fragment=='required-talks' for anchor in parsers[OUT/'readings/index.html'].anchors)
assert 'id="required-readings-only" type="checkbox"> Required only</label>' in reading_html
for lecture,reading in expected_readings:
    required = reading in resources[lecture['id']]['core_readings']
    value = 'true' if required else 'false'
    group = next(group for group in re.findall(r'<section class="reading-group"[^>]*>.*?</section>',reading_html,re.S) if f'id="{reading["reading_id"]}"' in group)
    assert f'data-reading-required="{value}"' in group
assert sum(len(value['core_readings']) for value in resources.values())==62
assert 'id="search-type" name="type"' in (OUT/'search/index.html').read_text()
assert len([row for row in search_index if row.get('kind')=='lecture'])==len(course_sequence)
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
        # Direct course files are attached to the individual citation, while
        # private originals, summaries and source/library routes remain intact.
        for key,label in [('blackboard_pdf_url','Bb PDF'),('blackboard_summary_pdf_url','Bb Summary')]:
            if reading.get(key):
                assert reading[key].startswith('https://blackboard.wm.edu/bbcswebdav/'),reading
                assert re.search(r'<a href="'+re.escape(escape(reading[key]))+r'"[^>]*>\['+re.escape(label)+r'\]</a>',entry),reading
        for course_key,private_key in [('blackboard_pdf_url','pdf_url'),('blackboard_summary_pdf_url','summary_pdf_url')]:
            if reading.get(course_key) and reading.get(private_key):
                assert entry.index('href="'+escape(reading[course_key])+'"') < entry.index('href="'+escape(reading[private_key])+'"'),identifier
                blackboard_first_reading_pairs+=1
        for key in ('pdf_url','summary_pdf_url','source_url','publisher_url','public_full_text_url'):
            if reading.get(key):assert f'href="{escape(reading[key])}"' in entry,(identifier,key)
        if reading.get('doi_url') and not reading['doi_url'].startswith('https://doi.org/'+primer['doi']):
            assert f'href="{escape(reading["doi_url"])}"' in entry

# The author view must cover every assignment exactly once without merging editions.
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
    assigned_lectures={by_reading[identifier]['id'] for identifier in work['reading_ids']}
    assert len(re.findall(r'<a href="[^"]*readings/#',entry))==len(assigned_lectures)
    for lecture_id in assigned_lectures:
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
for lecture in course_sequence:
    parser=parsers[OUT/lecture['study_route'].strip('/')/'index.html']
    assert 'Lecture '+lecture['id']+': '+lecture['title'] in parser.meta['description'][0]

# The assigned-talk page preserves source recordings and notes without adding
# a synthetic lecture, transcript or narration/caption download.
assigned_path=OUT/assigned['study_route'].strip('/')/'index.html'
assigned_html=assigned_path.read_text()
assigned_parser=parsers[assigned_path]
assert 'Required and optional talks, outline notes, recommended readings' in assigned_parser.meta['description'][0]
assert 'slide-linked transcript' not in assigned_parser.meta['description'][0]
assert escape(assigned['blackboard_url']) in assigned_html
assert 'id="lecture-transcript"' not in assigned_html and 'narration.txt' not in assigned_html and '.srt' not in assigned_html
assert not (OUT/'downloads'/f'lecture{assigned["id"]}-narration.txt').exists()
assert not (OUT/'downloads'/f'lecture{assigned["id"]}.srt').exists()
assert len(assigned['talks'])==4
assert Counter(talk['requirement'] for talk in assigned['talks'])==Counter({'required':2,'optional':2})
# Expected totals are independently derived from the source classifications;
# narrated workload is not combined with assigned-talk time.
viewing_seconds={requirement:sum(t['duration_seconds'] for t in assigned['talks'] if t['requirement']==requirement) for requirement in ('required','optional')}
summary_match=re.search(r'<p class="lecture-duration assigned-viewing-summary">Required viewing: ([^<]+) · Optional viewing: ([^<]+)</p>',assigned_html)
assert summary_match
viewing_times=dict(zip(('required','optional'),summary_match.groups()))
# Parse the human labels back into seconds instead of duplicating the formatter.
for requirement,label in viewing_times.items():
    values=re.fullmatch(r'(?:(\d+) h )?(\d+) min (\d+) s',label)
    assert values,label
    hours,minutes,seconds=(int(value or 0) for value in values.groups())
    assert minutes<60 and seconds<60
    assert hours*3600+minutes*60+seconds==viewing_seconds[requirement]
expected_viewing_summary=f'Required viewing: {viewing_times["required"]} · Optional viewing: {viewing_times["optional"]}'
assert f'{viewing_times["required"]} total required viewing' in viewing_group
for requirement in ('required','optional'):
    assert f'{viewing_times[requirement]} total {requirement} viewing' in assigned_html
for path in (OUT/'index.html',OUT/'units/3/index.html',OUT/'videos/index.html'):
    text=path.read_text()
    assert expected_viewing_summary in text
    narrated=[l for l in lectures if l['unit']==assigned['unit']]
    rounded_minutes=int(sum(l['duration_seconds'] for l in narrated)/60+0.5)
    hours,minutes=divmod(rounded_minutes,60)
    narrated_time=f'{hours} h {minutes} min' if hours else f'{minutes} min'
    assert f'{len(narrated)} narrated videos · about {narrated_time}' in text
required_block=assigned_html.split('id="required-talks"',1)[1].split('id="optional-talks"',1)[0]
optional_block=assigned_html.split('id="optional-talks"',1)[1].split('id="lecture-readings"',1)[0]
for talk in assigned['talks']:
    correct=required_block if talk['requirement']=='required' else optional_block
    other=optional_block if talk['requirement']=='required' else required_block
    assert f'id="{talk["id"]}"' in correct and f'id="{talk["id"]}"' not in other
    assert f'href="{escape(talk["source_url"])}"' in correct
    assert escape(talk['speaker']) in correct and escape(talk['title']) in correct
    assert f'href="{escape(talk["notes_pdf_url"])}"' in correct
    assert f'({talk["notes_pages"]} pages)' in correct
    if talk.get('youtube_id'):
        assert 'https://www.youtube-nocookie.com/embed/'+talk['youtube_id'] in correct
    if talk.get('blackboard_notes_url'):
        assert talk['blackboard_notes_url'].startswith('https://blackboard.wm.edu/bbcswebdav/')
        assert f'href="{escape(talk["blackboard_notes_url"])}"' in correct and '[Bb PDF]' in correct
        note_entry=re.search(r'<section id="'+re.escape(talk['id'])+r'".*?</section>',correct,re.S)[0]
        assert note_entry.index('href="'+escape(talk['blackboard_notes_url'])+'"') < note_entry.index('href="'+escape(talk['notes_pdf_url'])+'"')
assert assigned_html.count('youtube-nocookie.com/embed/')==sum(bool(t.get('youtube_id')) for t in assigned['talks'])==3
assigned_rows=[row for row in search_index if row.get('lecture_id')==assigned['id']]
assert Counter(row['kind'] for row in assigned_rows)==Counter({'lecture':1,'reading':2})
assert next(row for row in assigned_rows if row['kind']=='lecture')['route']==assigned['study_route']
for path in (OUT/'units/3/index.html',OUT/'videos/index.html'):
    text=path.read_text()
    assert 'id="lecture-19c"' in text
    assert any(urlsplit(link).path.endswith(assigned['study_route']) for link in parsers[path].links)
# Both legacy anchors now lead to the dedicated local page.
assert any(urlsplit(link).path.endswith(assigned['study_route']) for link in parsers[OUT/'readings/index.html'].links)
for identifier,previous,following in [('19B','19A','19C'),('19C','19B','20A'),('20A','19C','20B')]:
    lecture=next(l for l in course_sequence if l['id']==identifier)
    text=(OUT/lecture['study_route'].strip('/')/'index.html').read_text()
    for relation,target_id in [('prev',previous),('next',following)]:
        target=next(l['study_route'] for l in course_sequence if l['id']==target_id)
        assert text.count(f'rel="{relation}"')==2
        assert all(urlsplit(anchor['href']).path.endswith(target) for anchor in parsers[OUT/lecture['study_route'].strip('/')/'index.html'].anchors if anchor.get('rel')==relation)
# Production slide links keep the original private deck and assignment route.
slide_links_checked=0
for lecture in lectures:
    url=resources[lecture['id']].get('blackboard_slides_url')
    if not url:continue
    assert url.startswith('https://blackboard.wm.edu/bbcswebdav/'),lecture['id']
    for path in (OUT/lecture['study_route'].strip('/')/'index.html',OUT/f'units/{lecture["unit"]}/index.html',OUT/'videos/index.html'):
        text=path.read_text()
        assert f'href="{escape(url)}"' in text and 'Slides PDF · Blackboard' in text
        assert escape(lecture['slides_url']) in text and escape(lecture['blackboard_url']) in text
        assert text.index('href="'+escape(url)+'"') < text.index('href="'+escape(lecture['slides_url'])+'"'),(lecture['id'],path)
        slide_links_checked+=1
# Primer citation text is stored only in current reading records; the author
# view resolves explicit references instead of keeping a second editable copy.
raw_works=json.loads((ROOT/'content/bibliography.json').read_text())['works']
reading_by_id={r['reading_id']:r for _,r in expected_readings}
primer_works=[work for work in raw_works if any(reading_by_id[i].get('doi_url','').startswith('https://doi.org/'+primer['doi']) for i in work['reading_ids'])]
assert len(primer_works)==19
for work in primer_works:
    assert 'citation' not in work and work['citation_reading_id'] in work['reading_ids']
    resolved=next(w for w in bibliography if w['id']==work['id'])
    assert resolved['citation']==reading_by_id[work['citation_reading_id']]['citation']
assert all(not identifier.startswith('talk-') for work in bibliography for identifier in work['reading_ids'])
assert len([work for work in bibliography if not any(identifier.startswith('reading-19c-') for identifier in work['reading_ids'])])==118
assert sum(len(work['reading_ids']) for work in bibliography if not any(identifier.startswith('reading-19c-') for identifier in work['reading_ids']))==158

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
report={'status':'passed' if not failures else 'failed','html_routes':len(parsers),'local_html_references_checked':references,'lecture_video_ids_verified':24,'complete_study_pages_verified':len(course_sequence),'narrated_study_pages_verified':len(lectures),'direct_blackboard_slide_links_verified':slide_links_checked,'assigned_source_talks_verified':len(assigned['talks']),'canonical_transcript_sections_verified':section_count,'search_passage_destinations_verified':len(passage_routes),'canonical_download_bytes_exact':True,'page_metadata_verified':len(parsers),'reading_link_names_verified':reading_name_checks,'blackboard_first_reading_pair_occurrences_verified':blackboard_first_reading_pairs,'source_declared_silent_labels_verified':len(silent_labels_checked),'unique_submenu_targets_verified':len(expected_submenu_ids)*len(parsers),'print_actions_verified':2,'public_reading_pdfs':0,'all_manifest_asset_hashes_match':True,'failures':failures}
(ROOT/'docs/validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2));raise SystemExit(bool(failures))
