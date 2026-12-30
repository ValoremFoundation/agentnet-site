'use strict';
const $ = selector => document.querySelector(selector);
$('select').onchange = e => location.assign('../'+e.target.value+'/'+location.hash);
const sections = ['check','rfq','suppliers','buyer','provider','agent'];
function navigate(){
  const active = sections.includes(location.hash.slice(1)) ? location.hash.slice(1) : 'check';
  for(const id of sections){
    $('#'+id).hidden = id !== active;
    $('nav a[href="#'+id+'"]').setAttribute('aria-current',String(id===active));
  }
  if(location.hash==='#checkout'){
    $('#terms').hidden=false;
    $('#review').setAttribute('aria-expanded','true');
    $('#terms').scrollIntoView({block:'center'});
  }
}
navigate();
window.addEventListener('hashchange',navigate);
for(const a of document.querySelectorAll('nav a, #quick, #rfq a, #suppliers a')) a.onclick=e=>{
  e.preventDefault();
  history.pushState(null,'',a.hash);
  navigate();
};
window.addEventListener('popstate',navigate);
const modal=$('dialog'), form=$('dialog form'), feedback=$('dialog output');
let offer;
for(const button of document.querySelectorAll('[data-id]')){
  button.onclick=()=>{
    offer=button.dataset.id;
    $('dialog h2').textContent=button.closest('article').querySelector('h2').textContent;
    feedback.textContent='';
    form.reset();
    modal.showModal();
  };
}
$('#close').onclick=()=>modal.close();
form.onsubmit=async event=>{
  event.preventDefault();
  const values=Array.from(form.querySelectorAll('textarea,input'),el=>el.value.trim());
  if(values.some(v=>!v)) return;
  const draft=['AgentNet / '+offer,...values.map((v,i)=>['Need','Location','Deadline'][i]+' — '+v)].join('\n');
  feedback.textContent=draft;
  try{
    await navigator.clipboard.writeText(draft);
    feedback.textContent=feedback.dataset.copied+' ✓\n'+draft;
  }catch{ /* Select the visible draft manually when clipboard access is unavailable. */ }
};
const results=$('#results'), names=results.dataset.status.split('|');
let start=0;
const aliases=JSON.parse($('#check').dataset.aliases);
function searchTerms(id,family){
  const terms=[id,family];
  if(id==='document_extract') terms.push(...aliases);
  const pilot=document.querySelector('[data-id="'+id+'"]');
  if(pilot) terms.push(pilot.closest('article').querySelector('h2').textContent);
  return terms.join(' ').toLowerCase().replace(/[-_]/g,' ');
}
$('#family').onchange=()=>{start=0;render()};
function render(){
  const query=$('#search').value.trim().toLowerCase().replace(/[-_]/g,' ');
  const hits=catalog.filter(([id,family])=>(!$('#family').value || family===$('#family').value) && searchTerms(id,family).includes(query));
  results.replaceChildren();
  for(const [id,family,status] of hits.slice(start,start+8)){
    const row=document.createElement('div');
    row.className='row';
    const title=document.createElement('div'), state=document.createElement('span');
    title.textContent=id+' · '+family;
    state.textContent=names[['Planned','Local tests','Request only'].indexOf(status)] || status;
    row.append(title,state);
    if(id==='document_extract'){
      const link=document.createElement('a');
      link.href='#checkout';
      link.textContent=$('#quick').textContent;
      link.onclick=()=>setTimeout(navigate,0);
      row.append(link);
    }
    const pilot=document.querySelector('[data-id="'+id+'"]');
    if(pilot){
      const button=document.createElement('button');
      button.textContent=pilot.textContent;
      button.onclick=()=>pilot.click();
      row.append(button);
    }
    results.append(row);
  }
  $('#catalog output').textContent=hits.length ? (start+1)+'–'+Math.min(start+8,hits.length)+' / '+hits.length : results.dataset.empty;
  $('#prev').disabled=start===0;
  $('#next').disabled=start+8>=hits.length;
}
$('#search').oninput=()=>{start=0;render()};
$('#prev').onclick=()=>{start-=8;render()};
$('#next').onclick=()=>{start+=8;render()};
render();
