'use strict';
const ui=id=>document.getElementById(id);
const inputs=Array.from(document.querySelectorAll('main > .grid input'));
const invalidate=()=>{ui('output').textContent='';ui('review').disabled=true};
function check(){
 const [reference,date,issuer,total,currency]=inputs.map(e=>e.value.trim());
 const valid=[/^[\p{L}\d][\p{L}\p{M}\d./_-]{0,79}$/u.test(reference),!!date&&inputs[1].validity.valid,/\p{L}/u.test(issuer)&&!/[<>]/.test(issuer),/^\d{1,12}([.,]\d{1,2})?$/.test(total),/^(USD|EUR|GBP|CAD|AUD|BRL|CNY|JPY|MXN|INR|CHF)$/.test(currency)];
 ui('output').textContent=inputs.map((el,i)=>el.labels[0].firstChild.textContent+' · '+(valid[i]?'✓':ui('output').dataset.error)).join('\n');
 ui('review').disabled=!valid.every(Boolean);
 return valid.every(Boolean);
}
ui('check').onclick=check;
inputs.forEach(el=>el.oninput=invalidate);
ui('sample').onclick=()=>{inputs.forEach((el,i)=>el.value=['INV-304','2026-12-20','Example Works','245.00','USD'][i]);check()};
ui('review').onclick=()=>{
 if(!check())return;
 const [reference,date,issuer,total,currency]=inputs.map(el=>el.value.trim());
 ui('output').textContent=new Intl.NumberFormat(document.documentElement.lang,{style:'currency',currency,minimumFractionDigits:2,maximumFractionDigits:2}).format(Number(total.replace(',','.')))+'\n'+JSON.stringify({reference,date,issuer,total,currency,mode:'local_demo',paid:false,amount_atomic:'0'},null,2);
};
ui('clear').onclick=()=>{inputs.forEach(el=>el.value='');invalidate()};
window.addEventListener('pagehide',()=>ui('clear').click());
const locale=document.documentElement.lang;
const matches=ui('matches');
let limit=12;
function query(){
 const q=ui('query').value.trim().toLowerCase().replaceAll(' ','_');
 matches.replaceChildren();
 const hits=catalog.filter(([id])=>id.includes(q));
 if(!hits.length)matches.textContent=matches.dataset.empty;
 for(const [key] of hits.slice(0,limit)){
  const link=document.createElement('a');
  link.href='operation.html?id='+encodeURIComponent(key);
  link.lang='en';link.dir='ltr';link.textContent=key+' ↗ EN';matches.append(link);
 }
 ui('expand').hidden=limit>=hits.length;
 ui('found').textContent=hits.length?Math.min(hits.length,limit)+' / '+hits.length:'';
 ui('example').textContent=hits.length?JSON.stringify({jsonrpc:'2.0',id:1,method:'tools/call',params:{name:'agentnet.describe',arguments:{offer:hits[0][0]}}},null,2):matches.dataset.empty;
}
ui('query').value='document_extract';ui('query').oninput=()=>{limit=12;query()};
ui('expand').onclick=()=>{const i=limit;limit+=12;query();matches.children[i]?.focus()};query();
const amounts=[...document.querySelectorAll('#quotes input')];
const comparison=ui('comparison');
function cents(v){
 const [a,b='']=v.split(/[.,]/);
 return Number(a)*100+Number(b.padEnd(2,'0'));
}
ui('calculate').onclick=()=>{
 const vals=amounts.map(x=>x.value.trim());
 if(!vals.every(v=>/^\d{1,7}([.,]\d{1,2})?$/.test(v))){comparison.textContent=comparison.dataset.error;return}
 const [a,b,c,d]=vals.map(cents);
 const fmt=n=>new Intl.NumberFormat(locale,{style:'currency',currency:'USD',currencyDisplay:'code'}).format(n/100);
 comparison.textContent=[comparison.dataset.total,'A · '+fmt(a+b),'B · '+fmt(c+d),'Δ · '+fmt(Math.abs(a+b-c-d))].join('\n');
};
amounts.forEach(i=>i.oninput=()=>comparison.textContent='');
const fields=[...document.querySelectorAll('#provider input')];
function hide(){ui('listing').textContent='';ui('download').hidden=true}
fields.forEach(i=>i.oninput=hide);
ui('preview').onclick=()=>{
 hide();
 if(fields.some(i=>!i.value.trim())){ui('listing').textContent=comparison.dataset.error;return}
 ui('listing').textContent=fields.map(i=>i.labels[0].firstChild.textContent+' · '+i.value.trim()).join('\n');
 ui('download').hidden=false;
};
ui('download').onclick=()=>{
 if(ui('download').hidden)return;
 const [business,service,area,terms]=fields.map(i=>i.value.trim());
 const a=document.createElement('a');
 a.href=URL.createObjectURL(new Blob([JSON.stringify({mode:'draft',published:false,verified:false,business,service,area,terms})],{type:'application/json'}));
 a.download='listing-draft.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
ui('discard').onclick=()=>{fields.forEach(i=>i.value='');hide()};
function resetSession(){
 ui('clear').click();ui('discard').click();
 ui('query').value='document_extract';limit=12;query();
 amounts.forEach(i=>i.value=i.defaultValue);comparison.textContent='';
}
ui('restart').onclick=()=>{resetSession();ui('sample').focus()};
window.addEventListener('pagehide',resetSession);
