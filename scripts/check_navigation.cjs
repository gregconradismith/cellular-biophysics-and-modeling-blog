// Exercise the actual navigation handlers without browser or library dependencies.
// Native review still verifies that these CSS states match visible dropdowns.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const source=fs.readFileSync(path.join(__dirname,'../theme/assets/course.js'),'utf8');
const navigationSource=source.slice(0,source.indexOf('// Pure search helpers:'));
class Classes extends Set{
 add(...names){names.forEach(name=>super.add(name));}
 remove(...names){names.forEach(name=>this.delete(name));}
 contains(name){return this.has(name);}
 toggle(name){if(this.has(name)){this.delete(name);return false;}this.add(name);return true;}
}
class Element{
 constructor(){this.classList=new Classes();this.listeners={};this.attributes={};}
 addEventListener(name,listener){(this.listeners[name]??=[]).push(listener);}
 setAttribute(name,value){this.attributes[name]=value;}
 emit(name,values={}){const event={prevented:false,preventDefault(){this.prevented=true;},...values};for(const listener of this.listeners[name]||[])listener(event);return event;}
}
const navigation=new Element();
const button=new Element();
const names=['home','unit-1','unit-2','unit-3','resources'];
const parents=names.map(name=>{
 const item=new Element();item.hover=false;item.submenu={id:'submenu-'+name};item.link=new Element();item.link.parent=item;
 item.querySelector=selector=>selector===':scope > a'?item.link:selector===':scope > .sub-menu'?item.submenu:null;
 item.matches=selector=>selector===':hover'&&item.hover;
 item.contains=element=>element===item||element?.parent===item;
 item.link.closest=selector=>selector==='.menu-item-has-children'?item:null;
 return item;
});
button.closest=()=>null;
const document={documentElement:{classList:new Classes()},activeElement:button,getElementById:id=>id==='site-navigation'?navigation:null};
for(const item of parents)item.link.focus=()=>{document.activeElement=item.link;item.emit('focusin');};
button.focus=()=>{document.activeElement=button;};
navigation.querySelector=selector=>selector==='.menu-toggle'?button:null;
navigation.querySelectorAll=selector=>selector==='.menu-item-has-children'?parents:selector==='.focus,.touch-open'?parents.filter(item=>item.classList.contains('focus')||item.classList.contains('touch-open')):[];
const media={matches:false,listeners:[],addEventListener(name,listener){assert.equal(name,'change');this.listeners.push(listener);},set(matches){this.matches=matches;for(const listener of this.listeners)listener();}};
vm.runInNewContext(navigationSource,{document,matchMedia:query=>{assert.equal(query,'(max-width:800px)');return media;}});
let checks=0;
const expanded=item=>item.link.attributes['aria-expanded'];
function verify(condition,message){assert(condition,message);checks++;}
verify(button.attributes['aria-expanded']==='true','Desktop primary links are visible');
for(const item of parents){verify(item.link.attributes['aria-controls']===item.submenu.id,'Each parent controls its own stable submenu');verify(expanded(item)==='false','Desktop submenu starts closed');}
const [home,one,two,three]=parents;
one.hover=true;one.emit('mouseenter');verify(expanded(one)==='true','Desktop hover opens state');
one.hover=false;one.emit('mouseleave');verify(expanded(one)==='false','Desktop leave closes state');
one.link.focus();verify(expanded(one)==='true','Keyboard focus opens state');
one.emit('focusout',{relatedTarget:{parent:one}});verify(expanded(one)==='true','Focus within submenu stays open');
one.hover=false;one.emit('mouseleave');verify(expanded(one)==='true','Keyboard focus survives pointer exit');
one.emit('focusout',{relatedTarget:button});verify(expanded(one)==='false','Focus leaving parent closes state');
one.link.focus();const desktopEscape=navigation.emit('keydown',{key:'Escape'});verify(desktopEscape.prevented&&expanded(one)==='false'&&document.activeElement===one.link,'Desktop keyboard Escape closes explicit focus state');
// Escape does not falsify the state if the pointer still holds the CSS hover open.
one.hover=true;one.emit('mouseenter');navigation.emit('keydown',{key:'Escape'});verify(expanded(one)==='true','Existing desktop hover remains accurately announced after Escape');
media.set(true);verify(button.attributes['aria-expanded']==='false'&&parents.every(item=>expanded(item)==='false'),'Resize to collapsed mobile hides all submenus');
button.emit('click');verify(button.attributes['aria-expanded']==='true','Mobile primary toggle opens');
const firstTap=one.link.emit('click');verify(firstTap.prevented&&expanded(one)==='true','First mobile tap opens submenu without navigating');
verify(!one.link.emit('click').prevented,'Second mobile tap retains normal link navigation');
two.link.focus();verify(expanded(two)==='true'&&expanded(one)==='false','Mobile focus closes sibling state');
two.link.emit('click');three.link.emit('click');verify(expanded(three)==='true'&&expanded(two)==='false','Mobile touch closes sibling state');
button.emit('click');verify(button.attributes['aria-expanded']==='false'&&parents.every(item=>expanded(item)==='false'),'Collapsed mobile primary suppresses retained submenu states');
button.emit('click');verify(expanded(three)==='true','Reopened primary matches existing retained touch state');
const mobileEscape=navigation.emit('keydown',{key:'Escape'});verify(mobileEscape.prevented&&document.activeElement===button&&button.attributes['aria-expanded']==='false'&&parents.every(item=>expanded(item)==='false'),'Mobile Escape closes all states and focuses Menu');
media.set(false);verify(button.attributes['aria-expanded']==='true'&&expanded(one)==='true','Desktop resize restores real hover state');
one.hover=false;one.emit('mouseleave');verify(parents.every(item=>expanded(item)==='false'),'Desktop pointer exit leaves all submenus closed');
verify(!home.link.emit('click').prevented,'Desktop parent links retain normal navigation');
console.log(`Navigation state checks passed: ${checks}`);
