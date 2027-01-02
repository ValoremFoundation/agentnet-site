const assert=require('node:assert/strict');
const {tools,receipt,compare}=require('./logic.js');
for(const [i,match] of [/Totals match/,/2 × Forklift/,/Reduce by at least \$75.00/,/Contribution \$228.00/,/proposed \$13.00/i].entries()){
  const t=tools[i];assert.match(t[3](t[2]),match);
  assert.throws(()=>t[3](t[2].map(()=>" ")));
}
for(const v of ['','1e8','0.001','-1','Infinity','0'])assert.throws(()=>compare(v,'1','0'));
assert.match(compare('0.30','0.10','0.20'),/Within budget by \$0.00/);
// Provider contribution and break-even are exact cents, including uneven fees.
const earnings=tools[3][3];
assert.match(earnings(['10','29','6','2']),/Break-even price per completed job \$6\.20/);
assert.match(earnings(['3','1.33','1','1']),/Below modeled break-even/);
assert.match(earnings(['3','1.33','1','1']),/Break-even price per completed job \$1\.34/);
assert.match(earnings(['3','1.34','1','1']),/Contribution \$0\.02/);
assert.match(earnings(['2','1.50','1','1']),/No modeled contribution remains/);
assert.match(earnings(['1','0','0','0']),/Break-even price per completed job \$0\.00/);
assert.throws(()=>earnings(['0','29','6','2']),/positive whole quantity/);
assert.match(earnings(['999999','9999999.99','9999999.99','0.01']),/Break-even price per completed job \$10,000,000\.00/);
assert.match(earnings(['10','29','6','2']),/not a payout or profit estimate/);
const demo={mode:'local_demo',demo_id:'DEMO-0123456789abcdef',operation:'document_extract',asset:'USDC',decimals:6,amount_atomic:'0',paid:false,settled:false,payment_reference:null,created_at:'2026-12-30T00:00:00Z'};
assert.equal(receipt(demo).id,demo.demo_id);
for(const [field,v] of Object.entries({paid:true,settled:true,amount_atomic:'10000',payment_reference:'x',mode:'live',created_at:'?',demo_id:[demo.demo_id],operation:'other',asset:'USD',decimals:2}))assert.throws(()=>receipt({...demo,[field]:v}));
console.log('PASS five tools, invalid inputs, cents and demo receipts');

require('./test-tool-navigation.cjs');
