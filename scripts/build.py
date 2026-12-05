"""Render the course blog from its public catalog and editable Markdown."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
from datetime import datetime
import json,re,shutil,hashlib
from xml.sax.saxutils import escape as xml_escape
import markdown

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'dist'
SITE=json.loads((ROOT/'content/site.json').read_text())
LECTURES=json.loads((ROOT/'content/lectures.json').read_text())
TEMPLATE=(ROOT/'templates/page.html').read_text()
PAGES={};INDEX=[]
class Text(HTMLParser):
    def __init__(self):super().__init__();self.words=[]
    def handle_data(self,text):self.words.append(text)
def plain(body):
    parser=Text();parser.feed(body);return ' '.join(' '.join(parser.words).split())
def source(name):return markdown.markdown((ROOT/'content'/name).read_text(),extensions=['extra','sane_lists'])
def article(title,body,meta=''):
    return f'<article class="entry"><header class="entry-header">{meta}<h1 class="entry-title">{escape(title)}</h1></header><div class="entry-content">{body}</div></article>'
def page(route,title,body,search=True):
    assert route not in PAGES
    PAGES[route]={'title':title,'body':body}
    if search:INDEX.append({'route':route,'title':title,'text':plain(body)})
def duration(seconds):
    seconds=int(seconds);return f'{seconds//60}:{seconds%60:02d}'
def watch(lecture,seconds=None):
    url='https://www.youtube.com/watch?v='+lecture['youtube_id']
    return url+(f'&t={seconds}s' if seconds is not None else '')
def listing(lectures):
    result='<ul class="lecture-list">'
    for lec in lectures:
        name=f'Lecture {lec["id"]}: {lec["title"]}'
        result+=f'<li><span class="lecture-name">{escape(name)}</span><span class="lecture-duration">{duration(lec["duration_seconds"])} · narrated slides</span><div class="lecture-links"><a href="{escape(watch(lec))}">Watch video</a>'
        if lec['study_route']:result+=f'<a href="@@BASE@@{lec["study_route"].strip("/")}/">Study page &amp; transcript</a>'
        result+=f'<a href="{escape(lec["blackboard_url"])}">Slides &amp; readings · Bb sign-in</a></div></li>'
    return result+'</ul>'

if OUT.exists():shutil.rmtree(OUT)
OUT.mkdir();shutil.copytree(ROOT/'theme',OUT/'theme')
(OUT/'downloads').mkdir();shutil.copyfile(ROOT/'content/transcripts/lecture3.txt',OUT/'downloads/lecture3-narration.txt')
post_route='/2026/12/05/lecture-videos-and-transcripts/'
post_title='Lecture videos and transcripts'
post_meta='<p class="entry-meta"><time datetime="2026-12-05">December 5, 2026</time> · Greg Conradi Smith</p>'
post_body=source('posts/2026-12-05-lecture-videos.md')
page(post_route,post_title,article(post_title,post_body,post_meta))
intro='<p class="home-intro">Explore dynamic phenomena in excitable cells through lecture recordings, the textbook, and interactive models.</p><p><a href="@@BASE@@videos/">Browse the lecture videos</a> · <a href="@@BASE@@lectures/compartment-modeling/">Study Lecture 3</a></p>'
units=''.join(f'<a class="unit-link" href="@@BASE@@units/{u["id"]}/"><strong>Unit {u["id"]}: {escape(u["title"])}</strong><br>{escape(u["description"])}</a>' for u in SITE['units'])
page('/','Course updates',article('Cellular Biophysics and Modeling',intro)+f'<div class="announcement-list"><article class="entry">{post_meta}<h2 class="entry-title"><a href="@@BASE@@{post_route.strip("/")}/">{post_title}</a></h2><div class="entry-content">{post_body}</div></article></div>'+article('Explore the course',units).replace('<h1','<h2').replace('</h1>','</h2>'),False)
for name,title in [('course','About the course'),('readings','Readings'),('models','Models & Games')]:page('/'+name+'/',title,article(title,source('pages/'+name+'.md')))
for unit in SITE['units']:
    body='<p>'+escape(unit['description'])+'</p>'+listing([l for l in LECTURES if l['unit']==unit['id']])
    if unit['id']==3:
        talks=SITE['assigned_talks'];body+=f'<h2>Assigned talks</h2><p><strong>Lecture 19C: {escape(talks["title"])}</strong><br>The assigned Sherman and Connors talks remain in the <a href="{escape(talks["blackboard_url"])}">Lecture 19C Blackboard resources</a> (course sign-in).</p>'
    page(f'/units/{unit["id"]}/',f'Unit {unit["id"]}: {unit["title"]}',article(f'Unit {unit["id"]}: {unit["title"]}',body))
page('/videos/','Lecture video library',article('Lecture video library','<p>The current recordings include the textbook-cover opening and authorship/AI disclosure. Select a lecture to watch on YouTube, or open its Blackboard resources for slides and restricted readings.</p>'+''.join(f'<h2>Unit {u["id"]}: {escape(u["title"])}</h2>'+listing([l for l in LECTURES if l['unit']==u['id']]) for u in SITE['units'])))
lecture=next(l for l in LECTURES if l['id']=='3')
sections=json.loads((ROOT/'content/transcripts/lecture3-sections.json').read_text())
video=f'<div class="video-frame"><iframe src="https://www.youtube-nocookie.com/embed/{lecture["youtube_id"]}" title="Lecture 3: {escape(lecture["title"])}" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen loading="lazy"></iframe></div>'
body=f'<p class="entry-meta">Unit 1 · Lecture 3 · {duration(lecture["duration_seconds"])}</p>{video}<div class="resource-links"><a href="{escape(watch(lecture))}">Watch on YouTube</a><a href="{escape(lecture["blackboard_url"])}">Slides &amp; assigned readings · Bb sign-in</a><a href="@@BASE@@downloads/lecture3-narration.txt" download>Download narration TXT</a></div>'
body+='<p>What concentration will the cell approach, and how quickly will it get there? This lecture connects compartment diagrams, differential equations, phase diagrams, and exponential relaxation.</p><h2>Read alongside the lecture</h2><p>Chapters 2 and 3 of <em>Cellular Biophysics and Modeling</em>, and the Pieri and colleagues article. <a href="@@BASE@@readings/">Open the reading citations and DOI links</a>.</p><h2>Transcript</h2><p>The text below is the approved narration manuscript, including the authorship and AI disclosure. Timestamps open the corresponding section on YouTube.</p><nav class="lecture-toc" aria-label="Transcript sections"><ul>'
for section in sections:body+=f'<li><a href="#section-{section["page"]}">{duration(section["start_seconds"])} · {escape(section["title"])}</a></li>'
body+='</ul></nav>'
for section in sections:
    label='Opening' if section['page']==0 else f'Slide {section["page"]}'
    body+=f'<section class="transcript-section" id="section-{section["page"]}"><h3>{label}: {escape(section["title"])}</h3><p><a class="timestamp" href="{escape(watch(lecture,section["start_seconds"]))}" target="_blank" rel="noopener">{duration(section["start_seconds"])} · Open in video</a></p>'+''.join('<p>'+escape(p)+'</p>' for p in section['paragraphs'])+'</section>'
body+='<div class="resource-links"><a href="@@BASE@@units/1/">All Unit 1 lectures</a><a href="@@BASE@@videos/">Video library</a></div>'
page(lecture['study_route'],'Lecture 3: '+lecture['title'],article('Lecture 3: '+lecture['title'],body))
search='<form id="site-search" class="search-form" role="search"><label for="search-query">Search course topics and the Lecture 3 transcript</label><input id="search-query" name="q" type="search" placeholder="For example: calcium, Nernst, phase plane" required><button type="submit">Search</button></form><div id="search-results" aria-live="polite"></div><noscript><p>JavaScript is needed for search. Browse the <a href="@@BASE@@videos/">video library</a> or use the course menu.</p></noscript>'
page('/search/','Search',article('Search the course',search),False)
page('/404.html','Page not found',article('Page not found','<p>The requested page could not be found. <a href="@@BASE@@">Return to the course homepage</a> or browse the <a href="@@BASE@@videos/">video library</a>.</p>'),False)
for lec in LECTURES:
    if lec['id']!='3':INDEX.append({'title':f'Lecture {lec["id"]}: {lec["title"]}','route':watch(lec),'text':f'Unit {lec["unit"]}. {lec["title"]}. Current narrated lecture video, {duration(lec["duration_seconds"])}.'})
for route,record in PAGES.items():
    depth=len(route.strip('/').split('/')) if route.strip('/') and route.endswith('/') else 0
    base='../'*depth or './';dest=OUT/(route.strip('/')+'/index.html' if route.endswith('/') and route!='/' else 'index.html' if route=='/' else route.lstrip('/'));dest.parent.mkdir(parents=True,exist_ok=True)
    rendered=TEMPLATE.replace('@@TITLE@@',escape(record['title']+' | '+SITE['title'])).replace('@@CANONICAL@@',escape(SITE['url']+route)).replace('@@CONTENT@@',record['body']).replace('@@BASE@@',base);assert '@@' not in rendered;dest.write_text(rendered)
(OUT/'search-index.json').write_text(json.dumps(INDEX,ensure_ascii=False,separators=(',',':')))
url=SITE['url'];rss=f'<?xml version="1.0" encoding="utf-8"?><rss version="2.0"><channel><title>{xml_escape(SITE["title"])}</title><link>{url}/</link><description>Course updates for NSCI/APSC 351</description><item><title>{post_title}</title><link>{url}{post_route}</link><guid>{url}{post_route}</guid><pubDate>Sat, 05 Dec 2026 12:00:00 -0500</pubDate><description>{xml_escape(plain(post_body))}</description></item></channel></rss>'
(OUT/'feed.xml').write_text(rss);(OUT/'sitemap.xml').write_text('<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+xml_escape(url+r)+'</loc></url>' for r in PAGES if r!='/404.html')+'</urlset>');(OUT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+url+'/sitemap.xml\n');(OUT/'.nojekyll').write_text('')
(ROOT/'docs/build.json').write_text(json.dumps({'html_routes':list(PAGES),'searchable_items':len(INDEX),'lecture_videos':len(LECTURES),'complete_study_pages':['3'],'transcript_sections':len(sections),'build_requires':'Python >=3.11 and requirements.txt','public_reading_pdfs':0},indent=2)+'\n')
print(f'Built {len(PAGES)} HTML routes, {len(LECTURES)} lecture videos, {len(sections)} transcript sections.')
