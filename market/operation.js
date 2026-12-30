'use strict';
const item=catalog.find(([key])=>key===new URLSearchParams(location.search).get('id'));
if(item){
  const [id,family,status]=item;
  const box=document.querySelector('#operation');
  box.querySelector('h1').textContent=id.replace(/[_-]/g,' ');
  box.querySelector('small').textContent=family+' / '+status;
  const note=document.createElement('p');
  note.textContent='Inspect this operation with a local MCP client. This request returns a description only. No job, charge or message is created.';
  const code=document.createElement('pre');
  code.textContent=JSON.stringify({jsonrpc:'2.0',id:1,method:'tools/call',params:{name:'agentnet.describe',arguments:{offer:id}}},null,2);
  const link=document.createElement('a');
  link.className='action';
  if(['document_extract','supplier_search','supplier-shortlist','rfq-brief','quote-comparison'].includes(id)){
    link.href=id+'.html';link.textContent='See service details →';
  }else{
    link.href='../explore/en/index.html#agent';link.textContent='Read MCP setup →';
  }
  box.append(note,code,link);
}
