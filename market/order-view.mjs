// Proposed UI view model. No network, signing, money movement or order storage.
// A verified backend adapter must produce this shape after independent review.
const labels={
  preview:'Review only',ineligible:'No charge',declined:'Authorization declined',
  pending:'Check settlement status',settled:'Waiting for extraction',
  interrupted:'Recover original delivery',delivered:'Result and receipt available',
  refund_pending:'Track existing refund',refunded:'Refund confirmed'
};
const key=/^[A-Za-z0-9_-]{1,96}$/;
function require(ok){if(!ok)throw new Error('Unverified order state. Recover status before continuing.')}
export function projectOrder(order,expected){
  require(order && expected && typeof order.id==='string' && key.test(order.id) && order.id===expected.id);
  require(typeof order.tenant==='string' && key.test(order.tenant) && order.tenant===expected.tenant);
  require(order.operation==='document_extract' && order.asset==='USDC' && order.decimals===6 && order.amount_atomic==='10000');
  const {state}=order;
  require(typeof state==='string' && Object.hasOwn(labels,state));
  const settled=['settled','interrupted','delivered','refund_pending','refunded'].includes(state);
  require(order.settled===settled && order.authorized===(settled || state==='pending'));
  require(order.refunded===(state==='refunded'));
  require(state==='delivered' ? typeof order.receipt_id==='string' && key.test(order.receipt_id) && order.result_available===true :
    order.receipt_id==null && order.result_available===false);
  return Object.freeze({id:order.id,label:labels[state],allow_payment:false,
    view_result:state==='delivered',check_status:['pending','settled','interrupted','refund_pending'].includes(state),
    receipt_id:state==='delivered'?order.receipt_id:null});
}
