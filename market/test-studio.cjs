const assert=require('node:assert/strict'), data=require('./studio-data.js'), seen=new Set();
const booking='https://example.org/book', run=require('./studio.js')(data,[booking],{Sample:12});
function call(k,x){const y=run(k,x);seen.add(k);return y}
assert.equal(data.ops.length,298);
assert.equal(Object.keys(data.items).length,23);
assert(call('discover','document_extract').some(x=>x.id==='document_extract'));
assert(call('catalog_read').includes('Information'));
for(const id of Object.keys(data.items)){
 assert.equal(call('offer_read',id).checkout_available_here,false);
 assert.equal(call('price_preview',id).due_atomic,'0');
}
assert.equal(call('price_preview','document_extract').planned.amount_atomic,'10000');
assert(call('sample_preview','document_extract'));
assert.equal(call('tool_discover').length,8);
for(const name of call('tool_discover'))assert(call('schema_read',name).properties);
assert.equal(call('rights_summary').publication,false);
assert.equal(call('subsite_create','Sample').name,'Sample');
assert.equal(call('subsite_brand',{logo:'AN',color:'#abcdef'}).logo,'AN');
assert.deepEqual(call('subsite_contact_configure',['form']),['form']);
assert.equal(call('subsite_service_add','Repair'),0);
call('subsite_service_add','Hidden');
call('subsite_service_area',['Freehold']);
assert.deepEqual(call('service_area_read'),['Freehold']);
assert.equal(call('subsite_quote_form',['Quantity'])[0],'Quantity');
assert.equal(call('subsite_booking_link',booking),booking);
assert.deepEqual(call('subsite_sitemap'),[]);
call('subsite_update','Weekdays');
assert.equal(call('provider_profile_read').hours,'Weekdays');
assert.deepEqual(call('subsite_catalog'),[]);
assert(call('subsite_search_visibility',{index:0,visible:true}));
assert.deepEqual(call('subsite_sitemap'),[booking]);
for(const k of ['subsite_preview','subsite_mcp_profile','subsite_schema_markup']){
 const x=JSON.stringify(call(k));assert(x.includes('Repair')&&!x.includes('Hidden'));
}
assert.equal(call('search_by_location','FREEHOLD').length,1);
assert.equal(call('search_by_capability','repair').length,1);
assert.equal(call('subsite_analytics'),12);
for(const [k,x] of [['offer_read','__proto__'],['subsite_booking_link','javascript:void(0)'],['subsite_booking_link','https://other.example'],['pay'],['subsite_contact_configure',['other']]])assert.throws(()=>call(k,x));
assert.deepEqual(data.ops,require('../docs/operations.json').operations);
assert.equal(seen.size,27);
console.log('27 local operations, 298 directory entries, 23 product reviews');
