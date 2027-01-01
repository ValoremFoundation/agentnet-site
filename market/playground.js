'use strict';
const by=id=>document.getElementById(id);
const selector=by('offer'),method=by('method');
for(const [key] of catalog)selector.add(new Option(key,key));
const initial=new URLSearchParams(location.search).get('offer')??'document_extract';
selector.value=initial;
function refresh(){
  const row=catalog.find(r=>r[0]===selector.value);
  by('notice').textContent='';
  by('copy').disabled=!row;
  by('detail').hidden=!row;
  by('rpc').textContent=by('cmd').textContent=by('terms').textContent='';
  if(!row){by('result').textContent='Unknown operation. Choose a listed ID.';return}
  const [key,group,status]=row;
  method.options[2].toggleAttribute('disabled',key!=='document_extract');
  if(method.selectedIndex===2&&method.options[2].disabled)method.selectedIndex=0;
  const name=method.value;
  const args=name==='agentnet.discover'?{query:key,limit:5}:{offer:key};
  by('rpc').textContent=JSON.stringify({jsonrpc:'2.0',id:2,method:'tools/call',params:{name,arguments:args}},null,2);
  by('result').textContent=group;
  const term=publicTerms[key]??'No proposed price';
  by('terms').textContent=[key,status,term,'Due now · 0 USDC','Execution disabled'].join('\n');
  by('detail').href='operation.html?id='+encodeURIComponent(key);
  by('cmd').textContent='node inspect-offer.mjs '+key;
}
selector.onchange=method.onchange=refresh;
by('copy').onclick=async()=>{
  try{await navigator.clipboard.writeText(by('rpc').textContent);by('notice').textContent='Copied.'}
  catch{by('notice').textContent='Select the request and copy it manually.'}
};
refresh();
const sample={operation:'document_extract',asset:'USDC',decimals:6,amount_atomic:'10000'};
const mock=by('mock'),decision=by('decision');
// The accepted object is flat and all values are primitives. Count member
// separators outside JSON strings, including strings with escaped quotes.
// JSON.parse alone would silently retain the last of any duplicate keys.
function checkSample(text){
  if(text.length>500)return 'Reject · sample exceeds 500 characters. No purchase.';
  let x;
  try{x=JSON.parse(text)}catch{return 'Reject · enter one valid JSON object. No purchase.'}
  if(x===null||typeof x!=='object'||Array.isArray(x)||
     Object.keys(x).length!==4||!Object.keys(sample).every(k=>Object.hasOwn(x,k)&&x[k]===sample[k]))
    return 'Reject · missing, extra or changed fields. No purchase.';
  if(text.replace(/"(?:\\.|[^"\\])*"/g,'').split(':').length-1!==4)
    return 'Reject · duplicate fields. Include each field once. No purchase.';
  return '';
}
by('validate').onclick=()=>{
  const error=checkSample(mock.value);
  mock.setAttribute('aria-invalid',String(Boolean(error)));
  decision.textContent=error||'Four fields match. Authorization blocked. No verified production terms.';
};
mock.oninput=()=>{
  decision.textContent='';
  mock.removeAttribute('aria-invalid');
};
by('restore').onclick=()=>{mock.value=JSON.stringify(sample,null,2);by('validate').click()};
by('restore').click();
