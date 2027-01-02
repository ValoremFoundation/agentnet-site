'use strict';
const assert=require('node:assert/strict');
const data=require('./studio-data.js');
const studio=require('./studio.js');
const booking='https://example.org/book';
const a=studio(data,[booking]), b=studio(data,[booking]);
const needs=['search_by_location','search_by_capability','provider_profile_read','service_area_read','subsite_brand','subsite_contact_configure','subsite_service_add','subsite_service_area','subsite_quote_form','subsite_booking_link','subsite_preview','subsite_update','subsite_catalog','subsite_mcp_profile','subsite_schema_markup','subsite_sitemap','subsite_search_visibility','subsite_analytics'];
for(const op of needs) assert.throws(()=>a(op),/Create a local draft first/);
a('subsite_create','A');b('subsite_create','B');
a('subsite_service_add','Repair');
a('subsite_search_visibility',{index:0,visible:true});
a('subsite_service_area',['Test']);
a('subsite_booking_link',booking);
const before=a('subsite_preview');
for(const [op,arg] of [
 ['subsite_create',''],['subsite_brand',{logo:'a',color:123}],['subsite_contact_configure',['email','bad']],
 ['subsite_service_add','Repair'],['subsite_service_area',Array(101).fill('x')],['subsite_quote_form','not-list'],
 ['subsite_booking_link','https://example.org/book?x=1'],['subsite_booking_link',false],['subsite_update',''],
 ['subsite_search_visibility',{index:0,visible:'true'}],['discover',null],['offer_read','__proto__'],
 ['price_preview','__proto__'],['sample_preview',{}],['schema_read',[]],['pay',{}]
]) assert.throws(()=>a(op,arg));
assert.deepEqual(a('subsite_preview'),before);
const copy=a('subsite_preview');copy.services[0].name='injected';
assert.equal(a('subsite_preview').services[0].name,'Repair');
assert.equal(b('subsite_preview').name,'B');
assert.deepEqual(b('subsite_preview').services,[]);
assert.deepEqual(b('subsite_sitemap'),[]);
assert.equal(a('subsite_analytics'),null);
assert.equal(a('rights_summary').publication,false);
assert.equal(a('subsite_mcp_profile').checkout_enabled,false);
for(let i=1;i<100;i++)a('subsite_service_add','service '+i);
assert.throws(()=>a('subsite_service_add','overflow'),/limit/);
assert.equal(a('subsite_preview').services.length,1);
console.log('PASS draft isolation, rights, 16 invalid cases, 18 preconditions, limits and immutable results');
