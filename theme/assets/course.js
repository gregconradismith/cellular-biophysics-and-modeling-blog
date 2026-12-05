'use strict';
document.documentElement.classList.add('js');
const menuButton=document.querySelector('.menu-toggle');
menuButton?.addEventListener('click',()=>{const menu=document.getElementById('course-menu');const open=menu.classList.toggle('is-open');menuButton.setAttribute('aria-expanded',String(open));});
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
   for(const row of found.slice(0,30)){const article=document.createElement('article');article.className='search-result';const heading=document.createElement('h2'),link=document.createElement('a'),snippet=document.createElement('p');link.href=row.route.startsWith('https://')?row.route:document.body.dataset.base+row.route.replace(/^\//,'');link.textContent=row.title;heading.append(link);snippet.textContent=row.text.slice(0,210)+'…';article.append(heading,snippet);results.append(article);}
  }catch(error){results.textContent='Search could not load. You can still browse the course menu and video library.';}
 }
 form.addEventListener('submit',event=>{event.preventDefault();const query=field.value.trim();history.replaceState(null,'','?q='+encodeURIComponent(query));search(query);});
 const initial=new URLSearchParams(location.search).get('q');if(initial){field.value=initial;search(initial);}
}
