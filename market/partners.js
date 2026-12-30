'use strict';
const el=id=>document.getElementById(id);
const items=['I represent the business and can prove it.','I have the right to offer and share the result.','Service area and capacity were checked recently.','Pricing, exclusions and cancellation terms are clear.','The contact route and delivery process are approved.'];
function update(){
 const n=el('checks').querySelectorAll(':checked').length;
 el('progress').textContent=n+' / 5 · '+(n===5?'Ready for human review. No listing published.':'Self-check only. No listing published.');
}
for(const text of items){
 const label=document.createElement('label'),input=document.createElement('input');
 input.type='checkbox';input.style.width='auto';input.style.display='inline';input.onchange=update;
 label.append(input,' '+text);el('checks').append(label);
}
update();
el('earn').onsubmit=e=>{
 e.preventDefault();
 try{el('net').textContent=marketLogic.tools[3][3]([...new FormData(e.target).values()])}
 catch(ex){el('net').textContent=ex.message}
};
el('earn').oninput=()=>el('net').textContent='';
el('earn').requestSubmit();
let timer;
function reset(){clearTimeout(timer);el('policy').textContent=''}
el('mandate').oninput=reset;
el('revoke').onclick=()=>{reset();el('mandate').reset();el('policy').textContent='Discarded. No authority granted.'};
el('mandate').onsubmit=e=>{
 e.preventDefault();reset();
 const d=Object.fromEntries(new FormData(e.target)),end=new Date(d.expiry);
 if(!/^\d{1,7}(\.\d{1,2})?$/.test(d.limit)||Number(d.limit)<=0||!(end>new Date())){el('policy').textContent='Enter a positive ceiling and a future expiry.';return}
 function tick(){
   if(Date.now()>=end.getTime()){el('policy').textContent='Expired.';return}
   timer=setTimeout(tick,Math.min(60000,end.getTime()-Date.now()));
 }
 el('policy').textContent=[d.task,d.channel,'Maximum USD '+d.limit,'Ends '+end.toISOString(),'Draft only. No contact, acceptance or payment.'].join('\n');
 tick();
};
window.addEventListener('pagehide',()=>{el('revoke').click();el('earn').reset();el('net').textContent='';el('checks').querySelectorAll('input').forEach(x=>x.checked=false);update()});
