// Exercise the actual browser search helpers against the generated course index.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const root=path.resolve(__dirname,'..');
const source=fs.readFileSync(path.join(root,'theme/assets/course.js'),'utf8');
const helpers=source.slice(source.indexOf('// Pure search helpers:'),source.indexOf("const form=document.getElementById('site-search');"));
const context={};vm.createContext(context);vm.runInContext(helpers,context);
const index=JSON.parse(fs.readFileSync(path.join(root,'dist/search-index.json'),'utf8'));
const lectures=JSON.parse(fs.readFileSync(path.join(root,'content/lectures.json'),'utf8'));
const find=(q,unit='')=>context.findSearchResults(index,q,unit);
const routes=rows=>rows.map(row=>row.route).join('\n');
let checks=0;
for(const id of [...lectures.map(row=>row.id),'19C']){
 const expected=index.filter(row=>row.lecture_id===id);
 assert(expected.length>0,id);
 for(const query of ['lecture'+id,'Lecture '+id.toLowerCase()]){
  const found=find(query);assert.equal(routes(found),routes(expected),query);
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
assert(find('calcium','2').every(row=>row.unit===2));checks++;
assert.equal(index.filter(row=>row.kind==='transcript'&&row.lecture_id).length,998);checks++;
// Recovery must preserve the filter until the reader explicitly broadens it.
for(const [query,unit,offer] of [['lecture9','1',true],['lecture 9 calcium','1',true],['lecture9','2',false],['lecture9','',false],['lecture99','1',false],['no-such-course-topic-xyz','1',false]]){
 const guidance=context.emptySearchGuidance(index,query,unit);
 assert.equal(guidance.offerAllUnits,offer,query+' / '+unit);
 assert.equal(guidance.message,unit?'No results in Unit '+unit+'.':'0 results');checks++;
}
console.log(JSON.stringify({status:'passed',checks,all_25_lecture_ids_checked:true,canonical_passage_identities:998}));
