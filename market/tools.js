'use strict';
const get=id=>document.getElementById(id);
let selected;
function choose(i){
  selected=i;
  const [title,fields,examples,compute,target,label]=marketLogic.tools[i];
  get('name').textContent=title;
  get('inputs').replaceChildren();
  fields.forEach((field,j)=>{
    const el=document.createElement('label'),input=document.createElement('input');
    input.maxLength=150;
    input.value=examples[j];input.required=true;
    el.append(field,input);get('inputs').append(el);
  });
  get('next').href=target;get('next').textContent=label+' →';
  [...get('menu').children].forEach((b,n)=>b.setAttribute('aria-pressed',String(n===i)));
  get('calc').requestSubmit();
}
marketLogic.tools.forEach(([title],i)=>{
  const button=document.createElement('button');
  button.textContent=title;button.onclick=()=>choose(i);get('menu').append(button);
});
get('calc').oninput=()=>get('answer').textContent='';
get('calc').onsubmit=e=>{
  e.preventDefault();
  try{get('answer').textContent=marketLogic.tools[selected][3]([...get('inputs').querySelectorAll('input')].map(x=>x.value))}
  catch(err){get('answer').textContent=err.message}
};
choose(0);
window.addEventListener('pagehide',()=>choose(0));
