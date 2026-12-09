'use strict';
document.documentElement.classList.add('js');
// Match the shared course-blog menu: section dropdowns and mobile toggle.
const navigation=document.getElementById('site-navigation');
const menuButton=navigation.querySelector('.menu-toggle');
const parentMenus=[...navigation.querySelectorAll('.menu-item-has-children')];
const mobileMenu=matchMedia('(max-width:800px)');
let suspendMenuSync=false;
// CSS owns visibility. Mirror its actual desktop hover/focus and mobile explicit
// states, including the collapsed primary menu, without changing link behavior.
function syncMenuExpansion(){
 if(suspendMenuSync)return;
 const primaryVisible=!mobileMenu.matches||navigation.classList.contains('toggled');
 menuButton.setAttribute('aria-expanded',String(primaryVisible));
 for(const item of parentMenus){
  const expanded=primaryVisible&&(item.classList.contains('focus')||
   (mobileMenu.matches?item.classList.contains('touch-open'):item.matches(':hover')));
  item.querySelector(':scope > a').setAttribute('aria-expanded',String(expanded));
 }
}
menuButton.addEventListener('click',()=>{navigation.classList.toggle('toggled');syncMenuExpansion();});
function closeOtherMobileMenus(current){
 if(!mobileMenu.matches)return;
 parentMenus.filter(item=>item!==current).forEach(item=>item.classList.remove('focus','touch-open'));
}
for(const item of parentMenus){
 const link=item.querySelector(':scope > a');
 const submenu=item.querySelector(':scope > .sub-menu');
 link.setAttribute('aria-controls',submenu.id);
 item.addEventListener('mouseenter',syncMenuExpansion);
 item.addEventListener('mouseleave',syncMenuExpansion);
 item.addEventListener('focusin',()=>{closeOtherMobileMenus(item);item.classList.add('focus');syncMenuExpansion();});
 item.addEventListener('focusout',event=>{if(!item.contains(event.relatedTarget))item.classList.remove('focus');syncMenuExpansion();});
 link.addEventListener('click',event=>{
  closeOtherMobileMenus(item);
  if(mobileMenu.matches&&!item.classList.contains('touch-open')){event.preventDefault();item.classList.add('touch-open');}
  syncMenuExpansion();
 });
}
navigation.addEventListener('keydown',event=>{
 if(event.key!=='Escape')return;
 event.preventDefault();
 const parent=document.activeElement.closest('.menu-item-has-children');
 const target=mobileMenu.matches?menuButton:parent?.querySelector(':scope > a');
 // Focus first: focusin opens ancestors, so clear their classes afterward.
 suspendMenuSync=true;
 target?.focus();
 navigation.classList.remove('toggled');
 navigation.querySelectorAll('.focus,.touch-open').forEach(item=>item.classList.remove('focus','touch-open'));
 suspendMenuSync=false;
 syncMenuExpansion();
});
mobileMenu.addEventListener('change',syncMenuExpansion);
syncMenuExpansion();
// Pure search helpers: keep lecture identity separate from numbers in prose/timestamps.
const normalize=s=>s.normalize('NFKD').replace(/\p{M}/gu,'').replace(/[‐‑‒–—−]/g,'-').replace(/[‘’]/g,"'").toLowerCase();
// Query word compounds share the existing AND-word behavior of spaced terms.
// Keep the display/offset normalizer above unchanged. An explicit minus sign,
// numeric range, or single-letter subtraction such as V-E stays one term.
function normalizeQuery(text){
 const separated=text.normalize('NFKD').replace(/(\p{L}[\p{L}\p{M}]*)[-‐‑‒–—](?=(\p{L}[\p{L}\p{M}]*))/gu,(compound,left,right)=>{
  const letters=word=>[...word.replace(/\p{M}/gu,'')].length;
  return letters(left)>1||letters(right)>1?left+' ':compound;
 });
 return normalize(separated);
}
function parseSearchQuery(query){
 const normalized=normalizeQuery(query).trim();
 const lecture=normalized.match(/\blecture\s*(\d+)([a-z]?)\b/);
 const lectureId=lecture?String(Number(lecture[1]))+lecture[2].toUpperCase():null;
 const topic=lecture?normalized.replace(lecture[0],' '):normalized;
 return {lectureId,words:topic.trim().split(/\s+/).filter(Boolean)};
}
function findSearchResults(index,query,selectedUnit='',selectedType=''){
 const {lectureId,words}=parseSearchQuery(query);
 const lectureMatches=row=>{
  if(!lectureId)return true;
  if(!row.lecture_id)return false;
  // A numbered lecture without a suffix includes its split parts (17A/17B, etc.).
  return row.lecture_id===lectureId||(/^\d+$/.test(lectureId)&&row.lecture_id.replace(/[A-Z]$/,'')===lectureId);
 };
 return index.filter(row=>(!selectedType||row.kind===selectedType)&&(!selectedUnit||String(row.unit)===selectedUnit)&&lectureMatches(row)&&words.every(word=>normalize(row.title+' '+row.text).includes(word))).sort((a,b)=>{
  if(lectureId){const rank=row=>row.kind==='transcript'?2:row.kind==='reading'?1:0;const studyFirst=rank(a)-rank(b);if(studyFirst)return studyFirst;}
  return Number(words.some(word=>normalize(b.title).includes(word)))-Number(words.some(word=>normalize(a.title).includes(word)));
 });
}
function emptySearchGuidance(index,query,selectedUnit='',selectedType=''){
 const noMatches=findSearchResults(index,query,selectedUnit,selectedType).length===0;
 const offerAllUnits=Boolean(selectedUnit)&&noMatches&&findSearchResults(index,query,'',selectedType).length>0;
 const offerAllTypes=Boolean(selectedType)&&noMatches&&findSearchResults(index,query,selectedUnit).length>0;
 const names={lecture:'lectures',reading:'readings or resources',transcript:'transcript passages'};
 const message=selectedType?'No '+names[selectedType]+(selectedUnit?' in Unit '+selectedUnit:'')+'.':selectedUnit?'No results in Unit '+selectedUnit+'.':'0 results';
 return {
  message,offerAllUnits,offerAllTypes,
  offerAllFilters:Boolean(selectedUnit&&selectedType)&&noMatches&&!offerAllUnits&&!offerAllTypes&&findSearchResults(index,query).length>0,
 };
}
function readSearchState(search){
 const params=new URLSearchParams(search);
 return {q:params.get('q')||'',unit:['1','2','3'].includes(params.get('unit'))?params.get('unit'):'',type:['lecture','reading','transcript'].includes(params.get('type'))?params.get('type'):''};
}
function searchStateURL(pathname,state){
 const params=new URLSearchParams();
 if(state.q)params.set('q',state.q);
 if(state.unit)params.set('unit',state.unit);
 if(state.type)params.set('type',state.type);
 return pathname+(params.size?'?'+params:'');
}
function searchResultHref(row,base,query){
 const href=row.route.startsWith('https://')?row.route:base+row.route.replace(/^\//,'');
 if(row.kind!=='transcript'||!parseSearchQuery(query).words.length)return href;
 const [path,fragment]=href.split('#');
 return path+(path.includes('?')?'&':'?')+new URLSearchParams({q:query})+(fragment?'#'+fragment:'');
}
// Map normalized matches back to the original text so spelling and accents survive.
function matchRanges(text,words){
 let folded='',offset=0;const positions=[];
 for(const character of text){
  const start=offset;offset+=character.length;
  const normalized=normalize(character);
  for(let i=0;i<normalized.length;i++)positions.push({start,end:offset});
  if(!normalized.length&&positions.length)positions[positions.length-1].end=offset;
  folded+=normalized;
 }
 const ranges=[];
 for(const word of new Set(words)){
  if(!word)continue;
  for(let at=folded.indexOf(word);at!==-1;at=folded.indexOf(word,at+1)){
   ranges.push([positions[at].start,positions[at+word.length-1].end]);
  }
 }
 ranges.sort((a,b)=>a[0]-b[0]||b[1]-a[1]);const merged=[];
 for(const range of ranges){
  const previous=merged[merged.length-1];
  if(previous&&range[0]<=previous[1])previous[1]=Math.max(previous[1],range[1]);
  else merged.push(range);
 }
 return merged;
}
function highlightExcerpt(container,text,words){
 let cursor=0;
 for(const [start,end] of matchRanges(text,words)){
  container.append(document.createTextNode(text.slice(cursor,start)));
  const mark=document.createElement('mark');mark.textContent=text.slice(start,end);container.append(mark);cursor=end;
 }
 container.append(document.createTextNode(text.slice(cursor)));
}
function searchExcerpt(text,words,length=240){
 const hit=matchRanges(text,words)[0];
 let start=hit?Math.max(0,hit[0]-Math.min(80,Math.floor(length/3))):0;
 // Expand to whitespace boundaries so scientific terms and Unicode stay whole.
 while(start>0&&!/\s/u.test(text[start-1])&&!/\s/u.test(text[start]))start--;
 let end=Math.min(text.length,Math.max(start+length,hit?hit[1]:0));
 while(end<text.length&&!/\s/u.test(text[end])&&!/\s/u.test(text[end-1]))end++;
 return (start?'… ':'')+text.slice(start,end).trim()+(end<text.length?' …':'');
}
function timestampPlayerURL(source,seconds){
 const start=Number(seconds);
 if(!Number.isFinite(start)||start<0)return null;
 const url=new URL(source);
 url.searchParams.set('start',String(Math.floor(start)));
 url.searchParams.set('autoplay','1');
 url.searchParams.set('playsinline','1');
 return url.href;
}
function searchResultMetadata(row){
 // Retain the assignment's original label, including optional and unannotated copies.
 return row.kind==='reading'&&row.reading_category?'Unit '+row.unit+' · '+row.reading_category:'';
}
function bibliographyMatches(text,query){
 const words=normalizeQuery(query).trim().split(/\s+/).filter(Boolean);
 const value=normalize(text);
 return words.every(word=>value.includes(word));
}
// Printed lists retain the current selection and explicitly identify its scope.
function readingPrintSummary(unit,required,count){
 return 'Reading list: '+(unit?'Unit '+unit:'All units')+' · '+(required?'Required only':'All readings and resources')+' · '+count+' entries.';
}
function bibliographyPrintSummary(query,count,total){
 return 'Bibliography: '+(query.trim()?'Author/title filter “'+query.trim()+'”':'All authors and titles')+' · '+count+' of '+total+' works and resources.';
}
const form=document.getElementById('site-search');
if(form){
 const field=form.querySelector('input'),unit=form.querySelector('#search-unit'),type=form.querySelector('#search-type'),results=document.getElementById('search-results');let index,searchVersion=0;
 const more=document.createElement('button');
 more.type='button';more.className='search-more';more.textContent='Show more results';
 more.setAttribute('aria-controls','search-results');more.hidden=true;results.after(more);
 function resultArticle(row,words,query){
  const article=document.createElement('article');article.className='search-result';
  const heading=document.createElement('h2'),link=document.createElement('a'),snippet=document.createElement('p');
  link.href=searchResultHref(row,document.body.dataset.base,query);
  if(row.kind==='reading')highlightExcerpt(link,row.title,words);else link.textContent=row.title;
  heading.append(link);
  const excerpt=row.kind==='reading'?null:searchExcerpt(row.text,words);
  if(excerpt!==null)highlightExcerpt(snippet,excerpt,words);
  article.append(heading);
  const metadata=searchResultMetadata(row);
  if(metadata){const label=document.createElement('p');label.className='search-result-meta';highlightExcerpt(label,metadata,words);article.append(label);}
  if(excerpt!==null)article.append(snippet);return article;
 }
 async function search(query,selectedUnit=unit.value,selectedType=type.value){
  const version=++searchVersion;
  more.hidden=true;more.onclick=null;results.textContent='Searching…';
  try{
   if(!index){const response=await fetch(document.body.dataset.base+'search-index.json?v='+encodeURIComponent(document.body.dataset.searchVersion));if(!response.ok)throw Error('Search index unavailable');index=await response.json();}
   // A later submission owns the results even if an earlier fetch finishes last.
   if(version!==searchVersion)return;
   const {lectureId,words}=parseSearchQuery(query);if(!words.length&&!lectureId){results.textContent='Enter a topic or phrase.';return;}
   const found=findSearchResults(index,query,selectedUnit,selectedType);
   const count=document.createElement('p'),list=document.createElement('div');let shown=0;
   results.replaceChildren(count,list);
   function showNext(moveFocus=false){
    const next=found.slice(shown,shown+30).map(row=>resultArticle(row,words,query));
    list.append(...next);shown+=next.length;
    count.textContent=found.length?'Showing '+shown+' of '+found.length+' result'+(found.length===1?'':'s'):'0 results';
    more.hidden=shown===found.length;
    // Keep keyboard readers at the first newly revealed result, including the final batch.
    if(moveFocus&&next.length)next[0].querySelector('a').focus();
   }
   more.onclick=()=>showNext(true);showNext();
   if(!found.length){
    const guidance=emptySearchGuidance(index,query,selectedUnit,selectedType);
    count.textContent=guidance.message;
    const recoveries=[
     [guidance.offerAllUnits,'Search all units','',selectedType],
     [guidance.offerAllTypes,'Search all result types',selectedUnit,''],
     [guidance.offerAllFilters,'Clear search filters','',''],
    ];
    for(const [show,label,nextUnit,nextType] of recoveries){
     if(!show)continue;
     const params=new URLSearchParams({q:query});
     if(nextUnit)params.set('unit',nextUnit);
     if(nextType)params.set('type',nextType);
     const link=document.createElement('a');link.className='search-recovery';
     link.href=location.pathname+'?'+params;link.textContent=label;
     link.addEventListener('click',event=>{event.preventDefault();unit.value=nextUnit;type.value=nextType;runSearch();field.focus();});
     results.append(link);
    }
   }
  }catch(error){
   if(version!==searchVersion)return;
   index=undefined;more.hidden=true;
   const message=document.createElement('p');message.textContent='Search could not load. Try again or browse the course materials.';
   const actions=document.createElement('div');actions.className='search-error-actions';
   const retry=document.createElement('button');retry.type='button';retry.className='search-more';retry.textContent='Retry search';
   retry.addEventListener('click',()=>{field.focus();runSearch();});
   actions.append(retry);
   for(const [route,label] of [['videos/','Browse lectures'],['readings/','Browse readings']]){
    const link=document.createElement('a');link.className='search-recovery';link.href=document.body.dataset.base+route;link.textContent=label;actions.append(link);
   }
   results.replaceChildren(message,actions);
  }
 }
 function runSearch(){
  const state={q:field.value.trim(),unit:unit.value,type:type.value};
  const nextURL=searchStateURL(location.pathname,state);
  // A distinct submission/filter change is a step the browser can revisit.
  if(location.pathname+location.search!==nextURL)history.pushState(null,'',nextURL);
  search(state.q);
 }
 function restoreSearch(){
  const state=readSearchState(location.search);
  field.value=state.q;unit.value=state.unit;type.value=state.type;
  if(state.q)search(state.q);
  else{++searchVersion;results.textContent='';more.hidden=true;more.onclick=null;}
 }
 form.addEventListener('submit',event=>{event.preventDefault();runSearch();});
 unit.addEventListener('change',runSearch);
 type.addEventListener('change',runSearch);
 window.addEventListener('popstate',restoreSearch);
 restoreSearch();

}

// A timestamp remains a normal YouTube link without JS or on modified clicks.
const lectureVideo=document.getElementById('lecture-video');
if(lectureVideo){
 const frame=lectureVideo.querySelector('iframe');
 const returnParagraph=document.createElement('p');returnParagraph.className='video-return';returnParagraph.hidden=true;
 const returnLink=document.createElement('a');returnLink.textContent='Return to transcript passage';returnParagraph.append(returnLink);lectureVideo.after(returnParagraph);
 let activeTimestamp;
 returnLink.addEventListener('click',()=>{
  if(activeTimestamp){activeTimestamp.closest('details').open=true;requestAnimationFrame(()=>activeTimestamp.focus({preventScroll:true}));}
 });
 for(const link of document.querySelectorAll('a.timestamp[data-start-seconds]')){
  link.textContent=link.textContent.replace('Open in video','Play here');
  link.parentElement.querySelector('.video-external').hidden=false;
  link.addEventListener('click',event=>{
   if(event.button!==0||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;
   const source=timestampPlayerURL(frame.src,link.dataset.startSeconds);
   if(!source)return;
   event.preventDefault();activeTimestamp=link;
   returnLink.href='#'+link.closest('details').id;returnParagraph.hidden=false;
   frame.loading='eager';frame.src=source;
   lectureVideo.focus({preventScroll:true});lectureVideo.scrollIntoView({block:'start'});
  });
 }
}

// Native disclosures retain keyboard support and all canonical text without JS.
const transcript=document.getElementById('transcript-sections');
if(transcript){
 const sections=[...transcript.querySelectorAll('details.transcript-section')];
 const controls=document.querySelector('.transcript-controls');
 sections.forEach(section=>{section.open=false;});
 controls.hidden=false;
 for(const button of controls.querySelectorAll('button')){
  button.addEventListener('click',()=>{
   const expand=button.dataset.transcriptAction==='expand';
   sections.forEach(section=>{section.open=expand;});
  });
 }
 function sectionForHash(hash){
  try{
   const target=document.getElementById(decodeURIComponent(hash.slice(1)));
   return target&&transcript.contains(target)?target.closest('details.transcript-section'):null;
  }catch{return null;}
 }
 function highlightPassage(section){
  for(const mark of transcript.querySelectorAll('mark.search-term'))mark.replaceWith(document.createTextNode(mark.textContent));
  const {words}=parseSearchQuery(new URLSearchParams(location.search).get('q')||'');
  if(!words.length)return;
  // Only narration paragraphs: keep timestamps and navigation links intact.
  for(const paragraph of section.querySelectorAll('.transcript-body > p')){
   if(paragraph.querySelector('a'))continue;
   const text=paragraph.textContent;paragraph.replaceChildren();
   highlightExcerpt(paragraph,text,words);
   paragraph.querySelectorAll('mark').forEach(mark=>mark.classList.add('search-term'));
  }
 }
 function revealHash(){
  const section=sectionForHash(location.hash);
  if(section){
   section.open=true;highlightPassage(section);
   requestAnimationFrame(()=>section.scrollIntoView({block:'start'}));
  }
 }
 // Open before native anchor navigation, including reselecting the same hash.
 for(const link of document.querySelectorAll('.lecture-toc a[href^="#"]')){
  link.addEventListener('click',()=>{
   const section=sectionForHash(link.hash);
   if(section){
    section.open=true;highlightPassage(section);
    requestAnimationFrame(()=>section.scrollIntoView({block:'start'}));
   }
  });
 }
 window.addEventListener('hashchange',revealHash);
 revealHash();
 // Printed transcripts always include every passage; restore the screen state.
 let beforePrint;
 window.addEventListener('beforeprint',()=>{
  if(!beforePrint)beforePrint=sections.map(section=>section.open);
  sections.forEach(section=>{section.open=true;});
 });
 window.addEventListener('afterprint',()=>{
  if(beforePrint)sections.forEach((section,index)=>{section.open=beforePrint[index];});
  beforePrint=null;
 });
}

// Preserve the full bibliography in HTML; filter only its catalog-assigned groups.
const readingFilters=document.getElementById('reading-filters');
if(readingFilters){
 const checkbox=document.getElementById('required-readings-only'),unit=document.getElementById('reading-unit');
 const lectures=[...document.querySelectorAll('.reading-lecture')];
 const groups=[...document.querySelectorAll('.reading-group[data-reading-required]')];
 const jumpGroups=[...document.querySelectorAll('.reading-jump-groups > section')];
 const status=document.getElementById('reading-filter-status');
 const selected=lecture=>!unit.value||lecture.dataset.readingUnit===unit.value;
 const count=()=>groups.filter(group=>selected(group.closest('.reading-lecture'))&&(!checkbox.checked||group.dataset.readingRequired==='true')).reduce((total,group)=>total+group.querySelectorAll('li').length,0);
 readingFilters.hidden=false;
 const initial=new URLSearchParams(location.search);
 checkbox.checked=initial.get('required')==='1';
 if([...unit.options].some(option=>option.value===initial.get('unit')))unit.value=initial.get('unit');
 function targetForHash(){
  try{return document.getElementById(decodeURIComponent(location.hash.slice(1)));}catch{return null;}
 }
 function targetHidden(){
  const target=targetForHash(),lecture=target?.closest('.reading-lecture');
  return Boolean(lecture&&(!selected(lecture)||(checkbox.checked&&target.closest('.reading-group[data-reading-required="false"]'))));
 }
 function updateURL(clearHash=false){
  const url=new URL(location.href);
  if(checkbox.checked)url.searchParams.set('required','1');else url.searchParams.delete('required');
  if(unit.value)url.searchParams.set('unit',unit.value);else url.searchParams.delete('unit');
  if(clearHash)url.hash='';
  history.replaceState(null,'',url.pathname+url.search+url.hash);
 }
 function applyFilter(){
  lectures.forEach(lecture=>{lecture.hidden=!selected(lecture);});
  jumpGroups.forEach(group=>{group.hidden=!selected(group);});
  document.querySelector('.reading-jump-groups').classList.toggle('single-unit',Boolean(unit.value));
  groups.forEach(group=>{group.hidden=checkbox.checked&&group.dataset.readingRequired!=='true';});
  status.textContent=(checkbox.checked?'Showing '+count()+' required entries':'Showing all '+count()+' reading and resource entries')+(unit.value?' in Unit '+unit.value:'')+'.';
  document.getElementById('reading-print-summary').textContent=readingPrintSummary(unit.value,checkbox.checked,count());
 }
 function revealCitation(){
  const target=targetForHash(),lecture=target?.closest('.reading-lecture');
  if(!lecture||!targetHidden())return;
  if(!selected(lecture))unit.value=lecture.dataset.readingUnit;
  if(checkbox.checked&&target.closest('.reading-group[data-reading-required="false"]'))checkbox.checked=false;
  applyFilter();updateURL();
  requestAnimationFrame(()=>target.scrollIntoView({block:'start'}));
 }
 function changeFilter(){const clearHash=targetHidden();applyFilter();updateURL(clearHash);}
 checkbox.addEventListener('change',changeFilter);unit.addEventListener('change',changeFilter);
 applyFilter();revealCitation();
 window.addEventListener('hashchange',revealCitation);
}

// Static author bibliography: preserve every entry without JavaScript.
const bibliographyFilter=document.getElementById('bibliography-filter');
if(bibliographyFilter){
 const input=document.getElementById('bibliography-query'),clear=document.getElementById('bibliography-clear'),status=document.getElementById('bibliography-filter-status');
 const entries=[...document.querySelectorAll('[data-bibliography-entry]')],sections=[...document.querySelectorAll('[data-bibliography-group]')];
 const letters=[...document.querySelectorAll('[data-bibliography-letter]')],jump=document.querySelector('.bibliography-jump');
 bibliographyFilter.hidden=false;input.value=new URLSearchParams(location.search).get('q')||'';
 function hashTarget(){try{return document.getElementById(decodeURIComponent(location.hash.slice(1)));}catch{return null;}}
 function hiddenTarget(){const target=hashTarget();return target&&Boolean(target.closest('[data-bibliography-entry][hidden], [data-bibliography-group][hidden]'));}
 function updateURL(clearHash=false){
  const url=new URL(location.href),query=input.value.trim();
  if(query)url.searchParams.set('q',query);else url.searchParams.delete('q');
  if(clearHash)url.hash='';history.replaceState(null,'',url.pathname+url.search+url.hash);
 }
 function apply(update=true){
  entries.forEach(entry=>{entry.hidden=!bibliographyMatches(entry.dataset.bibliographyText,input.value);});
  sections.forEach(section=>{section.hidden=!section.querySelector('[data-bibliography-entry]:not([hidden])');});
  letters.forEach(letter=>{letter.hidden=sections.find(section=>section.dataset.bibliographyGroup===letter.dataset.bibliographyLetter).hidden;});
  const count=entries.filter(entry=>!entry.hidden).length;jump.hidden=count===0;
  document.getElementById('bibliography-print-summary').textContent=bibliographyPrintSummary(input.value,count,entries.length);
  status.textContent=count?'Showing '+count+' of '+entries.length+' works and resources.':'No works or resources match. Clear the filter to show all '+entries.length+' entries.';
  if(update)updateURL(hiddenTarget());
 }
 function revealHash(){
  if(hiddenTarget()){input.value='';apply(false);updateURL();}
  const target=hashTarget();if(target){target.scrollIntoView({block:'start'});target.focus({preventScroll:true});}
 }
 bibliographyFilter.addEventListener('submit',event=>{event.preventDefault();apply();});
 input.addEventListener('input',()=>apply());
 clear.addEventListener('click',()=>{input.value='';apply();input.focus();});
 window.addEventListener('hashchange',revealHash);apply(false);revealHash();
}

// Browser printing preserves each list's current filters and scope summary.
for(const button of document.querySelectorAll('[data-print-list]')){
 button.addEventListener('click',()=>window.print());
}
