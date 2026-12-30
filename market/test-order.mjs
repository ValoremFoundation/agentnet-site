import assert from 'node:assert/strict';
import {projectOrder} from './order-view.mjs';
const expected={id:'demo1',tenant:'sample'};
const base={...expected,operation:'document_extract',asset:'USDC',decimals:6,amount_atomic:'10000',settled:false,authorized:false,refunded:false,result_available:false};
for(const state of ['preview','declined','ineligible','pending','settled','interrupted','delivered','refund_pending','refunded']){
 const settled=!['preview','declined','ineligible','pending'].includes(state);
 const input={...base,state,authorized:settled||state==='pending',settled,refunded:state==='refunded',result_available:state==='delivered',receipt_id:state==='delivered'?'receipt1':null};
 const view=projectOrder(input,expected);
 assert.equal(view.allow_payment,false);
 assert.equal(view.view_result,state==='delivered');
 for(const mutation of [{tenant:'bad'},{id:'other'},{asset:'STRK'},{settled:!settled},{amount_atomic:10000},{state:'constructor'},{result_available:!input.result_available}]){
   assert.throws(()=>projectOrder({...input,...mutation},expected));
 }
}
console.log('PASS 9 read-only display states and 63 rejected variants');
