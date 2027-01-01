// Exercise the actual calculator controller without browser/network dependencies.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const marketLogic=require('./logic.js');
class Element {
  constructor(){this.children=[];this.attrs={};this.textContent='';}
  append(...items){this.children.push(...items);}
  replaceChildren(){this.children=[];}
  setAttribute(key,value){this.attrs[key]=value;}
  querySelectorAll(tag){
    assert.equal(tag,'input');
    return this.children.map(label=>label.children[1]);
  }
}
const ids=['menu','name','inputs','next','calc','answer','clear-tools'];
const elements=Object.fromEntries(ids.map(id=>[id,new Element()]));
const hashKeys=['tool-po','tool-equipment','tool-negotiation','tool-earnings','tool-processing'];
const html=fs.readFileSync(__dirname+'/tools.html','utf8');
for(const [i,key] of hashKeys.entries()){
  assert.ok(html.includes('id="'+key+'"'),key);
  elements.menu.append(new Element());
}
assert.ok(fs.readFileSync(__dirname+'/partners.html','utf8').includes('tools.html#tool-earnings'));
const events={};
let hash='#tool-earnings';
const location={
  get hash(){return hash;},
  set hash(value){hash=value.startsWith('#')?value:'#'+value;}
};
const window={addEventListener:(event,cb)=>{events[event]=cb;}};
const document={getElementById:id=>elements[id],createElement:()=>new Element()};
elements.calc.requestSubmit=()=>{
  if(inputs().every(x=>x.value))elements.calc.onsubmit({preventDefault(){}});
};
function inputs(){return elements.inputs.querySelectorAll('input');}
function active(index){
  assert.equal(elements.name.textContent,marketLogic.tools[index][0]);
  elements.menu.children.forEach((b,i)=>assert.equal(b.attrs['aria-pressed'],String(i===index)));
  assert.equal(elements.next.href,marketLogic.tools[index][4]);
}
vm.runInNewContext(fs.readFileSync(__dirname+'/tools.js','utf8'),
  {window,document,marketLogic,location});
active(3);
assert.match(elements.answer.textContent,/Contribution \$228\.00/);
assert.match(elements.next.textContent,/private listing draft/i);
inputs()[0].value='12';
elements.calc.oninput();
assert.equal(elements.answer.textContent,'');
elements.calc.requestSubmit();
assert.match(elements.answer.textContent,/Contribution \$274\.00/);
for(const index of [0,1,2,4]){
  elements.menu.children[index].onclick();
  events.hashchange();
  active(index);
  assert.equal(location.hash,'#'+hashKeys[index]);
  assert.ok(elements.answer.textContent);
}
location.hash='tool-earnings';
events.hashchange();
active(3);
assert.equal(inputs()[0].value,'12');
assert.equal(elements.answer.textContent,'');
elements.calc.requestSubmit();
assert.match(elements.answer.textContent,/Contribution \$274\.00/);
elements['clear-tools'].onclick();
assert.equal(inputs()[0].value,'10');
assert.match(elements.answer.textContent,/Contribution \$228\.00/);
inputs()[0].value='98765';
elements.calc.oninput();
events.pagehide();
assert.equal(elements.inputs.children.length,0);
assert.equal(elements.answer.textContent,'');
events.pageshow();
active(3);
assert.equal(inputs()[0].value,'10');
location.hash='unknown';
events.hashchange();
active(0);
assert.match(elements.answer.textContent,/Totals match/);
assert.equal(location.hash,'#unknown');
console.log('PASS five shareable tool links, local-only drafts, provider CTA, reset and history');
