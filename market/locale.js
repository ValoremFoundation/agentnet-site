'use strict';
const ui=id=>document.getElementById(id);
const inputs=Array.from(document.querySelectorAll('input'));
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
