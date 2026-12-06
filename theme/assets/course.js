'use strict';
document.documentElement.classList.add('js');
// Match the shared course-blog menu: section dropdowns and mobile toggle.
const navigation=document.getElementById('site-navigation');
const menuButton=navigation.querySelector('.menu-toggle');
menuButton.addEventListener('click',()=>{const open=navigation.classList.toggle('toggled');menuButton.setAttribute('aria-expanded',String(open));});
for(const item of navigation.querySelectorAll('.menu-item-has-children')){
 const link=item.querySelector(':scope > a');
 item.addEventListener('focusin',()=>item.classList.add('focus'));
 item.addEventListener('focusout',event=>{if(!item.contains(event.relatedTarget))item.classList.remove('focus');});
 link.addEventListener('click',event=>{if(matchMedia('(max-width:800px)').matches&&!item.classList.contains('touch-open')){event.preventDefault();item.classList.add('touch-open');}});
}
navigation.addEventListener('keydown',event=>{if(event.key==='Escape'){navigation.classList.remove('toggled');menuButton.setAttribute('aria-expanded','false');navigation.querySelectorAll('.focus,.touch-open').forEach(item=>item.classList.remove('focus','touch-open'));menuButton.focus();}});
const form=document.getElementById('site-search');
if(form){
 const field=form.querySelector('input'),results=document.getElementById('search-results');let index;
 const normalize=s=>s.normalize('NFKD').replace(/\p{M}/gu,'').toLowerCase();
 async function search(query){
  results.textContent='Searching…';
  try{
   if(!index){const response=await fetch(document.body.dataset.base+'search-index.json');if(!response.ok)throw Error('Search index unavailable');index=await response.json();}
   const words=normalize(query).trim().split(/\s+/).filter(Boolean);if(!words.length){results.textContent='Enter a topic or phrase.';return;}
   const found=index.filter(row=>words.every(w=>normalize(row.title+' '+row.text).includes(w))).sort((a,b)=>Number(words.some(w=>normalize(b.title).includes(w)))-Number(words.some(w=>normalize(a.title).includes(w))));
   results.textContent=found.length+' result'+(found.length===1?'':'s');
   for(const row of found.slice(0,30)){const article=document.createElement('article');article.className='search-result';const heading=document.createElement('h2'),link=document.createElement('a'),snippet=document.createElement('p');link.href=row.route.startsWith('https://')?row.route:document.body.dataset.base+row.route.replace(/^\//,'');link.textContent=row.title;heading.append(link);const hits=words.map(word=>normalize(row.text).indexOf(word)).filter(index=>index>=0);const start=hits.length?Math.max(0,Math.min(...hits)-80):0;snippet.textContent=(start?'…':'')+row.text.slice(start,start+240)+'…';article.append(heading,snippet);results.append(article);}
  }catch(error){results.textContent='Search could not load. You can still browse the course menu and video library.';}
 }
 form.addEventListener('submit',event=>{event.preventDefault();const query=field.value.trim();history.replaceState(null,'','?q='+encodeURIComponent(query));search(query);});
 const initial=new URLSearchParams(location.search).get('q');if(initial){field.value=initial;search(initial);}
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
 function revealHash(){
  const section=sectionForHash(location.hash);
  if(section){
   section.open=true;
   requestAnimationFrame(()=>section.scrollIntoView({block:'start'}));
  }
 }
 // Open before native anchor navigation, including reselecting the same hash.
 for(const link of document.querySelectorAll('.lecture-toc a[href^="#"]')){
  link.addEventListener('click',()=>{
   const section=sectionForHash(link.hash);
   if(section){
    section.open=true;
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
