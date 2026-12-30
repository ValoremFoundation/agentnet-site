'use strict';
const key=new URLSearchParams(location.search).get('id');
const card=Array.from(document.querySelectorAll('article[data-operation]')).find(x=>x.dataset.operation===key);
if(card){
  document.querySelector('#operation h1').textContent=card.querySelector('h2').textContent;
  card.querySelector('h2').hidden=true;
  document.querySelector('#operation').append(card);
  document.querySelector('#all').hidden=true;
  document.title=key+' · AgentNet';
}
