// Browser-only preflight. Only the explicit result download contains field values.
(()=>{
  const el=id=>document.getElementById(id);
  const words=JSON.parse(el('check').dataset.copy);
  const input=el('document');
  const size=value=>new TextEncoder().encode(value).length;
  const limit=32768;
  // Match the AN-0001 preflight profile before NFKC expansion. Count Unicode
  // code points, not UTF-16 units. This is not a production order limit.
  const maxChars=20000;
  const unit=({en:'characters',es:'caracteres',pt:'caracteres',fr:'caractères',
    de:'Zeichen','zh-Hans':'字符'})[document.documentElement.lang] || 'characters';
  const charHint=maxChars+' '+unit;
  function fits(text){
    return size(text)<=limit && Array.from(text).length<=maxChars;
  }
  const keys=['reference','date','issuer','total','currency'];
  const fieldPatterns=[
    /^(?:reference|ref\.?|invoice(?:\s*(?:no\.?|number|#))?|po(?: number)?|purchase order|rfq|quote|referencia|referência|référence|referenz|rechnungsnummer|编号|发票号)$/iu,
    /^(?:date|invoice date|issue date|fecha|data|datum|日期|开票日期)$/iu,
    /^(?:issuer|vendor|supplier|seller|emisor|emissor|émetteur|aussteller|lieferant|开票方|供应商)$/iu,
    /^(?:total|grand total|amount due|gesamtbetrag|gesamt|montant total|总额|合计)$/iu,
    /^(?:currency|moneda|moeda|devise|währung|币种)$/iu
  ];
  const moneyCode='(?:USD|EUR|GBP|CAD|AUD|BRL|CNY|JPY|MXN|INR|CHF)';
  const money=new RegExp('\\b'+moneyCode+'\\b','gi');
  const moneyPrefix=new RegExp('^(?:[€$£¥]\\s*|'+moneyCode+'\\s+){0,2}','i');
  const moneySuffix=new RegExp('(?:\\s*[€$£¥]|\\s+'+moneyCode+'){0,2}$','i');
  const placeholder=/^(?:n\/?a|none|null|unknown|tbd|[-?]+)$/i;
  function dateOK(value){
    const m=/^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})$/.exec(value);
    if(!m) return false;
    const d=new Date(Date.UTC(+m[1],m[2]-1,+m[3]));
    return d.getUTCFullYear()===+m[1] && d.getUTCMonth()===m[2]-1 && d.getUTCDate()===+m[3];
  }
  function analyze(text){
    const buckets=keys.map(()=>[]);
    for(const line of text.normalize('NFKC').split(/[\r\n]+/)){
      const pair=/^([^:]{1,45}):(.*)$/.exec(line.trim());
      if(!pair) continue;
      const i=fieldPatterns.findIndex(re=>re.test(pair[1].trim()));
      if(i>=0) buckets[i].push(pair[2].trim());
    }
    const single=buckets.map(list=>list.length===1 && !placeholder.test(list[0])?list[0]:'');
    const codes=[...new Set([...buckets[3],...buckets[4]].flatMap(v=>v.toUpperCase().match(money)||[]))];
    // A currency marker is a label, not a digit separator. Do not turn
    // '12$50' into 1250 or imply that € and USD are compatible.
    const symbols=buckets[3].flatMap(v=>v.match(/[€$£¥]/g)||[]);
    const compatible={'€':['EUR'],'$':['USD','CAD','AUD','MXN'],'£':['GBP'],'¥':['JPY','CNY']};
    const codeCount=(single[3].match(money)||[]).length;
    const symbolCount=(single[3].match(/[€$£¥]/g)||[]).length;
    const amount=single[3].replace(moneyPrefix,'').replace(moneySuffix,'').trim();
    // Symbols alone do not identify an ISO currency.
    const amountMarkersOK=codeCount<=1 && symbolCount<=1;
    const currencyOK=codes.length===1 &&
      (!buckets[4].length || single[4].toUpperCase()===codes[0]) &&
      symbols.every(symbol=>compatible[symbol].includes(codes[0]));
    const flags=[
      /^[\p{L}\d][\p{L}\d./_#-]{0,79}$/u.test(single[0]),
      dateOK(single[1]),
      /\p{L}/u.test(single[2]) && single[2].length<=160 && !/[<>]/.test(single[2]),
      amountMarkersOK && /^(?:\d{1,15}|\d{1,3}(?:,\d{3})+)(?:\.\d{1,2})?$|^\d{1,15},\d{1,2}$/.test(amount),
      currencyOK
    ];
    single[4]=codes[0];
    return {flags, values:keys.map((key,i)=>flags[i]?single[i]:null)};
  }
  // Batch review shares the single-document parser. Discard values after comparison.
  function batchFlags(text){
    if(size(text)>limit || /[\x00-\x08\x0B\x0C\x0E-\x1F]/.test(text))return null;
    const docs=text.split(/^[ \t]*---[ \t]*\r?$/m);
    if(docs.length<2 || docs.length>10 || docs.some(d=>!d.trim() || !fits(d)))return null;
    const seen=new Map();
    return docs.map((doc,i)=>{
      const {flags,values}=analyze(doc);
      const key=flags[0] && flags[2] ? JSON.stringify([values[2],values[0]]).toLowerCase():null;
      const duplicate=key && seen.get(key);
      if(key && !duplicate)seen.set(key,i+1);
      return {missing:keys.filter((_,j)=>!flags[j]),duplicate:duplicate||null};
    });
  }
  const batch=element('details','');
  batch.id='batch';
  if(location.hash==='#batch')batch.open=true;
  const area=element('textarea','');
  area.spellcheck=false;
  area.autocomplete='off';
  area.setAttribute('aria-label',labels[17]);
  const sampleBatch=element('button',labels[23]);
  const checkBatch=element('button',labels[19]);
  const clearBatch=element('button',labels[22]);
  const result=element('pre','');
  result.setAttribute('aria-live','polite');
  area.oninput=()=>{result.textContent=''};
  sampleBatch.onclick=()=>{
    const demo='Reference: INV-110\nDate: 2026-12-01\nIssuer: Example Co\nTotal: 12 USD';
    area.value=[demo,demo,'Issuer: Example Co\nReference: INV-111'].join('\n---\n');
    area.oninput();
  };
  clearBatch.onclick=()=>{area.value='';area.oninput()};
  checkBatch.onclick=()=>{
    const report=batchFlags(area.value);
    result.textContent=report?report.map(({missing,duplicate},i)=>
      '#'+(i+1)+' · '+labels[24]+' '+(5-missing.length)+'/5'+
      (duplicate?' · '+labels[20]+' #'+duplicate:'')+
      (missing.length?' · '+labels[21]+' '+missing.map(k=>words[10+keys.indexOf(k)]).join(', '):'')
    ).join('\n'):labels[18]+' · '+charHint;
  };
  batch.append(element('summary',labels[17]),element('p',labels[18]+' · '+charHint+' / '+words[6]+'. '+labels[16]),
    area,sampleBatch,checkBatch,clearBatch,result);
  el('check').append(batch);
  window.addEventListener('pagehide',clearBatch.onclick);
  let report=null, revision=0, sample=false;
  function paint(flags){
    const count=flags?.filter(Boolean).length||0;
    el('fill').style.width=(count*20)+'%';
    el('score').textContent=flags?words[16]+' · '+count+' / 5':'';
    el('fields').replaceChildren();
    keys.forEach((key,i)=>{
      const row=document.createElement('div'),state=document.createElement('span');
      row.className='row';
      state.textContent=!flags?'—':flags[i]?'✓ '+words[16]:words[30];
      state.className=!flags?'':flags[i]?'hit':'miss';
      row.append(words[10+i],state);
      el('fields').append(row);
    });
    el('download').hidden=!flags;
    report=flags?{operation:'document_extract',mode:'local_check',sample,charged:false,
      fields:Object.fromEntries(keys.map((k,i)=>[k,flags[i]?'detected':'review']))}:null;
  }
  let extraction=null, receipt=null;
  // A checkout deep link can arrive without a document. Keep the sample
  // action separate from any future purchase and preserve any user draft.
  function reviewStart(){
    el('reviewStart').hidden=!!extraction;
    el('reviewSample').hidden=input.value.length!==0;
    el('demo').hidden=!extraction;
    el('back').hidden=!extraction;
  }
  function resetOrder(){
    extraction=null;
    receipt=null;
    el('demo').disabled=true;
    el('hint').hidden=false;
    el('delivery').hidden=true;
    el('raw').open=false;
    el('raw').querySelector('pre').textContent='';
    for(const id of ['values','created','demoId']) el(id).replaceChildren();
    for(const step of document.querySelectorAll('.steps b')) step.classList.remove('done');
  }
  function invalidate(isSample=false){
    resetOrder();
    revision++;
    sample=isSample;
    el('error').textContent='';
    el('source').textContent=words[sample?23:28];
    const value=input.value;
    const bytes=size(value);
    el('size').textContent=bytes+' / '+limit+' B · '+
      (bytes>limit?'':Array.from(value).length+' / ')+charHint;
    el('terms').hidden=location.hash!=='#checkout';
    el('review').setAttribute('aria-expanded',String(!el('terms').hidden));
    paint(null);
    reviewStart();
  }
  function run(){
    const value=input.value;
    if(!value.trim() || !fits(value) || /[\x00-\x08\x0B\x0C\x0E-\x1F]/.test(value)){
      invalidate();
      el('error').textContent=words[22]+' · '+charHint;
      return;
    }
    if(!extraction){
      const {flags,values}=analyze(value);
      paint(flags);
      if(flags.some(Boolean)){
        extraction={
          operation:'document_extract',mode:'local_demo',sample,
          fields:Object.fromEntries(keys.map((key,i)=>[key,values[i]])),
          needs_review:keys.filter((key,i)=>!flags[i])
        };
        el('demo').disabled=false;
        reviewStart();
        el('hint').hidden=true;
      }
    }
    el('score').scrollIntoView({block:'nearest'});
  }
  input.oninput=()=>invalidate();
  el('run').onclick=run;
  el('clear').onclick=()=>{input.value='';invalidate();input.focus()};
  el('sample').onclick=()=>{
    input.value=['INV-2048','2026-12-29','Example Co.','125.00','USD'].map((v,i)=>words[10+i]+': '+v).join('\n');
    invalidate(true);
    run();
  };
  el('reviewSample').onclick=()=>{
    if(input.value || extraction) return;
    el('sample').click();
    if(sample && extraction?.mode==='local_demo') showDemo();
  };
  el('reviewInput').onclick=()=>{
    input.focus({preventScroll:true});
    input.scrollIntoView({block:'center'});
  };
  el('file').onchange=async e=>{
    const file=e.target.files[0];
    if(!file) return;
    e.target.value='';
    input.value='';
    invalidate();
    const id=revision;
    try{
      if(!/\.txt$/i.test(file.name)||file.size>limit) throw Error();
      const data=await file.arrayBuffer();
      if(id!==revision) return;
      const decoded=new TextDecoder('utf-8',{fatal:true}).decode(data);
      if(!fits(decoded)) throw Error();
      input.value=decoded;
      invalidate();
      run();
    }catch{
      if(id===revision) el('error').textContent=words[22]+' · '+charHint;
    }
  };
  function download(data,name){
    if(!data) return;
    const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));
    const a=document.createElement('a');
    a.href=url;
    a.download=name;
    a.click();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  };
  el('download').onclick=()=>download(report,'agentnet-field-check.json');
  el('save').onclick=()=>download(receipt && extraction,'agentnet-demo-result.json');
  el('receipt').onclick=()=>download(receipt,'agentnet-demo-receipt.json');
  el('again').onclick=()=>el('clear').click();
  function showDemo(){
    if(!extraction) return;
    if(!receipt){
      const bytes=crypto.getRandomValues(new Uint8Array(8));
      const id='DEMO-'+Array.from(bytes,n=>n.toString(16).padStart(2,'0')).join('');
      receipt={
        mode:'local_demo',demo_id:id,operation:extraction.operation,
        created_at:new Date().toISOString(),sample,asset:'USDC',amount_atomic:'0',
        decimals:6,paid:false,settled:false,payment_reference:null
      };
      extraction.demo_id=id;
      el('demoId').textContent=id;
      el('created').textContent=new Date(receipt.created_at).toLocaleString(document.documentElement.lang);
      keys.forEach((key,i)=>{
        const row=document.createElement('div'),value=document.createElement('strong');
        row.className='row';
        value.textContent=extraction.fields[key]??words[30];
        row.append(words[10+i],value);
        el('values').append(row);
      });
      el('raw').querySelector('pre').textContent=JSON.stringify(extraction,null,2);
      for(const step of document.querySelectorAll('.steps b')) step.classList.add('done');
      el('delivery').hidden=false;
    }
    el('resultTitle').focus({preventScroll:true});
    el('delivery').scrollIntoView({block:'start'});
  };
  el('demo').onclick=showDemo;
  el('review').onclick=()=>{
    el('terms').hidden=!el('terms').hidden;
    el('review').setAttribute('aria-expanded',String(!el('terms').hidden));
    if(!el('terms').hidden) el('terms').scrollIntoView({block:'nearest'});
  };
  el('back').onclick=()=>{el('review').click();el('review').focus()};
  window.addEventListener('pagehide',()=>{input.value='';invalidate()});
  invalidate();
})();
