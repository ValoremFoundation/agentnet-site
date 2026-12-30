'use strict';
const $ = selector => document.querySelector(selector);
$('select').onchange = e => location.assign('../'+e.target.value+'/'+location.hash);
const sections = ['check','rfq','suppliers','buyer','provider','agent'];
function navigate(){
  const active = sections.includes(location.hash.slice(1)) ? location.hash.slice(1) : 'check';
  for(const id of sections){
    $('#'+id).hidden = id !== active;
    $('nav a[href="#'+id+'"]').setAttribute('aria-current',String(id===active));
  }
  if(location.hash==='#batch' && $('#batch'))$('#batch').open=true;
  if(location.hash==='#catalog')$('#catalog').open=true;
  if(location.hash==='#checkout'){
    $('#terms').hidden=false;
    $('#review').setAttribute('aria-expanded','true');
    $('#terms').scrollIntoView({block:'center'});
  }
}
navigate();
window.addEventListener('hashchange',navigate);
for(const a of document.querySelectorAll('nav a, #quick, #rfq a, #suppliers a')) a.onclick=e=>{
  e.preventDefault();
  history.pushState(null,'',a.hash);
  navigate();
};
window.addEventListener('popstate',navigate);
const modal=$('dialog'), form=$('dialog form'), feedback=$('dialog output');
let offer;
for(const button of document.querySelectorAll('[data-id]')){
  button.onclick=()=>{
    offer=button.dataset.id;
    $('dialog h2').textContent=button.closest('article').querySelector('h2').textContent;
    feedback.textContent='';
    form.reset();
    modal.showModal();
  };
}
$('#close').onclick=()=>modal.close();
form.onsubmit=async event=>{
  event.preventDefault();
  const values=Array.from(form.querySelectorAll('textarea,input'),el=>el.value.trim());
  if(values.some(v=>!v)) return;
  const draft=['AgentNet / '+offer,...values.map((v,i)=>['Need','Location','Deadline'][i]+' — '+v)].join('\n');
  feedback.textContent=draft;
  try{
    await navigator.clipboard.writeText(draft);
    feedback.textContent=feedback.dataset.copied+' ✓\n'+draft;
  }catch{ /* Select the visible draft manually when clipboard access is unavailable. */ }
};
const results=$('#results'), names=results.dataset.status.split('|');
let start=0;
const aliases=JSON.parse($('#check').dataset.aliases);
function searchTerms(id,family){
  const terms=[id,family,labels[task([id,family])]];
  if(id==='document_extract') terms.push(...aliases);
  const pilot=document.querySelector('[data-id="'+id+'"]');
  if(pilot) terms.push(pilot.closest('article').querySelector('h2').textContent);
  return terms.join(' ').toLowerCase().replace(/[-_]/g,' ');
}
$('#family').onchange=()=>{start=0;render()};

// Keep stable catalog identifiers and MCP arguments across locales.
const labels = {
 en:'Browse by task|All stages|Documents|Sourcing|Contact & negotiation|Providers|Agents & data|Payments|All tasks|Inspect locally|Copy JSON|Copied|Offer checklist|I can share the listing|I have dated evidence|I know my price and coverage|Local review only. No upload, order or charge.|Compare document fields|Separate plain text records with a line containing --- (2–10 records, 32 KiB total).|Check batch|Possible duplicate|Review|Clear|Load example|Fields found|Open catalog|Proposed',
 es:'Explorar por tarea|Todos los estados|Documentos|Compras|Contacto y negociación|Proveedores|Agentes y datos|Pagos|Todas las tareas|Inspección local|Copiar JSON|Copiado|Lista de oferta|Puedo compartir la ficha|Tengo pruebas fechadas|Conozco el precio y la cobertura|Solo revisión local. Sin envío, pedido ni cobro.|Comparar campos|Separa los textos con una línea que contenga --- (2–10 registros, 32 KiB en total).|Revisar lote|Posible duplicado|Revisar|Borrar|Cargar ejemplo|Campos detectados|Abrir catálogo|Propuesto',
 pt:'Explorar por tarefa|Todos os estados|Documentos|Compras|Contato e negociação|Fornecedores|Agentes e dados|Pagamentos|Todas as tarefas|Inspeção local|Copiar JSON|Copiado|Lista da oferta|Posso compartilhar o anúncio|Tenho provas datadas|Sei o preço e a cobertura|Revisão local. Sem envio, pedido ou cobrança.|Comparar campos|Separe os textos com uma linha contendo --- (2–10 registros, 32 KiB no total).|Verificar lote|Possível duplicata|Revisar|Limpar|Carregar exemplo|Campos encontrados|Abrir catálogo|Proposto',
 fr:'Parcourir par tâche|Tous les statuts|Documents|Achats|Contact et négociation|Prestataires|Agents et données|Paiements|Toutes les tâches|Inspection locale|Copier le JSON|Copié|Liste de contrôle|Je peux partager cette fiche|J’ai des preuves datées|Je connais le prix et la zone|Vérification locale. Aucun envoi, achat ou débit.|Comparer les champs|Séparez les textes par une ligne contenant --- (2 à 10 documents, 32 Kio au total).|Vérifier le lot|Doublon possible|À vérifier|Effacer|Charger un exemple|Champs détectés|Ouvrir le catalogue|Proposé',
 de:'Nach Aufgabe suchen|Alle Status|Dokumente|Beschaffung|Kontakt und Verhandlung|Anbieter|Agenten und Daten|Zahlungen|Alle Aufgaben|Lokal prüfen|JSON kopieren|Kopiert|Angebotscheck|Ich darf den Eintrag teilen|Ich habe datierte Belege|Preis und Gebiet sind bekannt|Lokale Prüfung. Kein Upload, Kauf oder Einzug.|Felder vergleichen|Texte durch eine Zeile mit --- trennen (2–10 Dokumente, insgesamt 32 KiB).|Stapel prüfen|Mögliches Duplikat|Prüfen|Leeren|Beispiel laden|Erkannte Felder|Katalog öffnen|Geplant',
 'zh-Hans':'按任务浏览|所有状态|文档|采购|沟通与谈判|服务商|智能体与数据|支付|所有任务|本地查看|复制 JSON|已复制|上架清单|我有权分享此信息|我有带日期的证明|我知道价格和服务范围|仅在本地查看。不会上传、下单或扣款。|比较文档字段|用单独一行 --- 分隔纯文本记录（2 至 10 条，共 32 KiB）。|批量检查|可能重复|需核对|清除|加载示例|已找到的字段|打开目录|拟定'
}[document.documentElement.lang].split('|');
function element(tag,text,cls){
  const node=document.createElement(tag);
  node.textContent=text;
  if(cls)node.className=cls;
  return node;
}
function task([id,family]){
  if(/^(document_extract|pdf_|invoice_|document_|ocr_|purchase_order_|rfq-brief|quote-comparison)/.test(id))return 2;
  if(family.startsWith('Provider'))return 5;
  if(['Voice','Scheduling','Negotiation','Email','Text messaging','Conversation controls'].includes(family))return 4;
  if(family==='Settlement and recovery')return 7;
  if(['Data conversion','Language and AI','Discovery','Agent orchestration'].includes(family))return 6;
  return 3;
}
const browse=element('button',labels[25]+' · '+catalog.length,'browse');
$('nav').after(browse);
browse.onclick=()=>{
  $('#catalog').open=true;
  $('#search').focus({preventScroll:true});
  $('#catalog').scrollIntoView({block:'start'});
};
const filters=element('div','','filters');
$('#family').before(filters);
function filterBox(menu,caption,options){
  const box=element('select','');
  box.setAttribute('aria-label',caption);
  box.append(new Option(caption,''));
  options.forEach(([key,label])=>box.append(new Option(label,key)));
  box.onchange=()=>{start=0;render()};
  menu.append(box);
  return box;
}
const tasks=filterBox(filters,labels[8],[2,3,4,5,6,7].map(n=>[n,labels[n]]));
const stages=['Planned','Local tests','Request only'];
const stage=filterBox(filters,labels[1],stages.map((s,i)=>[s,names[i]]));
filters.append($('#family'));
const reset=element('button',labels[22]);
reset.onclick=()=>{
  for(const field of [tasks,stage,$('#family'),$('#search')])field.value='';
  start=0;render();
};
filters.append(reset);
$('#results').before(element('p',labels[16],'privacy'));
function toolCard(name,args){
  const card=element('details','','mcp-card');
  const request=JSON.stringify({jsonrpc:'2.0',id:1,method:'tools/call',params:{name,arguments:args}});
  const pre=element('pre',request);
  const copy=element('button',labels[10]);
  copy.onclick=async()=>{
    try{await navigator.clipboard.writeText(request);copy.textContent=labels[11]}
    catch{const range=document.createRange();range.selectNodeContents(pre);
      getSelection().removeAllRanges();getSelection().addRange(range)}
  };
  card.append(element('summary',name),pre,copy);
  return card;
}
const center=element('div','','mcp-center');
center.append(element('p',labels[16]),element('code','python3 pilots/server.py'),
  toolCard('agentnet.discover',{query:'invoice'}),
  ...['describe','price','checkout'].map(op=>toolCard('agentnet.'+op,{offer:'document_extract'})),
  toolCard('agentnet.provider.register',{}));
$('#agent').append(center);
const ready=element('fieldset','','readiness');
ready.append(element('legend',labels[12]));
const progress=element('output','0 / 3');
for(const message of labels.slice(13,16)){
  const entry=element('label',''),box=element('input','');
  box.type='checkbox';
  box.onchange=()=>{progress.textContent=ready.querySelectorAll(':checked').length+' / 3'};
  entry.append(box,message);ready.append(entry);
}
ready.append(progress,element('p',labels[16],'privacy'));
$('#store').after(ready);

function matches(row,query,category,status,family){
  return (!category || String(task(row))===category) && (!status || row[2]===status)
    && (!family || row[1]===family) && searchTerms(row[0],row[1]).includes(query);
}
function render(){
  const query=$('#search').value.trim().toLowerCase().replace(/[-_]/g,' ');
  const hits=catalog.filter(row=>matches(row,query,tasks.value,stage.value,$('#family').value));
  results.replaceChildren();
  for(const [id,family,status] of hits.slice(start,start+8)){
    const row=document.createElement('div');
    row.className='row';
    const title=document.createElement('div'), state=document.createElement('span');
    title.textContent=id+' · '+family;
    state.textContent=names[['Planned','Local tests','Request only'].indexOf(status)] || status;
    row.append(title,state);
    if(id==='document_extract'){
      const link=document.createElement('a');
      link.href='#checkout';
      link.textContent=$('#quick').textContent;
      link.onclick=()=>setTimeout(navigate,0);
      row.append(link);
    }
    const pilot=document.querySelector('[data-id="'+id+'"]');
    if(pilot){
      const button=document.createElement('button');
      const price=pilot.closest('article').querySelector('strong').textContent;
      button.textContent=pilot.textContent+' · '+labels[26]+' '+price;
      button.onclick=()=>pilot.click();
      row.append(button);
    }
    const wrapper=element('div','','entry');
    wrapper.append(row);
    const detail=toolCard('agentnet.describe',{offer:id});
    detail.querySelector('summary').textContent=labels[9]+' · agentnet.describe';
    if(id==='supplier_search'){
      const link=element('a',$('nav a[href="#suppliers"]').textContent);
      link.href='#suppliers';
      link.onclick=()=>setTimeout(navigate,0);
      row.append(link);
    }
    const page=element('a',id+' ↗');
    page.href='../../market/operation.html?id='+encodeURIComponent(id);
    detail.append(page);
    wrapper.append(detail);
    results.append(wrapper);
  }
  $('#catalog output').textContent=hits.length ? (start+1)+'–'+Math.min(start+8,hits.length)+' / '+hits.length : results.dataset.empty;
  $('#prev').disabled=start===0;
  $('#next').disabled=start+8>=hits.length;
}
$('#search').oninput=()=>{start=0;render()};
$('#prev').onclick=()=>{start-=8;render()};
$('#next').onclick=()=>{start+=8;render()};
render();
