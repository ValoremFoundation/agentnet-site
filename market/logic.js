'use strict';
const marketLogic=(()=>{
  function number(value,whole=false){
    const s=String(value).trim();
    if(!(whole?/^[0-9]{1,6}$/:/^[0-9]{1,7}(?:\.[0-9]{1,2})?$/).test(s))throw Error('Use nonnegative numbers. Money accepts up to two decimal places.');
    const [units,fraction='']=s.split('.');
    return whole?Number(units):Number(units)*100+Number(fraction.padEnd(2,'0'));
  }
  const dollars=c=>new Intl.NumberFormat('en-US',{style:'currency',currency:'USD'}).format(c/100);
  const count=s=>{const n=number(s,true);if(!n)throw Error('Enter a positive whole quantity.');return n};
  function compare(max,quote,extras){
    const budget=number(max),total=number(quote)+number(extras),gap=budget-total;
    if(!budget||!number(quote))throw Error('Enter a positive budget and quote.');
    return 'All-in total '+dollars(total)+'\n'+(gap<0?'Reduce by at least '+dollars(-gap):'Within budget by '+dollars(gap))+'\nHuman approval required.';
  }
  const tools=[
    ['Purchase order check',['Units','Unit price (USD)','Freight and tax (USD)','PO total (USD)'],['12','25.50','14','320'],([q,p,f,t])=>{
      const expected=count(q)*number(p)+number(f),delta=number(t)-expected;
      return 'Expected '+dollars(expected)+'\n'+(delta?'Stated minus expected '+dollars(delta):'Totals match');
    },'../explore/en/index.html#check','Check document fields'],
    ['Equipment requirement',['Equipment','Quantity','Location','Days','Operator or site constraints'],['Forklift','2','Dock A','3','Include delivery'],([name,q,place,days,notes])=>{
      if([name,place,notes].some(v=>!v.trim()))throw Error('Complete the site and equipment details.');
      return count(q)+' × '+name+' at '+place+' for '+count(days)+' days. '+notes+'\nPlease confirm capacity, availability, delivery, taxes and total price.';
    },'../explore/en/index.html#rfq','Open RFQ builder'],
    ['Negotiation limit',['Budget (USD)','Quote (USD)','Other fees (USD)'],['4000','3850','225'],v=>compare(...v),'workspace.html#mission','Draft a counteroffer'],
    ['Provider earnings',['Completed jobs','Gross per job (USD)','Variable cost per job (USD)','Total other fees and refunds (USD)'],['10','29','6','2'],([q,p,c,f])=>{
      const jobs=count(q),price=number(p),cost=number(c),fees=number(f);
      const gross=jobs*price,net=gross-jobs*cost-fees;
      // Round the modeled break-even unit price up to a whole cent.
      const floor=cost+Math.ceil(fees/jobs);
      const guidance=net<0?'Below modeled break-even. Review price and costs before drafting terms.':
        net===0?'No modeled contribution remains for fixed costs or taxes.':
        'Review fixed costs, taxes and unmodeled charges before choosing listing terms.';
      return 'Scenario only · not a payout or profit estimate\nGross '+dollars(gross)+'\nContribution '+dollars(net)+
        ' before fixed costs and taxes.\nBreak-even price per completed job '+dollars(floor)+' (entered costs only).\n'+guidance;
    },'workspace.html#provider','Prepare a private listing draft'],
    ['Processing cost comparison',['Monthly documents','Current price per document (USD)','Other monthly cost for proposed workflow (USD)'],['1000','0.04','3'],([q,p,f])=>{
      const n=count(q),old=n*number(p),next=n+number(f);
      return 'Hypothetical 1 USDC = 1 USD\nCurrent '+dollars(old)+'\nProposed '+dollars(next)+' including entered costs\nDifference (current − proposed) '+dollars(old-next)+'. Check output quality and actual fees separately.';
    },'document_extract.html','Review extraction scope']
  ];
  function receipt(x){
    if(!x||x.mode!=='local_demo'||x.operation!=='document_extract'||typeof x.demo_id!=='string'||!/^DEMO-[a-f0-9]{16}$/.test(x.demo_id)
      ||x.asset!=='USDC'||x.decimals!==6||x.amount_atomic!=='0'||x.paid!==false||x.settled!==false||x.payment_reference!==null
      ||typeof x.created_at!=='string'||!Number.isFinite(Date.parse(x.created_at)))throw Error('Only a zero-value AgentNet demo receipt is supported.');
    return {id:x.demo_id,time:new Date(x.created_at).toISOString()};
  }
  return {tools,receipt,compare};
})();
if(typeof module!=='undefined')module.exports=marketLogic;
