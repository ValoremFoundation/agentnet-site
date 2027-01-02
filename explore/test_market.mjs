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
  // Exercise the actual published acquisition-guide examples, not a separately
  // maintained copy. This prevents instructions from drifting from the tool.
  function guideSample(slug,anchor){
    const html=read('../market/'+slug+'.html');
    assert(html.includes('href="../explore/en/index.html#'+anchor+'"'));
    assert(html.includes('Worked example · Sample only'));
    const sample=html.match(/<small>Worked example · Sample only<\/small><pre>([^<]+)<\/pre>/);
    assert(sample,slug);
    return sample[1];
  }
  const example=guideSample('invoice-to-json','check');
  checkInput(example,true);
  assert(el('#score').textContent.includes('4 / 5'));
  assert.equal(el('#fields').children[4].children[1].className,'miss');
  checkInput(example+'\nCurrency: USD',true);
  assert(el('#score').textContent.includes('5 / 5'));
  assert(el('#fields').children.every(row=>row.children[1].className==='hit'));
  area.value=guideSample('duplicate-invoices','batch');check.onclick();
  const guideReport=result.textContent.split('\n');
  assert.equal(guideReport.length,3);
  assert(guideReport.every(line=>line.includes('5/5')));
  assert(!guideReport[0].includes(run('labels[20]'))&&!guideReport[1].includes(run('labels[20]')));
  assert(guideReport[2].includes(run('labels[20]')+' #1'));
  assert(!result.textContent.includes('AN-0001')&&!result.textContent.includes('Example Works'));
  clear.onclick();
  const prefix='Invoice: AN-0001\nNote: ';
  for(const body of [prefix.padEnd(20000,'a'),(prefix+'界'.repeat(8384)).padEnd(16000,'a'),
                     prefix.padEnd(19999,'a')+'😀',prefix.padEnd(19999,'a')+'ﬃ']){
    checkInput(body,true);
    checkInput(body+'a',false);
  }
  // Do not concatenate digits separated by currency markers or infer
  // a currency from a symbol. The original amount string stays unchanged.
  for(const [total,currency,amountFound,currencyFound] of [
    ['1250.00','USD',true,true],['1250.00 USD','',true,true],
    ['USD $1,250.00','',true,true],['€1250,00','EUR',true,true],
    ['¥1250','CNY',true,true],['$1250','',true,false],
    ['12$50','USD',false,true],['12 USD 50','USD',false,true],
    ['12 USD USD','USD',false,true],['$12$','USD',false,true],
    ['€1250 USD','',true,false],['£1250','EUR',true,false],
    ['1250 XYZ','',false,false]
  ]){
    const body='Invoice: AN-0001\nIssuer: Example Co.\nDate: 2027-01-02\nTotal: '+total+
      (currency?'\nCurrency: '+currency:'');
    checkInput(body,true);
    const rows=el('#fields').children;
    assert.equal(rows[3].children[1].className,amountFound?'hit':'miss',lang+' '+total);
    assert.equal(rows[4].children[1].className,currencyFound?'hit':'miss',lang+' '+total);
  }
  const batchBody='Invoice: AN-0001\nIssuer: Example Co.\nDate: 2027-01-02\nCurrency: USD\nTotal: ';
  area.value=batchBody+'12$50\n---\n'+batchBody+'€1250.00';
  check.onclick();
  const lines=result.textContent.split('\n');
  assert.equal(lines.length,2);
  assert(lines[0].includes('4/5') && lines[0].includes(JSON.parse(el('#check').dataset.copy)[13]));
  assert(lines[1].includes('4/5') && lines[1].includes(JSON.parse(el('#check').dataset.copy)[14]));
  assert(!result.textContent.includes('12$50')&&!result.textContent.includes('€1250.00'));
  clear.onclick();assert.equal(result.textContent,'');assert.equal(area.value,'');
  console.log(lang,'passed');
}
