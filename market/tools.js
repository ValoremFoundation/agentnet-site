'use strict';
const get=id=>document.getElementById(id);
const keys=['tool-po','tool-equipment','tool-negotiation','tool-earnings','tool-processing'];
const buttons=[...get('menu').children];
const drafts=new Map();
let selected;
const values=()=>[...get('inputs').querySelectorAll('input')].map(x=>x.value);
function choose(i){
  selected=i;
  const [title,fields,examples,compute,target,label]=marketLogic.tools[i];
  get('name').textContent=title;
  get('inputs').replaceChildren();
  const current=drafts.get(i)||examples;
  fields.forEach((field,j)=>{
    const el=document.createElement('label'),input=document.createElement('input');
    input.maxLength=150;
    input.value=current[j];input.required=true;
    el.append(field,input);get('inputs').append(el);
  });
  get('next').href=target;get('next').textContent=label+' →';
  buttons.forEach((b,n)=>b.setAttribute('aria-pressed',String(n===i)));
  get('answer').textContent='';
  if(!drafts.has(i))get('calc').requestSubmit();
}
function fromHash(){
  const i=keys.indexOf(location.hash.slice(1));
  if(selected!==Math.max(i,0))choose(Math.max(i,0));
}
buttons.forEach((button,i)=>{
  button.onclick=()=>{
    if(location.hash!=='#'+keys[i])location.hash=keys[i];
    fromHash();
  };
});
get('calc').oninput=()=>{
  drafts.set(selected,values());
  get('answer').textContent='';
};
get('calc').onsubmit=e=>{
  e.preventDefault();
  try{get('answer').textContent=marketLogic.tools[selected][3](values())}
  catch(err){get('answer').textContent=err.message}
};
get('clear-tools').onclick=()=>{
  drafts.clear();
  choose(selected);
};
window.addEventListener('hashchange',fromHash);
fromHash();
window.addEventListener('pagehide',()=>{
  drafts.clear();
  get('inputs').replaceChildren();
  get('answer').textContent='';
  selected=undefined;
});
window.addEventListener('pageshow',fromHash);
