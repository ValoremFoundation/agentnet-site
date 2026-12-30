'use strict';
const el=id=>document.getElementById(id);
const day=new Date();
day.setMinutes(day.getMinutes()-day.getTimezoneOffset());
const today=day.toISOString().slice(0,10);
el('request').elements.deadline.min=today;
el('listing').elements.checked.max=today;
const historyRows=new Map();
let generation=0;
function log(id,label){
  if(historyRows.has(id))return;
  const row=document.createElement('li');row.textContent=label;
  historyRows.set(id,row);el('list').prepend(row);
}
function clear(){
  generation++;historyRows.clear();el('list').replaceChildren();el('verdict').textContent='';el('file').value='';
}
el('reset').onclick=clear;
el('file').onchange=async e=>{
  const version=++generation;
  const file=e.target.files[0];e.target.value='';
  if(!file)return;
  try{
    if(file.size>8192)throw Error();
    const r=marketLogic.receipt(JSON.parse(await file.text()));
    if(version!==generation)return;
    log(r.id,r.time+' · '+r.id+' · document_extract · 0 USDC · unpaid demo');
    el('verdict').textContent='Demo format recognized. No payment verified.';
  }catch{
    if(version===generation)el('verdict').textContent='Choose a valid zero-value demo receipt of 8 KiB or less.';
  }
};
function save(name,data){
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([data],{type:'text/plain;charset=utf-8'}));
  a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
}
function form(id,reset,render){
  const target=el(id);
  target.oninput=reset;
  target.onsubmit=e=>{
    e.preventDefault();reset();
    const data=Object.fromEntries(new FormData(target));
    for(const input of target.elements){
      if(input.name && !input.value.trim()){input.focus();return}
    }
    render(data);
  };
  window.addEventListener('pagehide',()=>{target.reset();reset()});
}
form('request',()=>{
  el('assessment').textContent=el('message').textContent='';
  el('export').hidden=true;el('export').onclick=null;
},data=>{
  try{el('assessment').textContent=marketLogic.compare(data.budget,data.price,data.fees)}
  catch(err){el('assessment').textContent=err.message;return}
  const msg='Draft · '+data.channel+'\nPlease quote '+data.need+' in '+data.area+'. Please confirm your best all-in price, scope, exclusions and availability by '+data.deadline+'. This is an inquiry only.';
  el('message').textContent=msg;
  el('export').hidden=false;
  el('export').onclick=()=>save('inquiry.txt',msg);
  log(Symbol(),'Mission drafted · '+data.channel+' · no contact or order');
  el('assessment').scrollIntoView({block:'nearest'});
});
form('listing',()=>{
  el('name').textContent='Your service';el('profile').textContent='';el('save').hidden=true;el('save').onclick=null;
},data=>{
  el('name').textContent=data.business;
  el('profile').textContent=[data.service,data.area,data.terms,'Reported check: '+data.checked,'Rights: '+data.rights].join('\n');
  el('save').hidden=false;
  el('save').onclick=()=>save('listing.json',JSON.stringify({mode:'draft',published:false,verified:false,...data},null,2));
  log(Symbol(),'Storefront preview · unpublished');
  el('profile').scrollIntoView({block:'nearest'});
});
window.addEventListener('pagehide',clear);
const templates=[
 ['Confirm one SKU at one depot. Report quantity and check time. No stock held.','List the depot and the time at which a new count is required.'],
 ['Quote one equipment class for a defined shift. Confirm capacity, operator and transport separately.','State the service radius, minimum hire, exclusions and cancellation window.'],
 ['Review one authorized plain-text invoice. Return structured fields and exceptions.','Describe accepted formats, retention and how ambiguous fields are flagged.'],
 ['Quote one pickup and one drop-off. Confirm timing, weight limit and proof of delivery.','State loading, waiting and redelivery charges.'],
 ['Provide one dated answer from licensed data with provenance and permitted uses.','Specify refresh frequency, redistribution limits and failure terms.']
];
el('apply-template').onclick=()=>{
 const choice=templates[el('template').selectedIndex-1];
 if(!choice){el('template-note').textContent='Select a template first.';return}
 const field=el('listing').elements.service;
 const prior=field.value.trim();
 if(!prior){
   field.value=choice[0];field.dispatchEvent(new Event('input',{bubbles:true}));
 }
 el('template-note').textContent=(prior?'Existing service preserved. ':'Draft added. ')+choice[1];
 field.focus();
};
