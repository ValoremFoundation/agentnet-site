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

// Negative controls from the pinned V12.0 sanitized draft, not production responses.
// Fixtures must never be interpreted as normalized buyer-facing order records.
const operatorOffer={"operation":"document_extract","source":"product_catalog","priceAtomic":"10000","currency":"USDC","decimals":6,"network":"eip155:8453","description":"Structured extraction from customer-authorized documents."};
const operatorReceipt={"receiptId":"rcpt_000000000000000000000000","tenant":"tenant_synthetic","operation":"document_extract","provider":"document_extract_local_v104","method":"local_deterministic","retailPriceMicros":10000,"estimatedCostMicros":0,"actualCostMicros":0,"contributionMicros":10000,"marginViolation":false,"refundEligible":false,"idempotencyKey":"<order key sha256>","settlementId":"settle-fx-1","createdAt":1893456000000};
for (const raw of [operatorOffer, operatorReceipt]) {
 assert.throws(()=>projectOrder(raw,expected));
}
// A raw runtime lifecycle or recovery action cannot be silently projected.
for (const state of ['created','authorized','execution_provider_failed','execution_quality_failed','execution_blocked','completed','delivery_replayed','ready_to_reexecute','NO_DELIVERY_TO_RECOVER','EXECUTION_IN_FLIGHT_AMBIGUOUS']) {
 assert.throws(()=>projectOrder({...base,state},expected));
}
const delivered={...base,state:'delivered',authorized:true,settled:true,result_available:true,receipt_id:'receipt1'};
for(const mutation of [{receipt_id:null},{receipt_id:123},{receipt_id:'wrong/path'},{authorized:false},{refunded:true}]) {
 assert.throws(()=>projectOrder({...delivered,...mutation},expected));
}
console.log('PASS 17 additional offline V12 boundary rejection cases; no live contract or payment evidence');
