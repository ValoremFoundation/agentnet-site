'use strict';
const get=id=>document.getElementById(id);
const payload=get('payload'),verdict=get('verdict'),snapshot=get('snapshot');
const sample=payload.defaultValue,expected=JSON.parse(sample);
const exactKeys=(obj,ref)=>obj!==null && typeof obj==='object' && !Array.isArray(obj) &&
 Object.keys(obj).length===Object.keys(ref).length && Object.keys(ref).every(k=>Object.hasOwn(obj,k));

// After syntax validation, count object members outside quoted strings.
// JSON.parse keeps only the last value of a repeated key, even an escaped one.
const memberCount=text=>text.replace(/"(?:\\.|[^"\\])*"/g,'').split(':').length-1;
function requestError(text){
  let call;
  try{call=JSON.parse(text)}catch{return 'Enter one JSON object. Check the quotes, commas and braces.'}
  if(!exactKeys(call,expected) || call.jsonrpc!==expected.jsonrpc ||
     call.id!==expected.id || call.method!==expected.method)
    return 'Use the sample envelope with jsonrpc "2.0", numeric id 2, method "tools/call" and params only.';
  if(!exactKeys(call.params,expected.params) || call.params.name!==expected.params.name)
    return 'In params, use the name "agentnet.checkout" and an arguments object only.';
  const args=call.params.arguments;
  if(!exactKeys(args,expected.params.arguments))
    return 'Include only offer in arguments. Leave out documents, credentials and payment details.';
  if(args.offer!==expected.params.arguments.offer)
    return 'Set offer to "document_extract" for this review.';
  // The complete shape now matches, so extra members can only be duplicates.
  if(memberCount(text)!==memberCount(sample))
    return 'Remove duplicate keys. Include each field just once.';
  return '';
}
get('inspect').onclick=()=>{
  const error=requestError(payload.value);
  snapshot.hidden=Boolean(error);
  payload.setAttribute('aria-invalid',String(Boolean(error)));
  verdict.textContent=error||'Matches this example. The recorded response is visible.';
};
payload.oninput=()=>{
  snapshot.hidden=true;
  verdict.textContent='';
  payload.removeAttribute('aria-invalid');
};
get('inspect').click();
get('reset').onclick=()=>{payload.value=sample;get('inspect').click()};
const normalize=value=>value.normalize('NFKD').replace(/\p{M}/gu,'').toLowerCase().replace(/(\d),(\d)/g,'$1.$2').trim();
const terms=get('filter');
const groups=[...document.querySelectorAll('#translations section, #answers section')];
const menu=[...get('languages').querySelectorAll('a')];
let locale='en';
function filter(){
  const words=normalize(terms.value).split(/\s+/).filter(Boolean);
  let total=0,english=0;
  for(const group of groups){
    const lang=group.lang||'en';
    let count=0;
    for(const item of group.querySelectorAll('details')){
      const text=normalize([item.querySelector('summary'),item.querySelector('p')].map(n=>n.textContent).join(' '));
      item.hidden=words.length?!words.every(word=>text.includes(word)):lang!==locale;
      if(!item.hidden)count++;
    }
    group.hidden=!count;
    if(lang==='en')english+=count;
    total+=count;
  }
  for(const a of menu){
    if(!words.length&&a.lang===locale)a.setAttribute('aria-current','true');
    else a.removeAttribute('aria-current');
  }
  get('guide-en').hidden=english===0;
  get('answers').hidden=english===0;
  get('translations').hidden=total===english;
  get('matches').textContent=!total?'No matches. Try a shorter term or choose a language.':
    words.length?total+(total===1?' match':' matches')+' across six languages':'';
}
terms.oninput=filter;
function showLanguage(lang){
  locale=lang;
  terms.value='';
  filter();
}
for(const a of menu)a.onclick=()=>showLanguage(a.lang);
function reveal(){
  const item=get(location.hash.slice(1));
  if(item && item.matches('#answers details, #translations details')){
    showLanguage(item.closest('section').lang||'en');
    item.open=true;
    item.scrollIntoView();
    return;
  }
  const a=menu.find(link=>link.hash===location.hash);
  if(a){
    showLanguage(a.lang);
    item.scrollIntoView({block:'nearest'});
  }
}
filter();
window.addEventListener('hashchange',reveal);reveal();
class FieldError extends Error {
  constructor(index,message){
    super(message);
    this.index=index;
  }
}
const cents=(v,index=0)=>{
  if(!/^\d{1,9}(\.\d{1,2})?$/.test(v)) throw new FieldError(index,'Enter an amount from 0 to 999,999,999.99 with up to two decimal places.');
  const [whole,fraction='']=v.split('.');
  return Number(whole)*100+Number(fraction.padEnd(2,'0'));
};
const money=n=>(n/100).toFixed(2);
function units(v,index=0){
  if(!/^\d{1,9}$/.test(v)||Number(v)<1) throw new FieldError(index,'Enter a whole number from 1 to 999,999,999.');
  return Number(v);
}
const tools=[
 ['Quote comparison','Compare two offers for the same work. Include taxes and other mandatory fees in each base.',['A · Base','A · Delivery','B · Base','B · Delivery'],['500','120','570','25'],values=>{
   const [a,b,c,d]=values.map(cents),x=a+b,y=c+d;
   return 'A = '+money(x)+' · B = '+money(y)+' · '+(x===y?'Equal totals':(x<y?'A':'B')+' costs '+money(Math.abs(x-y))+' less');
 },'buyer','Explore quote reports'],
 ['Invoice arithmetic','Check subtotal plus tax less discount against the stated total. Include other fees in the subtotal.',['Subtotal','Tax','Discount','Stated total'],['600','40','20','620'],v=>{
   const [a,b,c,d]=v.map(cents),x=a+b-c;
   if(x<0) throw new FieldError(2,'The discount cannot exceed the subtotal plus tax.');
   return 'Expected '+money(x)+' · '+(x===d?'Totals match':'Stated minus expected = '+money(d-x));
 },'check','Check invoice fields'],
 ['Unit cost','Divide the delivered total by the number of usable units. Rounded to four decimals.',['Delivered total','Usable units'],['620','250'],v=>(cents(v[0])/100/units(v[1],1)).toFixed(4)+' per unit','rfq','Prepare a free RFQ'],
 ['Usage estimate','Proposed rate of 0.01 USDC per document. Excludes network fees. The free review cannot take payment.',['Documents'],['1'],v=>money(units(v[0]))+' USDC proposed · 0.00 due now','checkout','Review checkout'],
 ['Listing readiness','Replace the example with your service details. Describe rights briefly without pasting private evidence. This checklist does not verify or publish your listing.',['Service','Territory','Pricing unit','Lead time','Evidence or rights note'],['Crane rental','Laredo','Per day','',''],v=>{
   const missing=tools[4][2].filter((_,i)=>!v[i]);
   return (5-missing.length)+'/5 fields filled · '+(missing.length?'Add '+missing.join(', '):'Ready for human review');
 },'provider','Preview your storefront']
];
const slugs=['quotes','invoice','unit-cost','usage','listing'];
const drafts=new Map();
const listing=get('listing'),description=get('description'),copyState=get('copyState');
function clearDraft(){
  listing.hidden=true;
  description.value='';
  copyState.textContent='';
}
get('copyDraft').onclick=async()=>{
  const value=description.value;
  if(!value||listing.hidden)return;
  try{
    await navigator.clipboard.writeText(value);
    if(value===description.value)copyState.textContent='Copied. Paste into Service description in the preview.';
  }catch{
    if(value!==description.value)return;
    description.focus();
    description.select();
    copyState.textContent='Text selected. Use your device’s Copy command.';
  }
};
function selectTool(index){
  clearDraft();
  const [name,help,labels,values,calculate,dest,link]=tools[index];
  const form=get('calc');
  get('choices').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)));
  document.querySelector('#calculator h3').textContent=name;
  document.querySelector('#calculator p').textContent=help;
  form.replaceChildren();
  const inputs=labels.map((label,i)=>{
    const node=document.createElement('label'),input=document.createElement('input');
    node.textContent=label;
    input.value=(drafts.get(index)||values)[i];input.maxLength=120;
    if(index<4)input.inputMode=index===3||(index===2&&i===1)?'numeric':'decimal';
    node.append(input);form.append(node);return input;
  });
  const button=document.createElement('button');button.textContent=index===4?'Review listing':'Calculate';form.append(button);
  get('more').href='../explore/en/index.html#'+dest;get('more').textContent=link+' →';
  const answer=get('answer');
  function clearFeedback(){
    answer.textContent='';
    for(const input of inputs){
      input.removeAttribute('aria-invalid');
      input.removeAttribute('aria-describedby');
    }
    clearDraft();
  }
  function flag(input){
    input.setAttribute('aria-invalid','true');
    input.setAttribute('aria-describedby','answer');
  }
  form.oninput=()=>{
    drafts.set(index,inputs.map(input=>input.value));
    clearFeedback();
  };
  function evaluateTool(interactive){
    clearFeedback();
    const data=inputs.map(input=>input.value.trim());
    try{
      answer.textContent=calculate(data);
      if(index===4){
        const missing=inputs.filter((_,i)=>!data[i]);
        if(missing.length){
          if(interactive){
            missing.forEach(flag);
            missing[0].focus();
          }
          return;
        }
        const [service,,unit,time]=data;
        description.value=[service,'Pricing unit — '+unit,'Lead time — '+time].join('\n');
        listing.hidden=false;
      }
    }
    catch(error){
      if(!(error instanceof FieldError))throw error;
      const input=inputs[error.index];
      answer.textContent='Check inputs. '+labels[error.index]+' — '+error.message;
      flag(input);
      if(interactive)input.focus();
    }
  }
  form.onsubmit=e=>{e.preventDefault();evaluateTool(true)};
  if(index===4&&drafts.has(index)){
    answer.textContent='Draft restored. Select Review listing to prepare your storefront description.';
  }else{
    evaluateTool(false);
  }
}
tools.forEach(([name],i)=>{
 const button=document.createElement('button');button.textContent=name;
 button.id='tool-'+slugs[i];
 button.onclick=()=>{
   selectTool(i);
   if(location.hash!=='#'+button.id)history.replaceState(null,'','#'+button.id);
 };
 get('choices').append(button);
});
function openTool(){
  const i=slugs.findIndex(slug=>location.hash==='#tool-'+slug);
  if(i<0)return false;
  selectTool(i);
  get('choices').scrollIntoView({block:'start'});
  return true;
}
window.addEventListener('hashchange',openTool);
if(!openTool())selectTool(0);
window.addEventListener('pagehide',()=>{
  drafts.clear();
  clearDraft();
  get('calc').reset();
  get('answer').textContent='';
});
window.addEventListener('pageshow',event=>{
  if(event.persisted&&!openTool())selectTool(0);
});
