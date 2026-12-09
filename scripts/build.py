"""Build the public course blog from its catalog and canonical transcripts."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import json
import hashlib
import re
import shutil
import unicodedata
from xml.sax.saxutils import escape as xml_escape
from urllib.parse import urlsplit
import markdown
from bibliography_citations import load_bibliography

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'dist'
SITE = json.loads((ROOT / 'content/site.json').read_text())
LECTURES = json.loads((ROOT / 'content/lectures.json').read_text())
RESOURCES = json.loads((ROOT / 'content/resources.json').read_text())
PRIMER = json.loads((ROOT / 'content/primer-access.json').read_text())
BIBLIOGRAPHY = load_bibliography(ROOT)
# Display-only source flags: never infer silence from an absent transcript alone.
SILENT_ROWS = json.loads((ROOT / 'content/transcript-silence.json').read_text())['sections']
SILENT_SECTIONS = {(row['lecture_id'], row['page']): row for row in SILENT_ROWS}
assert len(SILENT_SECTIONS) == len(SILENT_ROWS)
assert all(row['narrated'] is False and row['page'] > 0 and row['silent_seconds'] > 0 for row in SILENT_ROWS)
TEMPLATE = (ROOT / 'templates/page.html').read_text()
PAGES, INDEX = {}, []
# Keep assigned talks in the course sequence without treating them as narrated media.
ASSIGNED = json.loads((ROOT / 'content/assigned-talks.json').read_text())
# Papers retain their own reading IDs; talk outline notes remain resources on
# the assigned-talk page rather than becoming fabricated scholarly readings.
RESOURCES[ASSIGNED['id']] = {
    'core_label': 'Required reading', 'core_readings': [],
    'recommended_label': 'Recommended reading (optional companions to the talks)',
    'recommended_readings': ASSIGNED['recommended_readings'],
}
COURSE_SEQUENCE = []
for lecture in LECTURES:
    COURSE_SEQUENCE.append(lecture)
    if lecture['id'] == '19B':
        COURSE_SEQUENCE.append(ASSIGNED)



class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.words = []

    def handle_data(self, text):
        self.words.append(text)


def plain(body):
    parser = Text()
    parser.feed(body)
    return ' '.join(' '.join(parser.words).split())


def source(name):
    return markdown.markdown((ROOT / 'content' / name).read_text(), extensions=['extra', 'sane_lists'])


def article(title, body, meta=''):
    return f'<article class="entry"><header class="entry-header">{meta}<h1 class="entry-title">{escape(title)}</h1></header><div class="entry-content">{body}</div></article>'


def page(route, title, body, search=True, search_body=None, unit=None, lecture_id=None, kind=None):
    assert route not in PAGES
    # Describe the existing page, using catalog titles rather than new scientific prose.
    descriptions = {
        '/': 'NSCI/APSC 351 at William & Mary, taught by Greg Conradi Smith. Explore lecture videos, slides, readings, transcripts and interactive models.',
        '/course/': 'About NSCI/APSC 351, Cellular Biophysics and Modeling: the course, Greg Conradi Smith’s textbook and how to use the lecture materials.',
        '/models/': 'Interactive models and games for NSCI/APSC 351, grouped by unit and linked to the lectures they accompany.',
        '/resources/': 'Find NSCI/APSC 351 readings, the author bibliography, lecture videos, models, games and transcript search.',
        '/videos/': 'Browse all 24 narrated NSCI/APSC 351 lectures, plus the assigned Lecture 19C talks, with study-page, slide and Blackboard links.',
        '/readings/': 'Find NSCI/APSC 351 readings by lecture and unit, with required-reading filters, DOI links, SWEM access and course PDF routes.',
        '/bibliography/': 'Find NSCI/APSC 351 readings by author or title, with source links and links to each assigning lecture.',
        '/search/': 'Search NSCI/APSC 351 lecture topics, readings, resources and slide-linked transcript passages by unit and result type.',
        '/404.html': 'This course page could not be found. Browse the Cellular Biophysics and Modeling lecture library or return to the course homepage.',
    }
    if lecture_id == ASSIGNED['id']:
        description = title + '. Required and optional talks, outline notes, recommended readings and course PDF links for NSCI/APSC 351 at William & Mary.'
    elif kind == 'lecture':
        description = title + '. Video, slides, reading links and a slide-linked transcript for NSCI/APSC 351 at William & Mary.'
    elif route.startswith('/units/'):
        description = title + '. ' + next(item['description'] for item in SITE['units'] if item['id'] == unit)
    else:
        description = descriptions.get(route, title + ': course updates for NSCI/APSC 351, Cellular Biophysics and Modeling.')
    PAGES[route] = {'title': title, 'body': body, 'description': description}
    if search:
        INDEX.append({'route': route, 'title': title, 'text': plain(body if search_body is None else search_body), 'unit': unit, 'lecture_id': lecture_id, 'kind': kind})


def duration(seconds):
    seconds = int(seconds)
    return f'{seconds // 60}:{seconds % 60:02d}'


def assigned_viewing_seconds(requirement):
    return sum(talk['duration_seconds'] for talk in ASSIGNED['talks']
               if talk['requirement'] == requirement)


def viewing_duration(seconds):
    hours, remainder = divmod(int(seconds), 3600)
    minutes, seconds = divmod(remainder, 60)
    return (f'{hours} h ' if hours else '') + f'{minutes} min {seconds} s'


def assigned_viewing_summary():
    return ('Required viewing: ' + viewing_duration(assigned_viewing_seconds('required'))
            + ' · Optional viewing: ' + viewing_duration(assigned_viewing_seconds('optional')))


def unit_summary(unit_id):
    """Compute workload from narrated videos only, rounded to the nearest minute."""
    lectures = [lecture for lecture in LECTURES if lecture['unit'] == unit_id]
    minutes = int(sum(lecture['duration_seconds'] for lecture in lectures) / 60 + 0.5)
    hours, minutes = divmod(minutes, 60)
    time = f'{hours} h {minutes} min' if hours else f'{minutes} min'
    summary = f'{len(lectures)} narrated videos · about {time}'
    if unit_id == ASSIGNED['unit']:
        summary += ' · Lecture 19C: ' + assigned_viewing_summary()
    return escape(summary)


def watch(lecture, seconds=None):
    url = 'https://www.youtube.com/watch?v=' + lecture['youtube_id']
    return url + (f'&t={seconds}s' if seconds is not None else '')


def local(route):
    return '@@BASE@@' + route.lstrip('/')


def nav_item(label, route, children=(), current_route=None, submenu_id=None):
    current = ' aria-current="page"' if route == current_route else ''
    classes = 'menu-item menu-item-has-children' if children else 'menu-item'
    assert not children or submenu_id
    child_html = f'<ul class="sub-menu" id="{escape(submenu_id)}">' + ''.join(children) + '</ul>' if children else ''
    return f'<li class="{classes}"><a href="{escape(route)}"{current}>{escape(label)}</a>{child_html}</li>'


def navigation(route):
    current = local(route)
    items = [nav_item('Home', local('/'), [nav_item('About the course', local('/course/'), current_route=current),
             nav_item('Syllabus · ' + SITE['term'] + ' · Bb', SITE['syllabus_url']),
             nav_item('Calendar · ' + SITE['term'] + ' · Bb', SITE['calendar_url'])], current, submenu_id='submenu-home')]
    for unit in SITE['units']:
        children = []
        for lecture in [l for l in LECTURES if l['unit'] == unit['id']]:
            children.append(nav_item(f'Lecture {lecture["id"]}: {lecture["title"]}', local(lecture['study_route']), current_route=current))
            if lecture['id'] == '19B':
                children.append(nav_item('Lecture 19C: ' + ASSIGNED['title'], local(ASSIGNED['study_route']), current_route=current))
        items.append(nav_item(f'Unit {unit["id"]}', local(f'/units/{unit["id"]}/'), children, current, submenu_id=f'submenu-unit-{unit["id"]}'))
    items.append(nav_item('Resources', local('/resources/'), [nav_item(label, local(path), current_route=current) for label, path in [
        ('Readings', '/readings/'), ('Bibliography by author', '/bibliography/'), ('Lecture videos', '/videos/'), ('Models & Games', '/models/'),
        ('Search', '/search/'), ('Course updates · RSS', '/feed.xml')]], current, submenu_id='submenu-resources'))
    return '<nav class="main-navigation clear" id="site-navigation" aria-label="Main navigation"><button class="menu-toggle" aria-controls="primary-menu" aria-expanded="false"><span class="screen-reader-text">Menu</span></button><div class="menu-primary-container"><ul class="menu nav-menu" id="primary-menu">' + ''.join(items) + '</ul></div></nav>'


def direct_slide_link(lecture):
    url = RESOURCES[lecture['id']].get('blackboard_slides_url')
    label = 'Slides PDF · Blackboard'
    name = label + ' — Lecture ' + lecture['id'] + ': ' + lecture['title']
    return f'<a href="{escape(url)}" aria-label="{escape(name)}">{label}</a>' if url else ''


def listing(lectures):
    result = '<ul class="lecture-list">'
    for lecture in lectures:
        name = f'Lecture {lecture["id"]}: {lecture["title"]}'
        result += f'<li><a class="lecture-name" href="{local(lecture["study_route"])}">{escape(name)}</a><span class="lecture-duration">{duration(lecture["duration_seconds"])} · narrated slides</span><div class="lecture-links"><a href="{escape(watch(lecture))}">YouTube video</a><a href="{local(lecture["study_route"])}">Study page &amp; transcript</a>{direct_slide_link(lecture)}<a href="{escape(lecture["slides_url"])}">Slides PDF · private GitHub</a><a href="{escape(lecture["blackboard_url"])}">Student PDFs · Blackboard</a></div></li>'
        if lecture['id'] == '19B':
            result += f'<li id="lecture-19c"><a class="lecture-name" href="{local(ASSIGNED["study_route"])}">Lecture 19C: Assigned Sherman and Connors talks</a><p>{escape(ASSIGNED["title"])}</p><p class="lecture-duration">{assigned_viewing_summary()}</p><div class="lecture-links"><a href="{local(ASSIGNED["study_route"])}">Talks, notes and readings</a><a href="{escape(ASSIGNED["blackboard_url"])}">Assigned talks and notes · Blackboard</a></div></li>'
    return result + '</ul>'


def primer_access(record):
    doi = record.get('doi_url', '').removeprefix('https://doi.org/')
    if not (doi == PRIMER['doi'] or doi.startswith(PRIMER['doi'] + '.')):
        return []
    if doi == PRIMER['doi']:
        match = re.search(r'Chapter (\d+):', record['citation'])
        chapter = match[1] if match else 'preface' if 'Preface' in record['citation'] else None
        if chapter:
            doi = PRIMER['chapters'][chapter]['doi']
    return [('SWEM', PRIMER['catalog_url'], 'SWEM library e-book catalog'), ('Chapter' if doi != PRIMER['doi'] else 'E-book', PRIMER['institution_doi_base'] + doi, 'Chapter through SWEM · W&M access' if doi != PRIMER['doi'] else 'E-book through SWEM · W&M access')]


def reading_link(label, url, description, citation):
    # Keep the compact visible Bb label in the spoken name for speech control.
    if label.startswith('Bb '):
        description = label + ' · ' + description
    return f' <a href="{escape(url)}" title="{escape(description)}" aria-label="{escape(description + " — " + citation)}">[{escape(label)}]</a>'


def reading_list(records):
    result = '<ul class="reading-list">'
    for record in records:
        citation = escape(record['citation'])
        linked_source = bool(record.get('source_title'))
        if linked_source:
            name = record['source_title']
            assert record['citation'].startswith(name) and record.get('source_url')
            citation = f'<a href="{escape(record["source_url"])}">{escape(name)}</a>' + escape(record['citation'][len(name):])
        result += f'<li id="{escape(record["reading_id"])}" tabindex="-1">' + citation + '<span class="reading-links">'
        library_links = primer_access(record)
        for label, url, description in library_links:
            result += reading_link(label, url, description, record['citation'])
        for key, label, description in [
            ('doi_url', 'DOI', 'DOI'),
            ('blackboard_pdf_url', 'Bb PDF', 'Course PDF · Blackboard course access required'),
            ('blackboard_summary_pdf_url', 'Bb Summary', 'Reading summary PDF · Blackboard course access required'),
            ('pdf_url', 'PDF', 'Private GitHub PDF · repository access required'),
            ('summary_pdf_url', 'Summary', 'Reading summary PDF · private GitHub'),
            ('source_url', 'Source', 'Original source'),
            ('publisher_url', 'Publisher', 'Publisher page'),
            ('public_full_text_url', 'Full text', 'Public full text (unannotated)'),
        ]:
            if record.get(key) and not (key == 'source_url' and linked_source) and not (key == 'doi_url' and library_links):
                if library_links and key in ('pdf_url', 'blackboard_pdf_url'):
                    access = 'Blackboard course access required' if key == 'blackboard_pdf_url' else 'private GitHub repository access required'
                    description = f"Published {PRIMER['publication_year']} edition PDF · {access}"
                result += reading_link(record.get('doi_label', label) if key == 'doi_url' else label, record[key], record.get('doi_description', description) if key == 'doi_url' else description, record['citation'])
        result += '</span></li>'
    return result + '</ul>'


def reading_groups(identifier):
    resource = RESOURCES[identifier]
    return [(resource['core_label'], resource['core_readings']),
            ('Resources (optional)', resource.get('optional_resources', [])),
            (resource.get('recommended_label', 'Recommended reading and full articles'), resource['recommended_readings']),
            ('Additional materials (unannotated originals)', resource.get('additional_originals', []))]


def reading_sections(identifier, level=2, filterable=False):
    resource = RESOURCES[identifier]
    result = '<p>No required reading is assigned for this lecture.</p>' if resource.get('no_required_reading') else ''
    if filterable and identifier == ASSIGNED['id']:
        # A viewing resource stays distinct from scholarly reading records and
        # uses the same required-group filter as the assigned core readings.
        result += (f'<section class="reading-group" data-reading-required="true">'
                   f'<h{level}>Required viewing</h{level}><ul><li id="required-viewing-{identifier.lower()}">'
                   f'<a href="{local(ASSIGNED["study_route"] + "#required-talks")}">Sherman and Connors talks</a>'
                   f' · {viewing_duration(assigned_viewing_seconds("required"))} total required viewing'
                   '</li></ul></section>')
    for group_index, (label, records) in enumerate(reading_groups(identifier)):
        if records:
            group = f'<h{level}>{escape(label)}</h{level}>' + reading_list(records)
            if filterable:
                required = 'true' if group_index == 0 else 'false'
                group = f'<section class="reading-group" data-reading-required="{required}">{group}</section>'
            result += group
    return result


def lecture_navigation_for(lecture, location):
    sequence_position = next(i for i, item in enumerate(COURSE_SEQUENCE) if item['id'] == lecture['id'])
    links = []
    if sequence_position:
        previous = COURSE_SEQUENCE[sequence_position - 1]
        links.append(f'<a rel="prev" href="{local(previous["study_route"])}">← Previous: Lecture {previous["id"]}</a>')
    links.append(f'<a href="@@BASE@@units/{lecture["unit"]}/">Unit {lecture["unit"]} lectures</a>')
    if sequence_position + 1 < len(COURSE_SEQUENCE):
        following = COURSE_SEQUENCE[sequence_position + 1]
        links.append(f'<a rel="next" href="{local(following["study_route"])}">Next: Lecture {following["id"]} →</a>')
    return f'<nav class="resource-links lecture-navigation" aria-label="Lecture navigation {location}">' + ''.join(links) + '</nav>'


def lecture_navigation(position, location):
    return lecture_navigation_for(LECTURES[position], location)


def reading_jump_links():
    groups = []
    for unit in SITE['units']:
        links = ''.join(f'<li><a href="#lecture-{item["id"].lower()}" aria-label="Lecture {item["id"]} readings">{item["id"]}</a></li>' for item in COURSE_SEQUENCE if item['unit'] == unit['id'])
        groups.append(f'<section data-reading-unit="{unit["id"]}"><h3>Unit {unit["id"]}</h3><ul>{links}</ul></section>')
    return '<nav class="reading-jump" id="reading-index" tabindex="-1" aria-label="Jump to lecture readings"><h2>Find a lecture</h2><div class="reading-jump-groups">' + ''.join(groups) + '</div></nav>'


if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir()
shutil.copytree(ROOT / 'theme', OUT / 'theme')
(OUT / 'downloads').mkdir()
post_route = '/2026/12/05/lecture-videos-and-transcripts/'
post_title = 'Lecture videos and transcripts'
post_meta = '<p class="entry-meta"><time datetime="2026-12-05">December 5, 2026</time> · Greg Conradi Smith</p>'
post_body = source('posts/2026-12-05-lecture-videos.md')
page(post_route, post_title, article(post_title, post_body, post_meta))
intro = '<p class="home-intro">Explore dynamic phenomena in excitable cells through lecture recordings, the textbook, and interactive models.</p><p><a href="@@BASE@@videos/">Browse the lectures</a> · <a href="@@BASE@@readings/">Find the readings</a></p>'
units = ''.join(f'<a class="unit-link" href="@@BASE@@units/{unit["id"]}/"><strong>Unit {unit["id"]}: {escape(unit["title"])}</strong><br>{escape(unit["description"])}<br><span class="unit-summary">{unit_summary(unit["id"])}</span></a>' for unit in SITE['units'])
page('/', SITE['title'], article(SITE['title'], intro) + article('Explore the course', units).replace('<h1', '<h2').replace('</h1>', '</h2>') + f'<div class="announcement-list"><article class="entry">{post_meta}<h2 class="entry-title"><a href="{local(post_route)}">{post_title}</a></h2><div class="entry-content">{post_body}</div></article></div>', False)
for name, title in [('course', 'About the course'), ('models', 'Models & Games')]:
    page('/' + name + '/', title, article(title, source('pages/' + name + '.md')))
page('/resources/', 'Resources', article('Resources', '<ul>' + ''.join(f'<li><a href="{local(path)}">{label}</a></li>' for label, path in [('Readings and PDFs', '/readings/'), ('Bibliography by author', '/bibliography/'), ('Lecture video library', '/videos/'), ('Models & Games', '/models/'), ('Search all lecture transcripts', '/search/')]) + '</ul>'))
for unit in SITE['units']:
    body = '<p>' + escape(unit['description']) + '</p>' + f'<p class="unit-summary">{unit_summary(unit["id"])}</p>' + listing([l for l in LECTURES if l['unit'] == unit['id']])
    page(f'/units/{unit["id"]}/', f'Unit {unit["id"]}: {unit["title"]}', article(f'Unit {unit["id"]}: {unit["title"]}', body), unit=unit['id'])
page('/videos/', 'Lecture video library', article('Lecture video library', '<p>The 24 narrated lectures have videos, slide-linked transcripts, slide PDFs, and reading links. Lecture 19C has a study page for the assigned Sherman and Connors talks, outline notes and recommended readings.</p>' + ''.join(f'<h2>Unit {u["id"]}: {escape(u["title"])}</h2><p class="unit-summary">{unit_summary(u["id"])}</p>' + listing([l for l in LECTURES if l['unit'] == u['id']]) for u in SITE['units'])))
reading_intro = '<p>Reading citations and DOI links are public. Use [Bb PDF] and [Bb Summary] for course files. [PDF] and [Summary] open the <a href="https://github.com/gregconradismith/nsci-apsc351-cellular-biophysics-and-modeling-private">private GitHub companion</a>. Each lecture also links to its Blackboard assignment instructions. Blackboard requires course access; GitHub requires separate repository access.</p>'
reading_unit_options = '<option value="">All units</option>' + ''.join(f'<option value="{unit["id"]}">Unit {unit["id"]}</option>' for unit in SITE['units'])
print_actions = '<div class="reading-print-actions"><button type="button" class="reading-print-button" data-print-list>Print / Save PDF</button><span>Prints the current selection. Choose Save as PDF in the print dialog.</span></div>'
reading_filter = '<div class="reading-filters" id="reading-filters" hidden><label class="reading-unit-filter" for="reading-unit">Unit <select id="reading-unit">' + reading_unit_options + '</select></label><label for="required-readings-only"><input id="required-readings-only" type="checkbox"> Required only</label><p id="reading-filter-status" role="status"></p>' + print_actions + '</div>'
# The separate required-viewing link is a resource entry, not a paper citation.
reading_total = 1 + sum(len(records) for lecture in COURSE_SEQUENCE for _, records in reading_groups(lecture['id']))
reading_print = f'<p class="reading-print-summary print-only" id="reading-print-summary">Reading list: All units · All readings and resources · {reading_total} entries.</p>'
reading_body = reading_print + reading_intro + '<p class="reading-view-links">View by lecture · <a href="@@BASE@@bibliography/">View by author</a></p>' + reading_filter + reading_jump_links()
reading_return = '<p class="readings-return"><a href="#reading-index">Back to lecture index</a></p>'
for lecture in COURSE_SEQUENCE:
    reading_body += f'<section class="reading-lecture" data-reading-unit="{lecture["unit"]}" id="lecture-{lecture["id"].lower()}"><h2><a href="{local(lecture["study_route"])}">Lecture {lecture["id"]}: {escape(lecture["title"])}</a></h2>' + f'<p><a href="{escape(lecture["blackboard_url"])}">Student PDFs and assignment instructions · Blackboard</a></p>' + reading_sections(lecture['id'], 3, filterable=True) + reading_return + '</section>'
    for label, records in reading_groups(lecture['id']):
        for record in records:
            INDEX.append({'route': '/readings/#' + record['reading_id'],
                          'title': f'Lecture {lecture["id"]} · {"Resource" if record.get("source_title") or (record.get("source_url") and not record.get("pdf_url")) else "Reading"}: {record["citation"]}',
                          'text': label + '. ' + record['citation'], 'kind': 'reading',
                          'unit': lecture['unit'], 'lecture_id': lecture['id'], 'reading_id': record['reading_id'],
                          'reading_category': label})
# Individual citations have their own destinations instead of a whole-bibliography hit.
page('/readings/', 'Readings', article('Readings', reading_body), search_body=reading_intro)
# The author view reuses permanent reading destinations rather than duplicating search hits.
def bibliography_sort(text):
    return ''.join(c for c in unicodedata.normalize('NFKD', text).casefold() if not unicodedata.combining(c))

reading_lookup = {record['reading_id']: (lecture, record) for lecture in COURSE_SEQUENCE for _, records in reading_groups(lecture['id']) for record in records}
lecture_order = {lecture['id']: index for index, lecture in enumerate(COURSE_SEQUENCE)}
assert sorted(identifier for work in BIBLIOGRAPHY for identifier in work['reading_ids']) == sorted(reading_lookup)
assert len({work['id'] for work in BIBLIOGRAPHY}) == len(BIBLIOGRAPHY)

def bibliography_sources(work):
    records = [reading_lookup[identifier][1] for identifier in work['reading_ids']]
    library_links = primer_access(records[0])
    if library_links:
        return ''.join(reading_link(label, url, description, work['citation']) for label, url, description in library_links)
    links, seen = [], set()
    for record in records:
        for key, label, description in [('doi_url', 'DOI', 'DOI'), ('source_url', 'Source', 'Original source'), ('publisher_url', 'Publisher', 'Publisher page'), ('public_full_text_url', 'Full text', 'Public full text (unannotated)')]:
            url = record.get(key)
            if not url or url in seen:
                continue
            seen.add(url)
            if key == 'doi_url':
                label, description = record.get('doi_label', label), record.get('doi_description', description)
            links.append(reading_link(label, url, description, work['citation']))
    return ''.join(links)

def bibliography_entry(work):
    # One destination per assigning lecture; its original list retains all copies and instructions.
    assigned = {}
    for identifier in work['reading_ids']:
        lecture, record = reading_lookup[identifier]
        assigned.setdefault(lecture['id'], identifier)
    targets = []
    for identifier in sorted(assigned, key=lecture_order.get):
        destination = local('/readings/#' + assigned[identifier])
        targets.append(f'<a href="{destination}">Lecture {identifier}</a>')
    links = ' · '.join(targets)
    return f'<li id="{escape(work["id"])}" tabindex="-1" data-bibliography-entry data-bibliography-text="{escape((work["sort_author"] or "") + " " + work["citation"])}"><p>{escape(work["citation"])}<span class="reading-links">{bibliography_sources(work)}</span></p><p class="bibliography-lectures">Used in: {links}</p></li>'

def bibliography_title_key(work):
    # Natural chapter order within an author's book, including Chapter 1 before 10.
    title = bibliography_sort(work.get('sort_title', work['citation']))
    return tuple((0, int(part)) if part.isdigit() else (1, part) for part in re.split(r'(\d+)', title))

authored = sorted((work for work in BIBLIOGRAPHY if work['sort_author']), key=lambda work: (bibliography_sort(work['sort_author']), bibliography_title_key(work)))
letters = sorted({bibliography_sort(work['sort_author'])[0].upper() for work in authored})
bibliography_body = f'<p class="reading-print-summary print-only" id="bibliography-print-summary">Bibliography: All authors and titles · {len(BIBLIOGRAPHY)} of {len(BIBLIOGRAPHY)} works and resources.</p>'
bibliography_body += '<p>Find a work by its first author. Chapters and editions are listed separately; annotated copies and course summaries share their source work. Lecture links open the assigned reading, including its PDF routes and instructions.</p><p class="reading-view-links"><a href="@@BASE@@readings/">View by lecture</a> · View by author</p>'
bibliography_body += '<form id="bibliography-filter" class="bibliography-filter" role="search" aria-label="Filter bibliography" hidden><label for="bibliography-query">Filter by author or title</label><input id="bibliography-query" name="q" type="search" placeholder="Author or title"><button id="bibliography-clear" type="button">Clear filter</button><p id="bibliography-filter-status" role="status"></p>' + print_actions + '</form>'
bibliography_body += '<nav class="bibliography-jump" aria-label="Bibliography by author"><p>Jump to author:</p><div class="bibliography-letters">' + ''.join(f'<a data-bibliography-letter="{letter.lower()}" href="#author-{letter.lower()}">{letter}</a>' for letter in letters) + '<a data-bibliography-letter="resources" href="#resources-by-title">Resources by title</a></div></nav>'
for letter in letters:
    bibliography_body += f'<section class="bibliography-section" data-bibliography-group="{letter.lower()}" aria-labelledby="author-{letter.lower()}"><h2 id="author-{letter.lower()}" tabindex="-1">{letter}</h2><ul class="bibliography-list">' + ''.join(bibliography_entry(work) for work in authored if bibliography_sort(work['sort_author'])[0].upper() == letter) + '</ul></section>'
untitled = sorted((work for work in BIBLIOGRAPHY if not work['sort_author']), key=lambda work: bibliography_sort(work['citation']))
bibliography_body += '<section class="bibliography-section" data-bibliography-group="resources" aria-labelledby="resources-by-title"><h2 id="resources-by-title" tabindex="-1">Resources by title</h2><p>Course handouts, tools and videos without a named author in the reading list.</p><ul class="bibliography-list">' + ''.join(bibliography_entry(work) for work in untitled) + '</ul></section>'
page('/bibliography/', 'Bibliography by author', article('Bibliography by author', bibliography_body), search=False)
def assigned_talk(talk):
    title = talk['speaker'] + ': ' + talk['title']
    result = f'<section id="{escape(talk["id"])}" class="assigned-talk"><h3>{escape(talk["title"])}</h3>'
    result += f'<p><strong>{escape(talk["speaker"])}</strong> · {escape(talk["event_label"])} · {duration(talk["duration_seconds"])}</p>'
    result += f'<p><a href="{escape(talk["source_url"])}" aria-label="{escape("Watch talk — " + title)}">Watch talk</a></p>'
    if talk.get('youtube_id'):
        result += f'<div class="video-frame"><iframe src="https://www.youtube-nocookie.com/embed/{escape(talk["youtube_id"])}" title="{escape(title)}" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen loading="lazy"></iframe></div>'
    result += '<p>Outline notes: <span class="reading-links">'
    if talk.get('blackboard_notes_url'):
        result += reading_link('Bb PDF', talk['blackboard_notes_url'], 'Outline notes PDF · Blackboard course access required', talk['notes_title'])
    result += reading_link('PDF', talk['notes_pdf_url'], 'Outline notes PDF · private GitHub repository access required', talk['notes_title'])
    result += f'</span> ({talk["notes_pages"]} pages)</p></section>'
    return result

assigned_title = f'Lecture {ASSIGNED["id"]}: {ASSIGNED["title"]}'
assigned_body = f'<p class="entry-meta">Unit {ASSIGNED["unit"]} · Lecture {ASSIGNED["id"]} · Assigned talks</p><p>{escape(ASSIGNED["intro"])}</p>'
assigned_body += f'<p class="lecture-duration assigned-viewing-summary">{assigned_viewing_summary()}</p>'
assigned_body += '<nav class="lecture-quick-links" aria-label="On this lecture page"><a href="#required-talks">Required watching</a><a href="#optional-talks">Optional watching</a><a href="#lecture-readings">Readings</a></nav>'
assigned_body += f'<p><a href="{escape(ASSIGNED["blackboard_url"])}">Assigned talks, notes and instructions · Blackboard</a></p>'
assigned_body += lecture_navigation_for(ASSIGNED, 'near viewing')
for requirement, label in [('required', 'Required Watching'), ('optional', 'Optional Watching')]:
    assigned_body += f'<section id="{requirement}-talks" tabindex="-1"><h2>{label}</h2>'
    assigned_body += f'<p class="lecture-duration">{viewing_duration(assigned_viewing_seconds(requirement))} total {requirement} viewing</p>'
    assigned_body += ''.join(assigned_talk(talk) for talk in ASSIGNED['talks'] if talk['requirement'] == requirement) + '</section>'
# Keep paper citations in their dedicated reading search rows rather than
# indexing them again as a whole lecture-page match.
assigned_search_body = ASSIGNED['intro'] + ' ' + ' '.join(talk['speaker'] + '. ' + talk['title'] + '. ' + talk['notes_title'] for talk in ASSIGNED['talks'])
assigned_body += '<section id="lecture-readings" tabindex="-1">' + reading_sections(ASSIGNED['id']) + '</section>'
assigned_body += lecture_navigation_for(ASSIGNED, 'after readings')
page(ASSIGNED['study_route'], assigned_title, article(assigned_title, assigned_body), search_body=assigned_search_body, unit=ASSIGNED['unit'], lecture_id=ASSIGNED['id'], kind='lecture')
section_count = 0
for position, lecture in enumerate(LECTURES):
    identifier = lecture['id']
    stem = 'lecture' + identifier
    shutil.copyfile(ROOT / 'content/transcripts' / f'{stem}.txt', OUT / 'downloads' / f'{stem}-narration.txt')
    sections = json.loads((ROOT / 'content/transcripts' / f'{stem}-sections.json').read_text())
    section_count += len(sections)
    for section in sections:
        assert bool(section['paragraphs']) == ((identifier, section['page']) not in SILENT_SECTIONS)
    title = f'Lecture {identifier}: {lecture["title"]}'
    quick_links = '<nav class="lecture-quick-links" aria-label="On this lecture page"><a href="#lecture-video">Video</a><a href="#lecture-readings">Readings</a><a href="#lecture-transcript">Transcript</a></nav>'
    video = f'<div class="video-frame" id="lecture-video" tabindex="-1"><iframe src="https://www.youtube-nocookie.com/embed/{lecture["youtube_id"]}" title="{escape(title)}" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen loading="lazy"></iframe></div>'
    body = f'<p class="entry-meta">Unit {lecture["unit"]} · Lecture {identifier} · {duration(lecture["duration_seconds"])}</p>{quick_links}{video}<div class="resource-links"><a href="{escape(watch(lecture))}">Watch on YouTube</a>{direct_slide_link(lecture)}<a href="{escape(lecture["slides_url"])}">Lecture slides PDF · private</a><a href="{escape(lecture["blackboard_url"])}">Student PDFs · Blackboard</a><a href="@@BASE@@downloads/{stem}-narration.txt" download>Download narration TXT</a></div>'
    shutil.copyfile(ROOT / 'content/captions' / f'{stem}.srt', OUT / 'downloads' / f'{stem}.srt')
    body += f'<p><a href="@@BASE@@downloads/{stem}.srt" download>Download English captions (SRT)</a>. English captions are also available in the YouTube player.</p>'
    body += '<p class="access-note">Students: use [Bb PDF] and [Bb Summary] for course files, and the Blackboard link above for assignment instructions. [PDF] and [Summary] open the private GitHub companion and require separate repository access.</p>'
    # Study-page results cover the video/downloads; citations have dedicated results.
    search_body = body.replace(quick_links, '')
    body += '<section id="lecture-readings" tabindex="-1">' + reading_sections(identifier) + '</section>'
    body += '<h2 id="lecture-transcript" tabindex="-1">Transcript</h2><p>The approved narration includes the authorship and AI disclosure. Select a section to read its text and use its timestamp to watch that part of the lecture.</p><nav class="lecture-toc" id="transcript-contents" tabindex="-1" aria-label="Transcript sections"><ul>'
    for section in sections:
        body += f'<li><a href="#section-{section["page"]}">{duration(section["start_seconds"])} · {escape(section["title"])}</a></li>'
    body += '</ul></nav><div class="transcript-controls" hidden><button type="button" data-transcript-action="expand" aria-controls="transcript-sections">Expand all</button><button type="button" data-transcript-action="collapse" aria-controls="transcript-sections">Collapse all</button></div><div id="transcript-sections">'
    for section in sections:
        label = 'Opening' if section['page'] == 0 else f'Slide {section["page"]}'
        silence_note = '<p class="transcript-silence">No spoken narration</p>' if (identifier, section['page']) in SILENT_SECTIONS else ''
        body += f'<details class="transcript-section" id="section-{section["page"]}" open><summary><h3><span class="transcript-time">{duration(section["start_seconds"])} · </span>{label}: {escape(section["title"])}</h3></summary><div class="transcript-body"><p class="timestamp-links"><a class="timestamp" data-start-seconds="{section["start_seconds"]}" href="{escape(watch(lecture, section["start_seconds"]))}" target="_blank" rel="noopener">{duration(section["start_seconds"])} · Open in video</a><a class="video-external" href="{escape(watch(lecture, section["start_seconds"]))}" target="_blank" rel="noopener" hidden>Open on YouTube</a></p>' + silence_note + ''.join('<p>' + escape(p) + '</p>' for p in section['paragraphs']) + '<p class="transcript-return"><a href="#transcript-contents">Back to transcript contents</a></p></div></details>'
    body += '</div>' + lecture_navigation(position, 'after transcript')
    # Add the second navigation beside the video without indexing neighbor titles.
    body = body.replace(video, video + lecture_navigation(position, 'near video'), 1)
    page(lecture['study_route'], title, article(title, body), search_body=search_body, unit=lecture['unit'], lecture_id=identifier, kind='lecture')
    # A passage hit links to the existing fragment, which opens its disclosure.
    for section in sections:
        label = 'Opening' if section['page'] == 0 else f'Slide {section["page"]}'
        INDEX.append({
            'route': lecture['study_route'] + f'#section-{section["page"]}',
            'title': f'Lecture {identifier} · {duration(section["start_seconds"])} · {label}: {section["title"]}',
            'text': ' '.join(section['paragraphs']),
            'kind': 'transcript',
            'unit': lecture['unit'],
            'lecture_id': identifier,
        })
unit_options = '<option value="">All units</option>' + ''.join(f'<option value="{u["id"]}">Unit {u["id"]}</option>' for u in SITE['units'])
search = '<form id="site-search" class="search-form" role="search"><label for="search-query">Search course topics and all lecture transcripts</label><input id="search-query" name="q" type="search" placeholder="For example: calcium, Nernst, phase plane" required><button type="submit">Search</button><div class="search-filters"><div class="search-filter"><label for="search-unit">Unit</label><select id="search-unit" name="unit">' + unit_options + '</select></div><div class="search-filter"><label for="search-type">Result type</label><select id="search-type" name="type"><option value="">All results</option><option value="lecture">Lectures</option><option value="reading">Readings &amp; resources</option><option value="transcript">Transcript passages</option></select></div></div></form><p>Choose a unit or result type to narrow your search.</p><div id="search-results" aria-live="polite"></div><noscript><p>JavaScript is needed for search. Browse the <a href="@@BASE@@videos/">lecture library</a> or use the course menu.</p></noscript>'
page('/search/', 'Search', article('Search the course', search), False)
page('/404.html', 'Page not found', article('Page not found', '<p><a href="@@BASE@@">Return to the course homepage</a> or browse the <a href="@@BASE@@videos/">lecture library</a>.</p>'), False)
index_json = json.dumps(INDEX, ensure_ascii=False, separators=(',', ':'))
versions = {'@@STYLE_VERSION@@': hashlib.sha256((ROOT/'theme/assets/course.css').read_bytes()).hexdigest()[:12], '@@SCRIPT_VERSION@@': hashlib.sha256((ROOT/'theme/assets/course.js').read_bytes()).hexdigest()[:12], '@@SEARCH_VERSION@@': hashlib.sha256(index_json.encode()).hexdigest()[:12]}
for route, record in PAGES.items():
    depth = len(route.strip('/').split('/')) if route.strip('/') and route.endswith('/') else 0
    base = '../' * depth or './'
    # GitHub serves this document at any missing URL, including nested paths.
    if route == '/404.html':
        base = urlsplit(SITE['url']).path.rstrip('/') + '/'
    dest = OUT / (route.strip('/') + '/index.html' if route.endswith('/') and route != '/' else 'index.html' if route == '/' else route.lstrip('/'))
    dest.parent.mkdir(parents=True, exist_ok=True)
    page_title = SITE['title'] + ' | NSCI/APSC 351' if route == '/' else record['title'] + ' | ' + SITE['title']
    rendered = TEMPLATE.replace('@@TITLE@@', escape(page_title)).replace('@@DESCRIPTION@@', escape(record['description'])).replace('@@SITE_TITLE@@', escape(SITE['title'])).replace('@@PREVIEW_IMAGE@@', escape(SITE['url'] + '/theme/assets/course-banner.jpeg')).replace('@@CANONICAL@@', escape(SITE['url'] + route)).replace('@@CONTENT@@', record['body']).replace('@@NAV@@', navigation(route)).replace('@@PAGE_CLASS@@', 'home-page' if route == '/' else 'interior-page').replace('@@BOOK_URL@@', escape(SITE['book_url'])).replace('@@BASE@@', base)
    for token, version in versions.items():
        rendered = rendered.replace(token, version)
    assert '@@' not in rendered
    dest.write_text(rendered)
(OUT / 'search-index.json').write_text(index_json)
url = SITE['url']
rss = f'<?xml version="1.0" encoding="utf-8"?><rss version="2.0"><channel><title>{xml_escape(SITE["title"])}</title><link>{url}/</link><description>Course updates for NSCI/APSC 351</description><item><title>{post_title}</title><link>{url}{post_route}</link><guid>{url}{post_route}</guid><pubDate>Sat, 05 Dec 2026 12:00:00 -0500</pubDate><description>{xml_escape(plain(post_body))}</description></item></channel></rss>'
(OUT / 'feed.xml').write_text(rss)
(OUT / 'sitemap.xml').write_text('<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join('<url><loc>' + xml_escape(url + r) + '</loc></url>' for r in PAGES if r != '/404.html') + '</urlset>')
(OUT / 'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: ' + url + '/sitemap.xml\n')
(OUT / '.nojekyll').write_text('')
(ROOT / 'docs/build.json').write_text(json.dumps({'html_routes': list(PAGES), 'searchable_items': len(INDEX), 'lecture_videos': len(LECTURES), 'complete_study_pages': [l['id'] for l in COURSE_SEQUENCE], 'narrated_study_pages': [l['id'] for l in LECTURES], 'transcript_sections': section_count, 'build_requires': 'Python >=3.11 and requirements.txt', 'public_reading_pdfs': 0}, indent=2) + '\n')
print(f'Built {len(PAGES)} HTML routes, {len(COURSE_SEQUENCE)} study pages ({len(LECTURES)} narrated), {section_count} transcript sections.')
