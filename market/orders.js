'use strict';
const get=id=>document.getElementById(id);
const historyMap=new Map();
let active;
const flow={
  review:['Review the terms','In a real purchase, verify the price, network, asset, payee and expiration before signing.','Simulate approval','approve'],
  invalid:['Ineligible','Unsupported input. No authorization requested.'],
  decline:['Declined','No settlement. Review terms before a new attempt.'],
  unknown:['Status unknown','Never pay again while a previous authorization is unresolved. Recover the same order.','Look up existing status','settled'],
  settled:['Settlement simulated','This step represents one confirmed authorization. No real transfer occurred.','Simulate fulfillment','fulfill'],
  fail:['Delivery interrupted','Recover this result without a second authorization.','Retry delivery','delivered'],
  delivered:['Sample delivered','Review uncertain fields before importing into a ledger. Demo receipt available.'],
  refund:['Fulfillment failed','This scenario cannot deliver a useful result.','Request demo refund','pending'],
  pending:['Refund pending','Retrieve the original refund status.','Check refund','refunded'],
  refunded:['Refund simulated','No real funds were received or refunded.'],
  canceled:['Canceled','The draft closed before authorization.']
};
function render(){
  get('empty').hidden=historyMap.size>0;
  get('orders').replaceChildren();
  get('actions').replaceChildren();
  get('result').hidden=get('receipt').hidden=true;
  get('result').textContent='';
  for(const item of [...historyMap.values()].reverse()){
    const button=document.createElement('button');
    button.textContent=item.demo_id+' · '+flow[item.state][0];
    button.onclick=()=>{active=item;render()};
    get('orders').append(button);
  }
  if(!active){
    get('state').textContent='Ready to review';get('ref').textContent='No order selected';
    get('message').textContent='Only a demo. Never send funds here.';return;
  }
  const current=active,stage=current.state;
  const [title,note,label,next]=flow[stage];
  get('ref').textContent=current.demo_id+' · DEMO · 0 USDC';
  get('state').textContent=title;get('message').textContent=note;
  function action(text,target){
    const b=document.createElement('button');b.textContent=text;
    b.onclick=()=>{
      if(current!==active||stage!==current.state)return;
      const s=current.scenario;
      current.state=target==='approve'?(['unknown','decline'].includes(s)?s:'settled'):
        target==='fulfill'?(['fail','refund'].includes(s)?s:'delivered'):target;
      render();
    };
    get('actions').append(b);
  }
  if(next)action(label,next);
  if(stage==='review')action('Cancel','canceled');
  if(stage==='delivered'){
    get('result').hidden=get('receipt').hidden=false;
    get('result').textContent=JSON.stringify({reference:'INV-304',issuer:'Example Works',date:'2026-12-20',total:'245.00',currency:'USD',paid:false},null,2);
  }
}
get('receipt').onclick=()=>{
  if(active?.state!=='delivered')return;
  const {demo_id,created_at}=active;
  const data={demo_id,created_at,sample:true,operation:'document_extract',mode:'local_demo',asset:'USDC',decimals:6,amount_atomic:'0',paid:false,settled:false,payment_reference:null};
  const a=document.createElement('a');a.download=demo_id+'.json';a.href=URL.createObjectURL(new Blob([JSON.stringify(data)],{type:'application/json'}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1200);
};
get('start').onclick=()=>{
  const demo_id='DEMO-'+Array.from(crypto.getRandomValues(new Uint8Array(8)),x=>x.toString(16).padStart(2,'0')).join('');
  const scenario=get('scenario').value;
  active={demo_id,created_at:new Date().toISOString(),scenario,state:scenario==='invalid'?'invalid':'review'};
  historyMap.set(demo_id,active);render();get('state').scrollIntoView({block:'center'});
};
get('clear').onclick=()=>{historyMap.clear();active=null;render()};
window.addEventListener('pagehide',()=>get('clear').click());
