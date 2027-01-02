'use strict';
function studio({ops,items,tools},approved=[],counts={}) {
 const clean=x=>{if(typeof x!=='string'||!x.trim()||x.length>200)throw Error('Enter 1–200 characters');return x.trim()};
 const url=x=>{const u=new URL(x);if(u.protocol!=='https:'||u.username||u.password||u.search||u.hash||!approved.includes(u.href))throw Error('URL requires approval');return u.href};
 let s;
 const view=()=>({...s,services:s.services.filter(a=>a.visible)});
 const offer=id=>{if(!Object.hasOwn(items,id)||items[id].checkout_available_here!==false)throw Error('Unavailable');return items[id]};
 const list=xs=>{if(!Array.isArray(xs)||xs.length>100)throw Error('Invalid list');return xs};
 const id=x=>{if(typeof x!=='string'||!x||x.length>200)throw Error('Invalid identifier');return x};
 const needsDraft=new Set(['search_by_location','search_by_capability','provider_profile_read','service_area_read','subsite_brand','subsite_contact_configure','subsite_service_add','subsite_service_area','subsite_quote_form','subsite_booking_link','subsite_preview','subsite_update','subsite_catalog','subsite_mcp_profile','subsite_schema_markup','subsite_sitemap','subsite_search_visibility','subsite_analytics']);
 const match=(a,b)=>a.toLowerCase().includes(clean(b).toLowerCase());
 const api={
 discover:q=>ops.filter(o=>match([o.id,o.family,o.example].join(' ').replaceAll('_',' '),q.replaceAll('_',' '))),
 catalog_read:()=>[...new Set(ops.map(o=>o.family))],
 offer_read:x=>offer(id(x)),
 search_by_location:q=>s.areas.some(x=>match(x,q))?view().services:[],
 search_by_capability:q=>view().services.filter(x=>match(x.name,q)),
 price_preview:x=>({planned:offer(id(x)).planned_price??null,proposed_cents:offer(id(x)).proposed_usd_cents??null,due_atomic:'0'}),
 sample_preview:x=>ops.find(o=>o.id===id(x))?.example??null,
 schema_read:x=>tools.find(t=>t.name===id(x))?.inputSchema??null,
 provider_profile_read:()=>({name:s.name,hours:s.hours,channels:s.channels}),
 service_area_read:()=>s.areas,
 rights_summary:()=>({scope:'Local draft only',publication:false,contact:false,external_processing:false}),
 tool_discover:()=>tools.map(t=>t.name),
 subsite_create:name=>s={name:clean(name),services:[],areas:[],channels:[],fields:[],hours:'',color:'#156252',logo:'',booking:null},
 subsite_brand:({logo,color})=>{if(typeof color!=='string'||!/^#[0-9a-f]{6}$/i.test(color))throw Error('Invalid color');return Object.assign(s,{logo:clean(logo).slice(0,3),color})},
 subsite_contact_configure:xs=>s.channels=list(xs).map(x=>{if(!['email','phone','form'].includes(x))throw Error('Invalid channel');return x}),
 subsite_service_add:x=>{const name=clean(x);if(s.services.length>=100)throw Error('Draft service limit');if(s.services.some(t=>t.name===name))throw Error('Duplicate service');s.services.push({name,visible:false});return s.services.length-1},
 subsite_service_area:xs=>s.areas=list(xs).map(clean),
 subsite_quote_form:xs=>s.fields=list(xs).map(clean),
 subsite_booking_link:x=>{if(x!==null&&typeof x!=='string')throw Error('Invalid URL');return s.booking=x?url(x):null},
 subsite_preview:view,
 subsite_update:x=>s.hours=clean(x),
 subsite_catalog:()=>view().services,
 subsite_mcp_profile:()=>({provider:s.name,areas:s.areas,services:view().services,checkout_enabled:false}),
 subsite_schema_markup:()=>({'@context':'https://schema.org','@type':'LocalBusiness',name:s.name,areaServed:s.areas,makesOffer:view().services.map(x=>({'@type':'Offer',itemOffered:{'@type':'Service',name:x.name}}))}),
 subsite_sitemap:()=>s.booking&&view().services.length?[s.booking]:[],
 subsite_search_visibility:({index,visible})=>{if(!Number.isInteger(index)||!s.services[index]||typeof visible!=='boolean')throw Error('Invalid visibility');return s.services[index].visible=visible},
 subsite_analytics:()=>Object.hasOwn(counts,s.name)&&Number.isSafeInteger(counts[s.name])&&counts[s.name]>=0?counts[s.name]:null
 };
 return (op,arg)=>{if(!Object.hasOwn(api,op))throw Error('Unknown operation');if(needsDraft.has(op)&&!s)throw Error('Create a local draft first');return structuredClone(api[op](arg))};
}
if(typeof module!=='undefined')module.exports=studio;
