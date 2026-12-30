'use strict';
(()=>{
  const el=id=>document.getElementById(id);
  const u=JSON.parse(el('labels').dataset.words);
  const request=el('request'), store=el('store'), f=request.elements;
  const show=(tag,value)=>{const node=document.createElement(tag);node.textContent=value;return node};
  const normalize=s=>s.normalize('NFKD').replace(/\p{M}/gu,'').toLowerCase().trim();
  const businesses=[
    ['Suarez Bros. Crane & Heavy Haul',14,'https://sbcrane.com/terminals/','crane grua guindaste grue kran 起重机 heavy haul'],
    ['HLI Laredo',15,'https://www.hli.us.com/hli-laredo/','transloading storage warehouse almacen armazem entrepot lager 转运 仓储']
  ];
  const day=offset=>{
    const d=new Date();
    d.setDate(d.getDate()+offset);
    return [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');
  };
  f.reply.min=f.service.min=day(0);
  function reset(){
    el('draft').textContent='';
    el('export').hidden=true;
    f.service.setCustomValidity('');
  }
  function select(company){
    reset();
    el('recipient').textContent=company||'';
    el('remove').hidden=!company;
  }
  el('remove').onclick=()=>select('');
  function search(){
    const terms=normalize(el('find').value).split(/\s+/);
    const target=el('directory');
    target.replaceChildren();
    for(const [name,i,url,keywords] of businesses){
      const area='Laredo, TX';
      if(!terms.every(q=>normalize([name,u[i],area,keywords].join(' ')).includes(q)))continue;
      const card=document.createElement('article');
      const link=show('a',u[16]+' ↗');
      link.href=url;
      link.target='_blank';
      link.rel='noopener noreferrer';
      const button=show('button',u[17]);
      button.onclick=()=>{
        select(name);
        if(!f.area.value) f.area.value=area;
        if(!f.job.value) f.job.value=u[i];
        history.pushState(null,'','#rfq');
        navigate();
        f.job.focus();
      };
      card.append(show('small',area),show('h2',name),show('p',u[i]),link,show('p',u[29]),button);
      target.append(card);
    }
    el('none').hidden=!!target.children.length;
  }
  el('find').oninput=search;
  search();
  el('example').onclick=()=>{
    select('');
    f.job.value=u[14];
    f.qty.value='1 × 50 t';
    f.area.value='Laredo, TX';
    f.reply.value=day(2);
    f.service.value=day(7);
    f.notes.value='';
  };
  function validate(form){
    for(const field of form.querySelectorAll('[required]')){
      if(!field.value.trim()){
        field.value='';
        field.reportValidity();
        return false;
      }
    }
    return true;
  }
  request.oninput=reset;
  request.onsubmit=e=>{
    e.preventDefault();
    reset();
    if(!validate(request))return;
    if(f.reply.value>f.service.value){
      f.service.setCustomValidity(u[27]);
      f.service.reportValidity();
      return;
    }
    el('draft').textContent=Array.from(request.querySelectorAll('label')).map(label=>{
      const value=label.control.value.trim();
      return value?label.firstChild.textContent+' — '+value:'';
    }).filter(Boolean).join('\n');
    el('export').hidden=false;
    el('export').scrollIntoView({block:'nearest'});
  };
  el('export').onclick=()=>{
    if(!el('draft').textContent)return;
    const text=[u[9],el('recipient').textContent,el('draft').textContent,u[10]].filter(Boolean).join('\n\n');
    const a=document.createElement('a');
    a.download='AgentNet-RFQ.txt';
    a.href=URL.createObjectURL(new Blob([text],{type:'text/plain;charset=utf-8'}));
    a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  };
  store.oninput=()=>{
    el('profile').replaceChildren();
    el('saveStore').hidden=true;
  };
  el('saveStore').onclick=()=>{
    if(!el('profile').children.length)return;
    const data={published:false,mode:'private_draft',...Object.fromEntries(new FormData(store))};
    const a=document.createElement('a');
    a.download='AgentNet-Storefront.json';
    a.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));
    a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  };
  store.onsubmit=e=>{
    e.preventDefault();
    if(!validate(store))return;
    const s=store.elements;
    el('profile').replaceChildren(show('h2',s.business.value),show('small',s.area.value),show('p',s.service.value));
    el('saveStore').hidden=false;
    el('profile').scrollIntoView({block:'nearest'});
  };
  window.addEventListener('pagehide',()=>{
    request.reset();store.reset();select('');store.oninput();
  });
  if(location.hash==='#checkout') navigate();
})();
