// Exercise the shipped scripts with an in-memory DOM. See test_market.py for browser coverage.
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
const read=path=>readFileSync(new URL(path,import.meta.url),'utf8');
for(const lang of ['en','fr','es','pt','de','zh-Hans']){
  const html=read(lang+'/index.html');
  const elements=new Map();
  class Box{
    constructor(){this.dataset={};this.children=[];this.style={};this.value=''}
    append(...items){this.children.push(...items)}
    replaceChildren(...items){this.children=items}
    setAttribute(){}
    before(){}
    after(){}
    querySelector(){return new Box()}
  }
  function el(name){
    if(!elements.has(name))elements.set(name,new Box());
    return elements.get(name);
  }
  const document={documentElement:{lang},querySelector:s=>s.startsWith('[data-id')?null:el(s),
    querySelectorAll:()=>[],getElementById:id=>el('#'+id),createElement:()=>new Box()};
  for(const attr of ['aliases','copy'])el('#check').dataset[attr]=html.match(new RegExp('data-'+attr+'="([^"]+)"'))[1].replaceAll('&quot;','"');
  el('#results').dataset.status=html.match(/data-status="([^"]+)"/)[1];
  const env=vm.createContext({document,location:{hash:''},window:{addEventListener(){}},Option:Box,TextEncoder});
  const run=s=>vm.runInContext(s,env);
  for(const name of ['catalog','app','checker'])run(read(name+'.js'));
  assert.equal(run('labels.length'),27);
  assert.equal(run('catalog.length'),298);
  assert.equal(run("catalog.filter(r=>matches(r,'','','Local tests','')).length"),2);
  assert(run("catalog.every(r=>matches(r,'',String(task(r)),r[2],r[1]))"));
  assert.equal(run("catalog.filter(r=>matches(r,'invoice','2','Local tests','')).length"),1);
  assert.equal(el('#results').children.length,8);
  run("stage.value='Local tests';stage.onchange()");
  assert.equal(el('#results').children.length,2);
  const requests=el('#agent').children.at(-1).children.slice(2).map(card=>JSON.parse(card.children[1].textContent));
  assert.equal(requests.length,5);
  assert.equal(requests[3].params.name,'agentnet.checkout');
  assert.equal(requests[3].params.arguments.offer,'document_extract');
  const [,info,area,sample,check,clear,result]=el('#check').children.at(-1).children;
  sample.onclick();check.onclick();
  assert(result.textContent.includes('5/5') && result.textContent.includes('2/5'));
  assert(result.textContent.split('\n')[1].includes('#1'));
  assert(!result.textContent.includes('INV-'));
  for(const invalid of ['one','x\n---\n','a\n---\n'+'é'.repeat(16384),Array(11).fill('a').join('\n---\n')]){
    area.value=invalid;check.onclick();assert(result.textContent.startsWith(run('labels[18]')));
  }
  area.value='Invoice: AN-0001'.padEnd(20001,'x')+'\n---\nIssuer: Other';
  check.onclick();assert(result.textContent.startsWith(run('labels[18]')));
  area.value='Issuer: A\n'.padEnd(12000,'x')+'\n---\n'+'Issuer: B\n'.padEnd(12000,'x');
  check.onclick();assert(result.textContent.includes('#2'));
  const input=el('#document');
  el('#score').scrollIntoView=()=>{};
  function checkInput(value,accepted){
    input.value=value;input.oninput();el('#run').onclick();
    assert.equal(el('#demo').disabled,!accepted);
    assert.equal(el('#download').hidden,!accepted);
    assert.equal(Boolean(el('#error').textContent),!accepted);
  }
  const prefix='Invoice: AN-0001\nNote: ';
  for(const body of [prefix.padEnd(20000,'a'),(prefix+'界'.repeat(8384)).padEnd(16000,'a'),
                     prefix.padEnd(19999,'a')+'😀',prefix.padEnd(19999,'a')+'ﬃ']){
    checkInput(body,true);
    checkInput(body+'a',false);
  }
  clear.onclick();assert.equal(result.textContent,'');assert.equal(area.value,'');
  console.log(lang,'passed');
}
