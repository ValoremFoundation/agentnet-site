'use strict';
const get=id=>document.getElementById(id);
const sample=get('payload').defaultValue;
const equal=(x,y)=>x===y || (x && y && typeof x==='object' && typeof y==='object' &&
 !Array.isArray(x) && Object.keys(x).length===Object.keys(y).length &&
 Object.keys(y).every(k=>Object.hasOwn(x,k)&&equal(x[k],y[k])));
get('inspect').onclick=()=>{
  let ok=false;
  try{ok=equal(JSON.parse(get('payload').value),JSON.parse(sample))}catch{}
  get('snapshot').hidden=!ok;
  get('verdict').textContent=ok?'Matches this example. Recorded response below.':'Use the sample request only. No documents, payment arguments or other tools.';
};
get('payload').oninput=()=>{get('snapshot').hidden=true;get('verdict').textContent=''};
get('inspect').click();
get('reset').onclick=()=>{get('payload').value=sample;get('inspect').click()};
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
const cents=v=>{
  if(!/^\d{1,9}(\.\d{1,2})?$/.test(v)) throw Error();
  const [whole,fraction='']=v.split('.');
  return Number(whole)*100+Number(fraction.padEnd(2,'0'));
};
const money=n=>(n/100).toFixed(2);
function units(v){
  if(!/^\d{1,9}$/.test(v)||Number(v)<1) throw Error();
  return Number(v);
}
const tools=[
 ['Quote comparison','Compare two offers for the same work. Include taxes and other mandatory fees in each base.',['A · Base','A · Delivery','B · Base','B · Delivery'],['500','120','570','25'],values=>{
   const [a,b,c,d]=values.map(cents),x=a+b,y=c+d;
   return 'A = '+money(x)+' · B = '+money(y)+' · '+(x===y?'Equal totals':(x<y?'A':'B')+' costs '+money(Math.abs(x-y))+' less');
 },'buyer','Explore quote reports'],
 ['Invoice arithmetic','Check subtotal plus tax less discount against the stated total. Include other fees in the subtotal.',['Subtotal','Tax','Discount','Stated total'],['600','40','20','620'],v=>{
   const [a,b,c,d]=v.map(cents),x=a+b-c;
   if(x<0) throw Error();
   return 'Expected '+money(x)+' · '+(x===d?'Totals match':'Stated minus expected = '+money(d-x));
 },'check','Check invoice fields'],
 ['Unit cost','Divide the delivered total by the number of usable units. Rounded to four decimals.',['Delivered total','Usable units'],['620','250'],v=>(cents(v[0])/100/units(v[1])).toFixed(4)+' per unit','rfq','Prepare a free RFQ'],
 ['Usage estimate','Estimate document extraction at the proposed one-cent rate. Excludes network fees. No live quote or payment.',['Documents'],['100'],v=>money(units(v[0]))+' USDC proposed · 0.00 due now','checkout','Review checkout'],
 ['Listing readiness','Check whether your draft addresses five buyer questions. No verification or publication occurs.',['Service','Territory','Pricing unit','Lead time','Evidence or rights'],['Crane rental','Laredo','Per day','',''],v=>{
   const missing=tools[4][2].filter((_,i)=>!v[i]);
   return (5-missing.length)+'/5 fields filled · '+(missing.length?'Add '+missing.join(', '):'Ready for human review');
 },'provider','Preview your storefront']
];
function selectTool(index){
  const [name,help,labels,values,calculate,dest,link]=tools[index];
  const form=get('calc');
  get('choices').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)));
  document.querySelector('#calculator h3').textContent=name;
  document.querySelector('#calculator p').textContent=help;
  form.replaceChildren();
  const inputs=labels.map((label,i)=>{
    const node=document.createElement('label'),input=document.createElement('input');
    node.textContent=label;
    input.value=values[i];input.maxLength=120;
    if(index<4)input.inputMode='decimal';
    node.append(input);form.append(node);return input;
  });
  const button=document.createElement('button');button.textContent=index===4?'Review listing':'Calculate';form.append(button);
  get('more').href='../explore/en/index.html#'+dest;get('more').textContent=link+' →';
  form.oninput=()=>get('answer').textContent='';
  form.onsubmit=e=>{
    e.preventDefault();
    try{get('answer').textContent=calculate(inputs.map(input=>input.value.trim()))}
    catch{get('answer').textContent='Check inputs. Use nonnegative amounts with up to two decimals and positive whole counts.'}
  };
  form.requestSubmit();
}
tools.forEach(([name],i)=>{
 const button=document.createElement('button');button.textContent=name;
 button.onclick=()=>selectTool(i);get('choices').append(button);
});
selectTool(0);
