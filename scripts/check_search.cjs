// Exercise the actual browser search helpers against the generated course index.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const root=path.resolve(__dirname,'..');
const source=fs.readFileSync(path.join(root,'theme/assets/course.js'),'utf8');
const helpers=source.slice(source.indexOf('// Pure search helpers:'),source.indexOf("const form=document.getElementById('site-search');"));
const context={URLSearchParams,URL};vm.createContext(context);vm.runInContext(helpers,context);
const index=JSON.parse(fs.readFileSync(path.join(root,'dist/search-index.json'),'utf8'));
const lectures=JSON.parse(fs.readFileSync(path.join(root,'content/lectures.json'),'utf8'));
const assigned=JSON.parse(fs.readFileSync(path.join(root,'content/assigned-talks.json'),'utf8'));
const resources=JSON.parse(fs.readFileSync(path.join(root,'content/resources.json'),'utf8'));
resources[assigned.id]={core_readings:[],recommended_readings:assigned.recommended_readings};
const readingCount=Object.values(resources).reduce((sum,resource)=>sum+['core_readings','optional_resources','recommended_readings','additional_originals'].reduce((n,group)=>n+(resource[group]||[]).length,0),0);
assert.equal(readingCount,160);
const find=(q,unit='',type='')=>context.findSearchResults(index,q,unit,type);
const routes=rows=>rows.map(row=>row.route).join('\n');
let checks=0;
for(const id of [...lectures.map(row=>row.id),'19C']){
 const expected=index.filter(row=>row.lecture_id===id);
 assert(expected.length>0,id);
 for(const query of ['lecture'+id,'Lecture '+id.toLowerCase()]){
  const found=find(query);assert.equal(found.length,expected.length,query);
  assert.deepEqual(found.map(row=>row.route).sort(),expected.map(row=>row.route).sort(),query);
  assert.notEqual(found[0].kind,'transcript',query+' must put the study/assigned-talk entry first');checks++;
 }
}
for(const [query,ids] of [['lecture 17',['17A','17B']],['lecture19',['19A','19B','19C']],['lecture20',['20A','20B']]]){
 const found=find(query);assert.deepEqual([...new Set(found.map(row=>row.lecture_id))].sort(),ids);checks++;
}
assert.equal(routes(find('lecture01')),routes(find('lecture 1')));checks++;
for(const query of ['lecture0','lecture99','lecture19D']){assert.equal(find(query).length,0,query);checks++;}
assert.equal(find('lecture9','3').length,0);checks++;
assert.equal(routes(find('lecture9','2')),routes(find('lecture9')));checks++;
const calcium=find('lecture 9 calcium');assert(calcium.length>0);
assert(calcium.every(row=>row.lecture_id==='9'&&(row.title+' '+row.text).toLowerCase().includes('calcium')));checks++;
assert.equal(routes(find('calcium Lecture9')),routes(calcium));checks++;
for(const [a,b] of [['hodgkin-huxley','hodgkin–huxley'],['morris-lecar','morris–lecar'],["brain's",'brain’s']]){
 assert.equal(routes(find(a)),routes(find(b)));checks++;
}
// Alphabetic word compounds behave exactly like their spaced queries,
// including result ordering, exact lecture identity and active filters.
const compoundQueries=[
 ['phase plane','phase-plane','phase–plane','phase‑plane'],
 ['Hodgkin Huxley','Hodgkin-Huxley','Hodgkin–Huxley'],
 ['Morris Lecar','Morris-Lecar','Morris–Lecar'],
 ['Nernst equation','Nernst-equation','Nernst–equation'],
 ['lecture9 Hodgkin Huxley','lecture9 Hodgkin-Huxley','Lecture 9 Hodgkin–Huxley'],
];
for(const [spaced,...variants] of compoundQueries){
 assert(find(spaced).length>0,spaced);
 for(const variant of variants){
  for(const [unit,type] of [['',''],['2',''],['2','reading'],['2','transcript']]){
   assert.equal(routes(find(variant,unit,type)),routes(find(spaced,unit,type)),variant+' / '+unit+' / '+type);checks++;
  }
 }
}
const compoundFixture=[
 {route:'/compound/',title:'Two-dimensional–phase‑plane',text:'',unit:2,lecture_id:'9',kind:'transcript'},
 {route:'/unrelated/',title:'Phase only',text:'',unit:1,lecture_id:'1',kind:'lecture'},
];
for(const query of ['two dimensional phase plane','two-dimensional-phase-plane','two–dimensional–phase–plane']){
 assert.equal(routes(context.findSearchResults(compoundFixture,query)),'/compound/');checks++;
}
// These are mathematical terms rather than word compounds; signs/ranges
// retain their previous literal matching and are never removed from display.
for(const [query,words] of [
 ['V-E',['v-e']],['V−E',['v-e']],['-70',['-70']],['−70',['-70']],
 ['10-20',['10-20']],['10–20',['10-20']],['Na+-K+',['na+-k+']],
]){
 assert.deepEqual(Array.from(context.parseSearchQuery(query).words),words,query);checks++;
}
assert.equal(routes(find('-70')),routes(find('−70')));checks++;
assert.equal(routes(find('10-20')),routes(find('10–20')));checks++;
assert.equal(context.parseSearchQuery('---').words.join('|'),'---');checks++;
assert(find('calcium','2').every(row=>row.unit===2));checks++;
assert.equal(index.filter(row=>row.kind==='transcript'&&row.lecture_id).length,998);checks++;
// Recovery must preserve the filter until the reader explicitly broadens it.
for(const [query,unit,offer] of [['lecture9','1',true],['lecture 9 calcium','1',true],['lecture9','2',false],['lecture9','',false],['lecture99','1',false],['no-such-course-topic-xyz','1',false]]){
 const guidance=context.emptySearchGuidance(index,query,unit);
 assert.equal(guidance.offerAllUnits,offer,query+' / '+unit);
 assert.equal(guidance.message,unit?'No results in Unit '+unit+'.':'0 results');checks++;
}
// Reading-only matches go directly to permanent citation fragments, with no page-top duplicates.
const readingRows=index.filter(row=>row.kind==='reading');assert.equal(readingRows.length,readingCount);checks++;
for(const [query,lectureId] of [['Schneider','1'],['lecture1 Schneider','1'],['Nauta','1']]){
 const found=find(query);const readingHits=found.filter(row=>row.kind==='reading');
 assert.equal(readingHits.length,1,query);assert.equal(readingHits[0].lecture_id,lectureId);
 assert(readingHits[0].route.startsWith('/readings/#reading-'));
 assert.equal(found[0].kind,'reading',query+' must lead with the citation');
 assert(!found.some(row=>row.route==='/readings/'||row.route==='/lectures/lecture-1/'));checks++;
}
assert(find('Nauta').some(row=>row.kind==='transcript'));checks++;
assert.equal(find('Schneider','2').length,0);checks++;
assert.equal(context.emptySearchGuidance(index,'Schneider','2').offerAllUnits,true);checks++;
for(const lecture of lectures){
 const found=find('lecture'+lecture.id);assert.equal(found[0].route,lecture.study_route);
 const firstPassage=found.findIndex(row=>row.kind==='transcript');
 const lastReading=found.reduce((last,row,i)=>row.kind==='reading'?i:last,-1);
 assert(lastReading>0&&lastReading<firstPassage);checks++;
}
// Assigned talks use one study hit and two paper hits, with no synthetic transcript.
const assignedHits=find('lecture'+assigned.id);
assert.equal(assignedHits[0].route,assigned.study_route);checks++;
assert.equal(assignedHits.filter(row=>row.kind==='reading').length,2);checks++;
assert.equal(assignedHits.filter(row=>row.kind==='transcript').length,0);checks++;
for(const reading of assigned.recommended_readings){
 assert.equal(byReadingId(assignedHits,reading.reading_id).route,'/readings/#'+reading.reading_id);checks++;
}
function byReadingId(rows,id){return rows.find(row=>row.reading_id===id);}
for(const talk of assigned.talks){
 const found=find(talk.speaker,'3','lecture');
 assert(found.some(row=>row.route===assigned.study_route),talk.speaker);checks++;
}
// Citation metadata remains visible regardless of where the excerpt starts.
for(const row of readingRows){
 assert(row.reading_category&&Number.isInteger(row.unit));
 assert.equal(context.searchResultMetadata(row),'Unit '+row.unit+' · '+row.reading_category);checks++;
}
const byId=id=>readingRows.find(row=>row.reading_id===id);
assert.equal(context.searchResultMetadata(byId('reading-3-3')),'Unit 1 · Required reading');checks++;
assert.equal(context.searchResultMetadata(byId('reading-3-6')),'Unit 1 · Additional materials (unannotated originals)');checks++;
assert.equal(context.searchResultMetadata(byId('reading-9-8')),'Unit 2 · Further reading (optional)');checks++;
assert.equal(context.searchResultMetadata({kind:'transcript',unit:2}), '');checks++;
assert.equal(context.searchResultMetadata({kind:'lecture',unit:3}), '');checks++;
assert.equal(context.searchResultMetadata({kind:'reading',unit:1}), '');checks++;
// Bibliography filtering uses literal, accent-tolerant words in authors/titles.
// Use the build's canonical reading-citation resolver, including assigned papers.
const bibliography=JSON.parse(require('node:child_process').execFileSync('python3',[path.join(root,'scripts/bibliography_citations.py')],{encoding:'utf8'})).works;
assert.equal(bibliography.length,120);
const bibFind=query=>bibliography.filter(work=>context.bibliographyMatches((work.sort_author||'')+' '+work.citation,query));
for(const [query,count] of [['',bibliography.length],['Smith 2019',19],['Crandall corticothalamic',1],['Sherman ongoing cortical',1],['heeger',1],['David membrane equation',1],['edelstein keshet',3],['mccormick',6],['no-such-author-xyz',0]]){
 assert.equal(bibFind(query).length,count,query);checks++;
}
assert.equal(context.bibliographyMatches('Ölveczky – neural rhythms','olveczky rhythms'),true);checks++;
assert.equal(context.bibliographyMatches('Chapter [x]','[x]'),true);checks++;
assert.equal(context.bibliographyMatches('Chapter [x]','.*'),false);checks++;
for(const query of ['Hodgkin Huxley','Hodgkin-Huxley','Hodgkin–Huxley']){
 assert.equal(bibFind(query).map(work=>work.id).join(','),bibFind('Hodgkin Huxley').map(work=>work.id).join(','));checks++;
}
assert.equal(context.bibliographyMatches('Café-like methods','Café-like'),true);checks++;

const resourceIds=['reading-2-3','reading-2-4','reading-2-5','reading-3-5','reading-7-8','reading-8-3','reading-9-3','reading-13-2','reading-13-3','reading-17a-3'];
for(const id of resourceIds){assert(byId(id).title.includes(' · Resource: '),id);checks++;}
assert.equal(readingRows.filter(row=>row.title.includes(' · Resource: ')).length,10);checks++;
for(const id of ['reading-5-3','reading-8-2','reading-11-3','reading-20a-7','reading-20b-6']){assert(byId(id).title.includes(' · Reading: '),id);checks++;}
// Print summaries name the filtered scope; the separate viewing resource adds
// one UI entry while the existing reading/resource catalog and search remain unchanged.
for(const [unit,required,count,expected] of [
 ['2',true,16,'Reading list: Unit 2 · Required only · 16 entries.'],
 ['',false,readingCount+1,`Reading list: All units · All readings and resources · ${readingCount+1} entries.`],
 ['3',false,readingRows.filter(row=>row.unit===3).length+1,'Reading list: Unit 3 · All readings and resources · 61 entries.'],
]){assert.equal(context.readingPrintSummary(unit,required,count),expected);checks++;}
for(const [query,count,total,expected] of [
 ['Hille',3,bibliography.length,`Bibliography: Author/title filter “Hille” · 3 of ${bibliography.length} works and resources.`],
 ['',bibliography.length,bibliography.length,`Bibliography: All authors and titles · ${bibliography.length} of ${bibliography.length} works and resources.`],
 [' <x> ',0,bibliography.length,`Bibliography: Author/title filter “<x>” · 0 of ${bibliography.length} works and resources.`],
]){assert.equal(context.bibliographyPrintSummary(query,count,total),expected);checks++;}
// Result types must compose with exact lecture IDs and unit filters.
assert.equal(find('calcium','','reading').length,7);checks++;
assert.equal(find('calcium','','transcript').length,127);checks++;
assert.equal(find('lecture9','','lecture').length,1);checks++;
assert.equal(find('lecture19','','lecture').map(row=>row.lecture_id).sort().join(','),'19A,19B,19C');checks++;
assert.equal(index.filter(row=>row.kind==='lecture').length,25);checks++;
for(const query of ['calcium','Nauta','lecture19','Schneider','lecture9','no-such-course-topic-xyz']){
 for(const selectedUnit of ['','1','2','3']){
  for(const type of ['lecture','reading','transcript']){
   assert.equal(routes(find(query,selectedUnit,type)),routes(find(query,selectedUnit).filter(row=>row.kind===type)));
   checks++;
  }
 }
}
// Each offered broadening must yield matches while preserving the other constraint.
for(const [query,unit,type,units,types,all] of [
 ['lecture9','1','reading',true,false,false],
 ['Schneider','2','reading',true,false,false],
 ['Schneider','1','lecture',false,true,false],
 ['Schneider','2','lecture',false,false,true],
 ['lecture99','2','reading',false,false,false],
 ['calcium','2','reading',false,false,false],
]){
 const guidance=context.emptySearchGuidance(index,query,unit,type);
 assert.equal(guidance.offerAllUnits,units);assert.equal(guidance.offerAllTypes,types);assert.equal(guidance.offerAllFilters,all);checks++;
}
// Search state URLs round-trip safely for Back/Forward and shared links.
for(const state of [
 {q:'calcium',unit:'2',type:'reading'},
 {q:'Hodgkin–Huxley',unit:'',type:'transcript'},
 {q:'lecture9 phase‑plane',unit:'2',type:'transcript'},
 {q:'Na+ & K+',unit:'1',type:''},
 {q:'<script>alert(1)</script>',unit:'',type:'reading'},
 {q:'',unit:'',type:''},
]){
 const url=context.searchStateURL('/course/search/',state);
 assert.equal(JSON.stringify(context.readSearchState(url.includes('?')?url.slice(url.indexOf('?')):'')),JSON.stringify(state));checks++;
}
assert.equal(context.readSearchState('?q=test&unit=99&type=invalid').unit,'');
assert.equal(context.readSearchState('?q=test&unit=99&type=invalid').type,'');checks++;
const passage={route:'/lectures/lecture-9/#section-9',kind:'transcript'};
const destination=context.searchResultHref(passage,'../','lecture9 Na+ & K+');
assert.equal(destination,'../lectures/lecture-9/?q=lecture9+Na%2B+%26+K%2B#section-9');checks++;
assert.equal(context.searchResultHref(passage,'../','lecture9'),'../lectures/lecture-9/#section-9');checks++;
const citation={route:'/readings/#reading-1-11',kind:'reading'};
assert.equal(context.searchResultHref(citation,'../','Schneider'),'../readings/#reading-1-11');checks++;
// Literal matching must preserve accents, superscripts, punctuation and UTF-16 offsets.
for(const [text,words,expected] of [
 ['Hodgkin–Huxley',['hodgkin-huxley'],['Hodgkin–Huxley']],
 ['Café café',['cafe'],['Café','café']],
 ['Ca²⁺ current',['ca2+'],['Ca²⁺']],
 ['🧠 calcium calcium',['calcium'],['calcium','calcium']],
 ['brain’s signals',["brain's"],['brain’s']],
 ['calcium',['cal','calcium'],['calcium']],
 ['[x] <script>',['[x]','<script>'],['[x]','<script>']],
]){
 const ranges=context.matchRanges(text,words);
 assert.deepEqual(Array.from(ranges,([start,end])=>text.slice(start,end)),expected);checks++;
}
// Query splitting changes matching only: highlight slices retain the exact
// original accents, joiners, apostrophes, minus signs and UTF-16 positions.
for(const [text,query,expected] of [
 ['🧠 Café-like brain’s signals','Café-like',[ 'Café','like' ]],
 ['phase–plane and phase plane and phase‑plane','phase-plane',['phase','plane','phase','plane','phase','plane']],
 ['Hodgkin–Huxley model','Hodgkin Huxley',['Hodgkin','Huxley']],
 ['V−E is −70 mV; range 10–20','V−E −70 10-20',['V−E','−70','10–20']],
 ["Café-like brain’s signals","cafe-like brain's",['Café','like','brain’s']],
]){
 const words=context.parseSearchQuery(query).words;
 const ranges=context.matchRanges(text,words);
 assert.deepEqual(Array.from(ranges,([start,end])=>text.slice(start,end)),expected);checks++;
}
const compoundText='before '.repeat(80)+'🧠 Café-like phase–plane trace '+'after '.repeat(80);
const compoundExcerpt=context.searchExcerpt(compoundText,context.parseSearchQuery('cafe-like phase-plane').words,90);
assert(compoundExcerpt.includes('Café-like phase–plane'));checks++;
// Timestamp playback preserves the embedded video and uses whole-second offsets.
const playerURL=context.timestampPlayerURL('https://www.youtube-nocookie.com/embed/gdstD_Tdlak?cc_lang_pref=en',838.9);
const player=new URL(playerURL);
assert.equal(player.origin,'https://www.youtube-nocookie.com');assert.equal(player.pathname,'/embed/gdstD_Tdlak');assert.equal(player.searchParams.get('cc_lang_pref'),'en');assert.equal(player.searchParams.get('start'),'838');assert.equal(player.searchParams.get('autoplay'),'1');checks++;
assert.equal(new URL(context.timestampPlayerURL(playerURL,0)).searchParams.get('start'),'0');checks++;
assert.equal(new URL(context.timestampPlayerURL(playerURL,60)).searchParams.getAll('start').length,1);checks++;
for(const seconds of [-1,NaN,Infinity,'invalid']){assert.equal(context.timestampPlayerURL(playerURL,seconds),null);checks++;}
// Excerpts retain whole scientific/Unicode tokens around the first match.
assert.equal(context.searchExcerpt('one two three four five six',[],10),'one two three …');checks++;
assert.equal(context.searchExcerpt('zero one two calcium-activated five six seven eight nine ten',['calcium'],25),'… one two calcium-activated …');checks++;
assert.equal(context.searchExcerpt('supercalifragilisticexpialidocious',[],5),'supercalifragilisticexpialidocious');checks++;
assert.equal(context.searchExcerpt('🧠 neuron sodium-potassium café',[],10),'🧠 neuron …');checks++;
assert.equal(context.searchExcerpt('Ca²⁺ and brain’s calcium',['ca2+'],10),'Ca²⁺ and brain’s …');checks++;
assert.equal(context.searchExcerpt('',[],10),'');checks++;
for(const row of find('calcium')){
 const excerpt=context.searchExcerpt(row.text,['calcium']);
 if(context.matchRanges(row.text,['calcium']).length)assert(excerpt.toLowerCase().includes('calcium')); // Title-only matches need not occur in the passage.
 assert(!/[\uD800-\uDBFF]$/.test(excerpt));
}
checks++;
console.log(JSON.stringify({status:'passed',checks,all_25_lecture_ids_checked:true,canonical_passage_identities:998}));
