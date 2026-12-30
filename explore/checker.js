// Browser-only preflight. Never submit document content or include it in a report.
(()=>{
  const el=id=>document.getElementById(id);
  const words=JSON.parse(el('check').dataset.copy);
  const input=el('document');
  const size=value=>new TextEncoder().encode(value).length;
  const limit=32768;
  const keys=['reference','date','issuer','total','currency'];
  const labels=[
    /^(?:reference|ref\.?|invoice(?:\s*(?:no\.?|number|#))?|po(?: number)?|purchase order|rfq|quote|referencia|referência|référence|referenz|rechnungsnummer|编号|发票号)$/iu,
    /^(?:date|invoice date|issue date|fecha|data|datum|日期|开票日期)$/iu,
    /^(?:issuer|vendor|supplier|seller|emisor|emissor|émetteur|aussteller|lieferant|开票方|供应商)$/iu,
    /^(?:total|grand total|amount due|gesamtbetrag|gesamt|montant total|总额|合计)$/iu,
    /^(?:currency|moneda|moeda|devise|währung|币种)$/iu
  ];
  const money=/\b(?:USD|EUR|GBP|CAD|AUD|BRL|CNY|JPY|MXN|INR|CHF)\b/gi;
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
      const i=labels.findIndex(re=>re.test(pair[1].trim()));
      if(i>=0) buckets[i].push(pair[2].trim());
    }
    const single=buckets.map(list=>list.length===1 && !placeholder.test(list[0])?list[0]:'');
    const codes=[...new Set([...buckets[3],...buckets[4]].flatMap(v=>v.toUpperCase().match(money)||[]))];
    const amount=single[3].replace(money,'').replace(/[€$£¥]/g,'').trim();
    return [
      /^[\p{L}\d][\p{L}\d./_#-]{0,79}$/u.test(single[0]),
      dateOK(single[1]),
      /\p{L}/u.test(single[2]) && single[2].length<=160 && !/[<>]/.test(single[2]),
      /^(?:\d{1,15}|\d{1,3}(?:,\d{3})+)(?:\.\d{1,2})?$|^\d{1,15},\d{1,2}$/.test(amount),
      codes.length===1 && (!buckets[4].length || single[4].toUpperCase()===codes[0])
    ];
  }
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
  function invalidate(isSample=false){
    revision++;
    sample=isSample;
    el('error').textContent='';
    el('source').textContent=words[sample?23:28];
    el('size').textContent=(size(input.value)/1024).toFixed(1)+' / 32 KiB';
    el('terms').hidden=true;
    el('review').setAttribute('aria-expanded','false');
    paint(null);
  }
  function run(){
    const value=input.value;
    if(!value.trim() || size(value)>limit || /[\x00-\x08\x0B\x0C\x0E-\x1F]/.test(value)){
      invalidate();
      el('error').textContent=words[22];
      return;
    }
    paint(analyze(value));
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
      input.value=new TextDecoder('utf-8',{fatal:true}).decode(data);
      invalidate();
      run();
    }catch{
      if(id===revision) el('error').textContent=words[22];
    }
  };
  el('download').onclick=()=>{
    if(!report) return;
    const url=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:'application/json'}));
    const a=document.createElement('a');
    a.href=url;
    a.download='agentnet-field-check.json';
    a.click();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  };
  el('review').onclick=()=>{
    el('terms').hidden=!el('terms').hidden;
    el('review').setAttribute('aria-expanded',String(!el('terms').hidden));
    if(!el('terms').hidden) el('terms').scrollIntoView({block:'nearest'});
  };
  el('back').onclick=()=>{el('review').click();el('review').focus()};
  window.addEventListener('pagehide',()=>{input.value='';invalidate()});
  invalidate();
})();
