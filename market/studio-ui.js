'use strict';

const link='https://example.org/book', call=studio(data,[link]);
const el=id=>document.getElementById(id), val=id=>el(id).value, show=(id,x)=>el(id).textContent=typeof x==='string'?x:JSON.stringify(x,null,2);
function search(){
 const rows=val('q').trim()?call('discover',val('q')):data.ops;
 show('count',rows.length+' MATCHES · '+call('catalog_read').length+' FAMILIES');
 el('results').replaceChildren();show('detail','');
 for(const row of rows){
 const b=document.createElement('button');b.textContent=row.id;b.onclick=()=>show('detail',{id:row.id,status:row.status,example:call('sample_preview',row.id),...(Object.hasOwn(data.items,row.id)?{terms:call('offer_read',row.id).request_terms,price:call('price_preview',row.id)}:{}),checkout_enabled:false});
 el('results').append(b)}
 el('results').firstChild?.click()
}
el('q').oninput=search;search();
for(const name of call('tool_discover'))el('tool').add(new Option(name,name));
el('tool').value="agentnet.checkout";el('tool').onchange=()=>show('schema',call('schema_read',val('tool')));el('tool').onchange();
function render(){
 el('card').hidden=true;show('exported','');
 try{
 const list=id=>val(id).split(',').map(x=>x.trim()).filter(Boolean);
 call('subsite_create',val('biz'));call('subsite_brand',{logo:val('logo'),color:val('color')});
 call('subsite_update',val('hours'));call('subsite_service_area',list('areas'));call('subsite_quote_form',list('fields'));call('subsite_contact_configure',[val('channel')]);
 list('services').forEach(name=>call('subsite_service_add',name));
 if(el('visible').checked)call('subsite_search_visibility',{index:0,visible:true});
 if(el('booking').checked)call('subsite_booking_link',link);
 const s=call('subsite_preview');el('card').style.borderTopColor=s.color;
 show('mark',s.logo+'  /  PREVIEW');show('nameplate',s.name);
 show('summary',[s.hours,s.areas.join(', '),s.channels[0],s.services.map(x=>x.name).join(', ')||'All services hidden'].join(' · '));
 el('quote').replaceChildren();if(s.services.length)for(const f of s.fields){const l=document.createElement('label');l.textContent=f;const i=document.createElement('input');i.disabled=true;l.append(i);el('quote').append(l)}
 show('exported',{profile:call('subsite_mcp_profile'),schema:call('subsite_schema_markup'),urls:call('subsite_sitemap'),views:call('subsite_analytics'),rights:call('rights_summary')});
 el('card').hidden=false;show('message','Local draft refreshed.')
 }catch(e){show('message',e.message)}
}
el('preview').onclick=render;render();
