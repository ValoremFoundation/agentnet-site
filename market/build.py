"""Static editorial pages, derived from reviewed public inputs. No network."""
import json, re
from pathlib import Path
from html import escape as esc

root=Path(__file__).resolve().parent
site=root.parent
origin='https://agentic.advalorem.io/market/'
raw=(site/'explore/catalog.js').read_text(encoding='utf8')
ops=json.loads(raw.strip().removeprefix('const catalog=').removesuffix(';'))
index={k:(g,s) for k,g,s in ops}
offers=json.loads((site/'pilots/offers.json').read_text(encoding='utf8'))
docs=json.loads((site/'first-cent/snapshot.json').read_text(encoding='utf8'))
if (docs['checkout_enabled'] is not False or docs['planned_price']!={'asset':'USDC','amount_atomic':'10000','decimals':6,'basis':'per_document'}
    or docs['paid'] is not False or docs['due_now_atomic']!='0' or docs['payment_requirements'] is not None
    or offers['x402']['enabled'] is not False or offers['status']!='request_only'):
    raise ValueError('Reconcile the purchase contract before generating public copy')
reports={x['id']:x for x in offers['offers']}
if {k:v['usd_cents'] for k,v in reports.items()}!={'rfq-brief':900,'quote-comparison':4900,'supplier-shortlist':2900}:
    raise ValueError('Review changed report pricing')
pages={
'document_extract':('Check an invoice','Check five fields before importing invoice text into your accounting workflow.','Reference: INV-304\nDate: 2026-12-20\nIssuer: Example Works\nTotal: 245.00 USD','Expect reference, date, issuer, total and currency. Missing or repeated labels need review. Plain text only, up to 32 KiB. No PDF or image recognition.','Check invoice fields','check'),
'supplier_search':('Find a supplier','Compare public service descriptions and prepare a request for availability.','Mobile lift · Laredo, TX\n20 tons at 30 ft radius\nOperator required','Check that the crane is mobile and rated for the lift radius. A terminal address or overhead crane alone is insufficient. Listed businesses have not confirmed capacity.','Explore supplier examples','suppliers'),
'rfq-brief':('Prepare a quote request','Turn an equipment need into a brief that suppliers can price.','Two forklifts · 5,000 lb each\nThree days · Dock delivery\nBattery charging required','Ask for delivery, collection, operator requirements and damage terms separately. The free draft stays on your device.','Draft an RFQ','rfq'),
'supplier-shortlist':('Shortlist suppliers','Ask for a shortlist for one service and one area.','Steel fabrication · Newark, NJ\nCut and drill 12 plates\nMaterial certificate required','Ask each supplier to verify thickness tolerance and certificate coverage. A source link cannot establish stock or a commitment.','Review report scope','buyer'),
'quote-comparison':('Compare quotes','Look beyond the base fee and compare the delivered cost of a job.','A · $500 + $120 delivery\nB · $570 + $25 delivery','B totals $595 and A totals $620. B saves $25 if taxes, scope and timing match. Ask about missing charges before choosing.','Compare two quotes','buyer')}
if {k:s for k,(g,s) in index.items() if s!='Planned'}!={k:'Request only' if k in reports else 'Local tests' for k in pages}:
    raise ValueError('Review new scope or availability')
guides={
'accounts-payable':('Accounts payable','Catch invoice exceptions before posting','Compare 2–10 plain-text invoices in your browser for free. Choose Load example, then Check batch to see why the second record needs review.',['Check the issuer and invoice number together. Several invoices can share a purchase order number.','Separate tax, discount and freight before reconciling the stated total.','Route uncertain fields to a person. Never auto-post a demo result.'],'document_extract','invoice','Verify the arithmetic'),
'field-services':('Field services','Get comparable bids for a lift','A rated capacity alone cannot tell you whether a crane can safely reach the load. Give qualified suppliers the same site facts and request a documented plan.',['Include weight, pick and set radii, obstacles, ground conditions and service dates.','Request written confirmation of equipment, operator, permits, rigging and exclusions.','Compare mobilization, standby and cancellation charges before making a commitment.'],'rfq-brief','quotes','Compare delivered totals'),
'procurement':('Procurement','Compare like-for-like purchasing costs','A carton at $24 may cost more per part than a case at $80. Compare 12 units against 50 and include mandatory delivery fees.',['Confirm SKU, pack size, lead time, minimum order and warranty.','Divide delivered cost by usable units. Keep different currencies separate.','Ask for a dated quote and confirmation of stock before placing an order.'],'quote-comparison','unit-cost','Calculate unit cost'),
'developers':('Developers','Inspect a tool before delegating work','Build a read-only integration first. The local server accepts an offer ID for checkout review. It never needs invoice text or a wallet.',['Initialize MCP and check the advertised input schema.','Compare the proposed price with the amount due now. A null fee is unknown.','Reject stale or unexpected terms. A preview is never an authorization.'],'document_extract','usage','Estimate proposed pricing')}
nav='<header><a class="brand" href="index.html"><i>◈</i> AgentNet</a><nav aria-label="Marketplace"><a href="languages.html">Languages</a><a href="index.html#directory">Services</a><a href="workspace.html">Workspace</a><a href="tools.html">Tools</a><a href="playground.html">API &amp; MCP</a><a href="orders.html">Orders</a></nav><a class="action" href="../explore/en/index.html#checkout">Review demo ↗</a></header>'
footer='<footer><a href="network.html">Network</a><a href="partners.html">Providers</a><a href="languages.html">Languages</a><a href="trust.html">Privacy &amp; service terms</a><a href="../first-cent/index.html#guide">40 answers</a><a href="workspace.html#provider">Offer a service</a><a href="https://github.com/ValoremFoundation/agentnet">GitHub ↗</a></footer>'
def page(slug,title,desc,content,scripts=''):
    url=origin+('' if slug=='index' else slug+'.html')
    doc=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="form-action 'none'; connect-src 'none'; base-uri 'none'">
{'<meta name="robots" content="noindex">' if slug in ('languages','operation') else ''}
<title>{esc(title)} · AgentNet</title><meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)} · AgentNet"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}"><link rel="canonical" href="{url}"><link rel="stylesheet" href="market.css">{scripts}</head>
<body><a class="skip" href="#main">Skip to content</a>{nav}<main id="main">{content}</main>{footer}</body></html>'''
    (root/(slug+'.html')).write_text(doc,encoding='utf8')
def card(k):
    title,desc,*_=pages[k]
    return f'<a class="card" href="{k}.html"><small>{esc(index[k][1])} ↗</small><h3>{title}</h3><p>{desc}</p><b>{fee(k)}</b></a>'
def fee(k):
    if k in reports:return f'Proposed US${reports[k]["usd_cents"]//100} / report'
    return 'Free check · 0.01 USDC proposed' if k=='document_extract' else 'Free sample directory'
for k,(title,desc,example,notes,cta,anchor) in pages.items():
    target='../first-cent/index.html#tool-quotes' if k=='quote-comparison' else '../explore/en/index.html#'+anchor
    second='<a class="plain" href="../explore/en/index.html#buyer">Request options →</a>' if k in reports else ''
    if k=='document_extract':
        second='<a class="plain" href="studio.html">Inspect the local MCP schema →</a>'
        notes+=' The public catalog lists a price per request. This demo estimates one document per request. Confirm the billing unit, network, fees and receipt terms before paying.'
    terms=esc(reports[k]['acceptance']) if k in reports else 'No purchase or booking occurs. Check the source and review any missing information before relying on a result.'
    code=json.dumps(dict(name='agentnet.describe',arguments={'offer':k}),indent=2)
    related=['supplier_search','quote-comparison'] if k in ('document_extract','rfq-brief','supplier-shortlist') else ['rfq-brief','supplier-shortlist']
    page(k,title,desc,f'''<section class="hero"><div><small>{index[k][1]} / {k}</small><h1>{title}</h1><p>{desc}</p><h3>{fee(k)}</h3>
<a class="action" href="{target}">{cta} ↗</a> {second}</div><article><small>Worked example</small><pre>{esc(example)}</pre><p>{notes}</p></article></section>
<section class="grid two"><article><small>What to expect</small><h2>Before you proceed</h2><p>{terms}</p><p>No charge here. Confirm the scope, fee and delivery date separately for requested reports.</p><a href="trust.html">Read service terms →</a></article><article><small>Local MCP · tools/call params</small><pre>{esc(code)}</pre><a href="../explore/en/index.html#agent">Connect an agent →</a></article></section>
<h2>Related services</h2><section class="grid two">{''.join(map(card,related))}</section>''')
for slug,(aud,title,desc,steps,offer,calc,cta) in guides.items():
    actions=f'<a class="action" href="../first-cent/index.html#tool-{calc}">{cta} ↗</a>'
    if slug=='accounts-payable':
        actions=('<a class="action" href="../explore/en/index.html#batch">Check for duplicates ↗</a> '
                 f'<a class="plain" href="../first-cent/index.html#tool-{calc}">{cta} →</a>')
    page(slug,title,desc,f'''<section class="hero"><div><small>{aud}</small><h1>{title}</h1><p>{desc}</p>{actions}</div><article><small>Field guide</small><ol>{''.join('<li>'+s+'</li>' for s in steps)}</ol></article></section><section class="grid two">{card(offer)}<a class="card" href="workspace.html"><small>Private draft ↗</small><h3>Prepare the next step</h3><p>Set a budget, draft a message or review a sample receipt. No automatic dispatch.</p></a></section>''')
languages=''.join(f'<a lang="{lang}" href="../explore/{lang}/index.html#check">{name}</a>' for lang,name in [line.split('|')[:2] for line in (site/'explore/locales.txt').read_text(encoding='utf8').splitlines()])
page('trust','Privacy and service terms','How the local tools handle data, drafts and payment previews.','''<section><small>Public preview / Scope</small><h1>Know what leaves your device.</h1>
<p>Use sample or authorized, non-sensitive data. Local tools run in your browser. Visiting a page still requests site files from its host. External links and intake forms are separate services.</p></section>
<div class="grid two"><article><h3>Documents and drafts</h3><p>Document checks and mission drafts do not upload your text. A download saves a local file. A copied request enters your clipboard. Keep those copies private and delete them when finished. Browser extensions and shared devices may retain data.</p></article>
<article><h3>What a preview means</h3><p>Local checks can miss mistakes. Confirm totals, deadlines and supplier capacity with the source. No response time, inventory, accuracy or delivery guarantee is offered. Storefront drafts confer no verification.</p></article>
<article><h3>Price and consent</h3><p>Checkout reviews show a proposed price and zero due. No wallet, identity verification, automatic contact, booking or payment is enabled here. Request drafts require separate agreement on scope, cost, cancellation terms and timing.</p></article>
<article><h3>Recovery</h3><p>Demo receipts cannot be redeemed or refunded. If a separate order is interrupted, retain its order ID and reconcile settlement and delivery through the original provider before retrying. Never share wallet keys or a payment signature with support.</p></article></div>''')
for slug,title,desc in [('tools','Free planning tools','Check job quantities, timing, negotiation limits and cash flow.'),('workspace','Your workspace','Prepare a buyer mission, preview a provider listing or inspect a local demo receipt.')]:
    page(slug,title,desc,(root/(slug+'.template')).read_text(encoding='utf8'),'<script defer src="logic.js"></script><script defer src="'+slug+'.js"></script>')
def records(file,n):
    result={}
    for row in (root/file).read_text(encoding='utf8').splitlines():
        values=row.split('|')
        if len(values)!=n or values[0] in result or not all(values):
            raise ValueError(file+': invalid row '+row[:40])
        result[values[0]]=values[1:]
    return result

examples=records('examples.txt',2)
families=records('families.txt',4)
planned=records('products.txt',7)
assert set(examples)==set(index) and len(index)==298
assert set(families)=={g for _,g,_ in ops}
assert len(planned)==18 and all(index[k][1]=='Planned' for k in planned)
cards=[]
for key,(title,description,case,inputs,outputs,guard) in planned.items():
    group,status=index[key]
    action='workspace.html#mission' if key!='transaction_facilitation' else 'workspace.html#history'
    page(key,title,description,f'''<section class="hero"><div><small>Planned / {esc(group)}</small><h1>{esc(title)}</h1><p>{esc(description)}</p>
<a class="action" href="operation.html?id={key}">Inspect MCP description ↗</a></div>
<article class="ticket"><small>Example use</small><h2>{esc(case)}</h2><p>{esc(guard)}</p><b>Unavailable for purchase · No published price</b></article></section>
<div class="grid two"><article><small>Proposed input</small><h3>What to prepare</h3><p>{esc(inputs)}</p><a href="{action}">Open private workspace →</a></article>
<article><small>Proposed result</small><h3>What to review</h3><p>{esc(outputs)}</p><a href="playground.html?offer={key}">Try local discovery →</a></article></div>
<section><a href="index.html#products">All 23 product briefs →</a></section>''')
    cards.append(f'<a class="card" href="{key}.html"><small>{esc(group)} / Planned</small><h3>{esc(title)}</h3><p>{esc(description)}</p></a>')
details=[]
for key,group,status in ops:
    goal,context,rule=families[group]
    label=key.replace('_',' ').replace('-',' ').capitalize()
    code=json.dumps(dict(jsonrpc='2.0',id=1,method='tools/call',params=dict(name='agentnet.describe',arguments=dict(offer=key))),indent=2)
    link=f'<a class="plain" href="{key}.html">Service brief →</a>' if key in pages or key in planned else ''
    details.append(f'''<article data-operation="{key}" id="item-{key}"><small>{esc(group)} / {status}</small><h2>{esc(label)}</h2>
<p>{esc(goal)}. Consider {esc(context)}.</p><h3>{esc(examples[key][0])}</h3><p>{esc(rule)}</p>
<details><summary>Inspect the local MCP request</summary><pre>{esc(code)}</pre></details>
<a class="action" href="playground.html?offer={key}">Inspect terms ↗</a> {link}</article>''')
page('operation','Operation inspector','Read examples, limits and local MCP requests for each capability.',
    '<section id="operation"><small>Local discovery only</small><h1>Operation guide</h1><p>No execution, contact or payment. Examples describe intended uses.</p><a href="index.html#directory">All operations →</a></section><section id="all">'+''.join(details)+'</section>','<script defer src="operation.js"></script>')

segments=records('segments.txt',10)
page('index','Service marketplace','Check documents, source suppliers and inspect AgentNet operations by task.',f'''<section class="hero"><div><small>AgentNet / Service marketplace</small><h1>What do you need <em>done?</em></h1><p>Start with a document, a purchasing decision or a service you want to offer.</p><a class="action" href="../explore/en/index.html#check">Check an invoice ↗</a> <a class="plain" href="workspace.html#provider">Offer a service →</a></div>
<article class="ticket"><small>01 / Document extraction</small><h2>Invoice → JSON</h2><dl><dt>Check</dt><dd>5 fields</dd><dt>Proposed price</dt><dd>0.01 USDC</dd><dt>Due now</dt><dd>0 USDC</dd></dl><a href="../explore/en/index.html#checkout">Review demo checkout →</a></article></section>
<div class="languages">{languages}<a href="languages.html">More languages →</a></div>
<div class="directory"><a href="playground.html">Inspect the API and MCP →</a><a href="orders.html">Order and recovery demo →</a><a href="network.html">Network statistics →</a><a href="partners.html">Provider launch guide →</a></div><h2>Start with a task</h2><div class="grid">{''.join(map(card,pages))}<a class="card" href="tools.html"><small>Free tools ↗</small><h3>Plan a job</h3><p>Check quantities, spending limits, lead times and negotiation room.</p></a></div>
<section id="products"><small>23 product briefs · 5 above and 18 planned</small><h2>Explore planned services</h2><div class="grid">{"".join(cards)}</div></section><h2>Quick starts</h2><div class="grid">{"".join(f'<a class="card" href="{key}.html"><small>{esc(data[1])}</small><h3>{esc(data[0])} ↗</h3><p>{esc(data[2])}</p></a>' for key,data in segments.items())}</div><h2>Choose your workflow</h2><div class="grid two">{''.join(f'<a class="card" href="{k}.html"><small>{v[0]} ↗</small><h3>{v[1]}</h3></a>' for k,v in guides.items())}</div>
<section id="directory"><h2>Operation directory</h2><p>Each entry opens a technical review. Planned operations cannot execute. Local tests and request drafts do not accept payment.</p>
<a href="../explore/en/index.html#catalog">Filter by task and status →</a>
{''.join('<details><summary>'+esc(group)+'</summary><div class="directory">'+''.join(f'<a href="operation.html?id={key}">{key.replace("_"," ").replace("-"," ")} · {status}</a>' for key,g,status in ops if g==group)+'</div></details>' for group in dict.fromkeys(g for _,g,_ in ops))}</section>''')
terms={k:'Proposed USD '+str(v['usd_cents']//100)+' per report' for k,v in reports.items()}
terms['document_extract']='Proposed 0.01 USDC per document'
for slug,title,desc,dep in [
 ('partners','Provider center','Prepare a listing, estimate contribution and set draft limits.','<script defer src="logic.js"></script>'),
 ('orders','Order recovery demo','Rehearse a checkout, delivery recovery and refund without moving money.',''),
 ('playground','Agent playground','Inspect read-only MCP requests and sample payment terms.','<script defer src="../explore/catalog.js"></script><script>const publicTerms='+json.dumps(terms)+'</script>')]:
    page(slug,title,desc,(root/(slug+'.template')).read_text(encoding='utf8'),dep+'<script defer src="'+slug+'.js"></script>')
commerce=json.loads((root/'commerce.json').read_text())
from datetime import date
from decimal import Decimal
stamp=date.fromisoformat(commerce['as_of'])
def metric(value,money=False):
    if value is None:return 'Unknown'
    if type(value)!=int or (not money and value<0):raise ValueError('Invalid aggregate')
    return f'USD {Decimal(value)/1000000:,.6f}' if money else f'{value:,}'
page('network','Network activity','Dated public catalog and commercial evidence.',f'''<section><small>Published evidence / Snapshot</small><h1>Network activity</h1><p>Service descriptions, published offers and completed purchases are different measures. This page reports a static preview and a dated commercial baseline, not live order telemetry.</p></section>
<div class="grid"><article><small>Roadmap operations</small><h2>{len(ops)}</h2><p>{len(families)} families · {len(planned)+len(pages)} priority products</p></article>
<article><small>This preview build</small><h2>Review only</h2><p>2 local tests · 3 request only · 293 planned. These are not live offer counts.</p><a href="https://agentnet.advalorem.io/catalog.json">Check current published offers →</a><p>A listed price is not proof of an executable checkout.</p><a href="../first-cent/index.html">Try the free document review →</a></article>
<article><small>Commercial data · {stamp}</small><h2>{metric(commerce['external_fulfilled'])} fulfilled</h2><p>Externally funded purchases in the reported baseline</p><b>{metric(commerce['verified_revenue_usd_micros'],True)}</b><p>Verified revenue in that report. Current conversion, revenue and contribution are unknown; this page does not measure visits, previews or purchases.</p></article></div>
<section><h2>How a purchase counts</h2><p>Only externally funded orders with confirmed settlement, delivery, receipt and reconciliation qualify. Samples, failed orders, self-payments and test networks are excluded. Refunds reduce recognized revenue.</p><a href="https://github.com/ValoremFoundation/agentnet/blob/main/catalog/commerce.json">View the latest source record →</a></section>''')
locales=records('locales.txt',14)
draftlangs=records('languages.txt',4)
assert set(locales)==set(draftlangs)|{'en','es','pt','fr','de','zh-Hans'} and len(locales)==20
guide_names=records('guides/names.txt',29)
choices=''.join(f'<a lang="{code}" href="check-{code}.html">{words[0]}</a>' for code,words in locales.items())
guide_choices=''.join(f'<a lang="{code}" href="guide-{code}.html">{words[0]} · {guide_names[code][0]}</a>' for code,words in locales.items())
page('languages','Languages','Explore the six localized journeys or test the 20-language invoice form.',
     f'<section><small>Choose a language</small><h1>Check an invoice.</h1><h2>Full explorer</h2><div class="languages">{languages}</div><h2>20 language previews</h2><p>Drafts for review. Check an invoice, compare two quotes, draft a listing and inspect a service. Technical identifiers stay in English.</p><div class="directory">{choices}</div><h2>Service guides and answers · Translation previews</h2><div class="directory">{guide_choices}</div></section>')
journeys=records('journeys.txt',22)
safety=records('review-copy.txt',8)
assert set(journeys)==set(locales)==set(safety)
local_template=(root/'locale_extra.template').read_text(encoding='utf8')
def local_views(code,error,clear):
    find,quotes,profile,dev,price,delivery,calculate,company,service,area,preview,draft,confirm,search,empty,demo,paid,no,download,more,sum_label=journeys[code]
    intro,privacy,recovery,files,expand,restart,language=safety[code]
    quote_fields=''.join(f'<article><small>{letter} · USD</small><label>{price}<input inputmode="decimal" maxlength="10" value="{p}"></label><label>{delivery}<input inputmode="decimal" maxlength="10" value="{d}"></label></article>' for letter,p,d in [('A',500,120),('B',570,25)])
    listing=''.join(f'<label>{label}<input autocomplete="off" dir="auto" maxlength="120"></label>' for label in (company,service,area,price))
    tabs=''.join(f'<a href="#{anchor}">{label}</a>' for anchor,label in [('invoice',locales[code][1]),('services',find),('quotes',quotes),('provider',profile),('developers',dev)])
    return tabs,local_template.format(**locals()),f'{demo} · {paid} — {no}'

for code,words in locales.items():
    name,title,*rest=words
    labels=rest[:5]
    sample,check,review,clear,error,desc=rest[5:]
    fields=''.join(f'<label>{label}<input type="{kind}" maxlength="100" autocomplete="off" spellcheck="false" dir="auto" placeholder="{hint}"></label>' for label,kind,hint in zip(labels,['text','date','text','text','text'],['INV-304','','Example Works','245.00','USD']))
    alts=''.join(f'<link rel="alternate" hreflang="{lang}" href="{origin}check-{lang}.html">' for lang in locales)+f'<link rel="alternate" hreflang="x-default" href="{origin}languages.html">'
    direction='rtl' if code in ('ar','he') else 'ltr'
    intro,privacy,recovery,files,expand,restart,language=safety[code]
    tabs,views,status=local_views(code,error,clear)
    tabs+=f'<a href="guide-{code}.html">{guide_names[code][0]}</a>'
    html=f'''<!doctype html><html lang="{code}" dir="{direction}"><head><meta charset="utf-8"><title>{title} · AgentNet</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><meta name="description" content="{desc}">
<link rel="canonical" href="{origin}check-{code}.html">{alts}<link rel="stylesheet" href="market.css"><script defer src="../explore/catalog.js"></script><script defer src="locale.js"></script></head>
<body><header><a class="brand" href="index.html">◈ AgentNet</a><a href="languages.html">◎ {name}</a></header>
<main id="main"><nav>{tabs}</nav><section id="invoice"><small lang="en">Translation preview · v3</small><h1>{title}</h1><p>{desc} · <bdi>0.01 USDC</bdi></p><details><summary>{intro}</summary><p>{privacy}</p><p>{files}</p></details></section>
<div class="grid two"><article><button id="sample">{sample}</button>{fields}<button id="check">{check}</button> <button id="clear">{clear}</button></article>
<article class="ticket"><p>{status}</p><h2><bdi>0 USDC</bdi></h2><output id="output" data-error="{error}" aria-live="polite" dir="auto"></output><button disabled id="review">{review}</button><p>{recovery}</p></article></div>
{views}<button id="restart">{restart}</button></main><footer>{choices}</footer></body></html>'''
    (root/f'check-{code}.html').write_text(html,encoding='utf8')
answers=(site/'first-cent/answers.txt').read_text(encoding='utf8').splitlines()
for slug,(title,audience,desc,problem,sample,tip,cta,link,n) in segments.items():
    question,answer=answers[int(n)-1].split('|')
    schema={'@context':'https://schema.org','@type':'WebPage','name':title,'description':desc,'url':origin+slug+'.html','inLanguage':'en','isAccessibleForFree':True,
            'breadcrumb':{'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Marketplace','item':origin},{'@type':'ListItem','position':2,'name':title,'item':origin+slug+'.html'}]}}
    section=f'''<section class="hero"><div><small>{esc(audience)} / Free guide</small><h1>{esc(title)}</h1><p>{esc(desc)}</p><a class="action" href="{esc(link)}">{esc(cta)} →</a></div>
    <article class="ticket"><small>Worked example · Sample only</small><pre>{esc(sample.replace('~',chr(10)))}</pre><p>{esc(problem)}</p></article></section>
    <section class="grid two"><article><h2>What to check next</h2><p>{esc(tip)}</p><a href="trust.html">How the preview handles data →</a></article>
    <article><h2>{esc(question)}</h2><p>{esc(answer)}</p><a href="../first-cent/index.html#answer-{n}">Read related answers →</a></article></section>'''
    page(slug,title,desc,section,'<script type="application/ld+json">'+json.dumps(schema).replace('<',r'\u003c')+'</script>')

# Noindex until individual language review. Preserve technical IDs across locales.
product_ids=json.loads((root/'guides/products.json').read_text(encoding='utf8'))
assert len(product_ids)==23 and set(product_ids)==set(pages)|set(planned)
assert set(guide_names)==set(locales)
for code,words in locales.items():
    guide,faq,soon,local,request,*titles=guide_names[code]
    status_labels={'Planned':soon,'Local tests':local,'Request only':request}
    source=site/'first-cent/answers.txt' if code=='en' else root/f'guides/{code}.txt'
    rows=records(source,2)
    assert len(rows)==40,code
    direction='rtl' if code in ('ar','he') else 'ltr'
    find,quotes,profile,dev=journeys[code][:4]
    links={'invoice':words[1],'services':find,'quotes':quotes,'provider':profile,'developers':dev}
    def back(anchor):
        return f'<a href="check-{code}.html#{anchor}">{esc(links[anchor])} ↗</a>'
    entries=[]
    for key,title in zip(product_ids,titles,strict=True):
        state=status_labels[index[key][1]]
        price='0.01 USDC' if key=='document_extract' else (f"USD {reports[key]['usd_cents']//100}" if key in reports else '')
        action={'document_extract':'invoice','supplier_search':'services','quote-comparison':'quotes'}.get(key)
        entries.append(f'''<article id="product-{key}" data-offer="{key}"><small>{esc(state)} <bdi>{price}</bdi></small>
<h3>{esc(title)}</h3><a href="{key}.html"><bdi dir="ltr">{key} ↗ EN</bdi></a><p>{back(action) if action else ''}</p></article>''')
    answers=[]
    for n,(q,(a,)) in enumerate(rows.items(),1):
        anchor=['invoice','invoice','services','services','quotes','provider','developers','developers'][(n-1)//5]
        answers.append(f'<details id="q-{n}"><summary>{n} · {esc(q)}</summary><p dir="auto">{esc(a)}</p>{back(anchor)} · <a href="#q-{n}">#{n}</a></details>')
    alts=''.join(f'<link rel="alternate" hreflang="{lang}" href="{origin}guide-{lang}.html">' for lang in locales)
    switch=''.join(f'<a lang="{lang}" href="guide-{lang}.html">{esc(w[0])}</a>' for lang,w in locales.items())
    html=f'''<!doctype html><html lang="{code}" dir="{direction}"><head><meta charset="utf-8"><title>{guide} · {faq} · AgentNet</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<link rel="canonical" href="{origin}guide-{code}.html">{alts}<link rel="alternate" hreflang="x-default" href="{origin}languages.html">
<link rel="stylesheet" href="market.css"><script defer src="guide.js"></script><style>main{{overflow-wrap:anywhere}}summary{{cursor:pointer;padding-block:1rem;font-weight:600}}details{{border-bottom:1px solid #7775;padding-bottom:.6rem}}[hidden]{{display:none!important}}:target{{outline:2px solid currentColor;outline-offset:3px;scroll-margin-top:6rem}}</style></head>
<body><header><a class="brand" href="index.html">◈ AgentNet</a><a href="#langs">◎ {words[0]}</a></header>
<main id="main"><nav>{back('invoice')}<a href="#faq">{faq} · 40</a><a href="#offers">{find} · 23</a></nav>
<section><small lang="en">Translation preview</small><h1>{guide}</h1><p>{journeys[code][15]} · <bdi>0 USDC</bdi> · {journeys[code][16]} — {journeys[code][17]}</p>
<form hidden role="search"><label>{faq} / {find}<input type="search" dir="auto" maxlength="100" placeholder="document_extract"></label><button type="reset">{words[10]}</button> <output aria-live="polite" data-empty="{journeys[code][14]}"></output></form></section>
<section id="faq"><h2>{faq}</h2>{''.join(answers)}</section>
<section id="offers"><h2>{find}</h2><p>{journeys[code][19]}</p><div class="grid">{''.join(entries)}</div></section>
<section id="langs"><h2>◎ {words[0]}</h2><div class="directory">{switch}</div></section></main></body></html>'''
    (root/f'guide-{code}.html').write_text(html,encoding='utf8')
