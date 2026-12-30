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
'accounts-payable':('Accounts payable','Catch invoice exceptions before posting','A duplicate supplier reference can create two bills for one delivery. Start with a pair of plain-text records, then compare the result to your ledger.',['Compare issuer and reference together. Different vendors can reuse an invoice number.','Separate tax, discount and freight before reconciling the stated total.','Route uncertain fields to a person. Never auto-post a demo result.'],'document_extract','invoice','Verify the arithmetic'),
'field-services':('Field services','Get comparable bids for a lift','A rated capacity alone cannot tell you whether a crane can safely reach the load. Give qualified suppliers the same site facts and request a documented plan.',['Include weight, pick and set radii, obstacles, ground conditions and service dates.','Request written confirmation of equipment, operator, permits, rigging and exclusions.','Compare mobilization, standby and cancellation charges before making a commitment.'],'rfq-brief','quotes','Compare delivered totals'),
'procurement':('Procurement','Compare like-for-like purchasing costs','A carton at $24 may cost more per part than a case at $80. Compare 12 units against 50 and include mandatory delivery fees.',['Confirm SKU, pack size, lead time, minimum order and warranty.','Divide delivered cost by usable units. Keep different currencies separate.','Ask for a dated quote and confirmation of stock before placing an order.'],'quote-comparison','unit-cost','Calculate unit cost'),
'developers':('Developers','Inspect a tool before delegating work','Build a read-only integration first. The local server accepts an offer ID for checkout review. It never needs invoice text or a wallet.',['Initialize MCP and check the advertised input schema.','Compare the proposed price with the amount due now. A null fee is unknown.','Reject stale or unexpected terms. A preview is never an authorization.'],'document_extract','usage','Estimate proposed pricing')}
nav='<header><a class="brand" href="index.html"><i>◈</i> AgentNet</a><nav><a href="index.html#directory">Services</a><a href="workspace.html">Workspace</a><a href="tools.html">Tools</a><a href="../explore/en/index.html#agent">MCP</a></nav><a class="action" href="../explore/en/index.html#checkout">Review demo ↗</a></header>'
footer='<footer><a href="languages.html">Languages</a><a href="trust.html">Privacy &amp; service terms</a><a href="../first-cent/index.html#guide">40 answers</a><a href="workspace.html#provider">Offer a service</a><a href="https://github.com/ValoremFoundation/agentnet">GitHub ↗</a></footer>'
def page(slug,title,desc,content,scripts=''):
    url=origin+('' if slug=='index' else slug+'.html')
    doc=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="form-action 'none'; connect-src 'none'; base-uri 'none'">
{'<meta name="robots" content="noindex">' if slug in ('languages','operation') else ''}
<title>{esc(title)} · AgentNet</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}"><link rel="stylesheet" href="market.css">{scripts}</head>
<body>{nav}<main>{content}</main>{footer}</body></html>'''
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
    terms=esc(reports[k]['acceptance']) if k in reports else 'No purchase or booking occurs. Check the source and review any missing information before relying on a result.'
    code=json.dumps(dict(name='agentnet.describe',arguments={'offer':k}),indent=2)
    related=['supplier_search','quote-comparison'] if k in ('document_extract','rfq-brief','supplier-shortlist') else ['rfq-brief','supplier-shortlist']
    page(k,title,desc,f'''<section class="hero"><div><small>{index[k][1]} / {k}</small><h1>{title}</h1><p>{desc}</p><h3>{fee(k)}</h3>
<a class="action" href="{target}">{cta} ↗</a> {second}</div><article><small>Worked example</small><pre>{esc(example)}</pre><p>{notes}</p></article></section>
<section class="grid two"><article><small>What to expect</small><h2>Before you proceed</h2><p>{terms}</p><p>No charge here. Confirm the scope, fee and delivery date separately for requested reports.</p><a href="trust.html">Read service terms →</a></article><article><small>Local MCP · tools/call params</small><pre>{esc(code)}</pre><a href="../explore/en/index.html#agent">Connect an agent →</a></article></section>
<h2>Related services</h2><section class="grid two">{''.join(map(card,related))}</section>''')
for slug,(aud,title,desc,steps,offer,calc,cta) in guides.items():
    page(slug,title,desc,f'''<section class="hero"><div><small>{aud}</small><h1>{title}</h1><p>{desc}</p><a class="action" href="../first-cent/index.html#tool-{calc}">{cta} ↗</a></div><article><small>Field guide</small><ol>{''.join('<li>'+s+'</li>' for s in steps)}</ol></article></section><section class="grid two">{card(offer)}<a class="card" href="workspace.html"><small>Private draft ↗</small><h3>Prepare the next step</h3><p>Set a budget, draft a message or review a sample receipt. No automatic dispatch.</p></a></section>''')
languages=''.join(f'<a lang="{lang}" href="../explore/{lang}/index.html#check">{name}</a>' for lang,name in [line.split('|')[:2] for line in (site/'explore/locales.txt').read_text(encoding='utf8').splitlines()])
page('index','Service marketplace','Check documents, source suppliers and inspect AgentNet operations by task.',f'''<section class="hero"><div><small>AgentNet / Service marketplace</small><h1>What do you need <em>done?</em></h1><p>Start with a document, a purchasing decision or a service you want to offer.</p><a class="action" href="../explore/en/index.html#check">Check an invoice ↗</a> <a class="plain" href="workspace.html#provider">Offer a service →</a></div>
<article class="ticket"><small>01 / Document extraction</small><h2>Invoice → JSON</h2><dl><dt>Check</dt><dd>5 fields</dd><dt>Proposed price</dt><dd>0.01 USDC</dd><dt>Due now</dt><dd>0 USDC</dd></dl><a href="../explore/en/index.html#checkout">Review demo checkout →</a></article></section>
<div class="languages">{languages}<a href="languages.html">More languages →</a></div>
<h2>Start with a task</h2><div class="grid">{''.join(map(card,pages))}<a class="card" href="tools.html"><small>Free tools ↗</small><h3>Plan a job</h3><p>Check quantities, spending limits, lead times and negotiation room.</p></a></div>
<h2>Choose your workflow</h2><div class="grid two">{''.join(f'<a class="card" href="{k}.html"><small>{v[0]} ↗</small><h3>{v[1]}</h3></a>' for k,v in guides.items())}</div>
<section id="directory"><h2>Operation directory</h2><p>Each entry opens a technical review. Planned operations cannot execute. Local tests and request drafts do not accept payment.</p>
<a href="../explore/en/index.html#catalog">Filter by task and status →</a>
{''.join('<details><summary>'+esc(group)+'</summary><div class="directory">'+''.join(f'<a href="operation.html?id={key}">{key.replace("_"," ").replace("-"," ")} · {status}</a>' for key,g,status in ops if g==group)+'</div></details>' for group in dict.fromkeys(g for _,g,_ in ops))}</section>''')
page('operation','Operation inspector','Inspect a catalog operation and prepare a local MCP request.','''<section id="operation"><small>Operation inspector</small><h1>Choose an operation</h1><a href="index.html#directory">Browse the directory →</a></section>''','<script defer src="../explore/catalog.js"></script><script defer src="operation.js"></script>')
page('trust','Privacy and service terms','How the local tools handle data, drafts and payment previews.','''<section><small>Public preview / Scope</small><h1>Know what leaves your device.</h1>
<p>Use sample or authorized, non-sensitive data. Local tools run in your browser. Visiting a page still requests site files from its host. External links and intake forms are separate services.</p></section>
<div class="grid two"><article><h3>Documents and drafts</h3><p>Document checks and mission drafts do not upload your text. A download saves a local file. A copied request enters your clipboard. Keep those copies private and delete them when finished. Browser extensions and shared devices may retain data.</p></article>
<article><h3>What a preview means</h3><p>Local checks can miss mistakes. Confirm totals, deadlines and supplier capacity with the source. No response time, inventory, accuracy or delivery guarantee is offered. Storefront drafts confer no verification.</p></article>
<article><h3>Price and consent</h3><p>Checkout reviews show a proposed price and zero due. No wallet, identity verification, automatic contact, booking or payment is enabled here. Request drafts require separate agreement on scope, cost, cancellation terms and timing.</p></article>
<article><h3>Recovery</h3><p>Demo receipts cannot be redeemed or refunded. If a separate order is interrupted, retain its order ID and reconcile settlement and delivery through the original provider before retrying. Never share wallet keys or a payment signature with support.</p></article></div>''')
for slug,title,desc in [('tools','Free planning tools','Check job quantities, timing, negotiation limits and cash flow.'),('workspace','Your workspace','Prepare a buyer mission, preview a provider listing or inspect a local demo receipt.')]:
    page(slug,title,desc,(root/(slug+'.template')).read_text(encoding='utf8'),'<script defer src="logic.js"></script><script defer src="'+slug+'.js"></script>')
drafts=[line.split('|') for line in (root/'languages.txt').read_text(encoding='utf8').splitlines()]
if len(drafts)!=14 or len({row[0] for row in drafts})!=14:
    raise ValueError('Unexpected draft locale set')
entries=''
for lang,name,note,cta in drafts:
    direction='rtl' if lang in ('ar','he') else 'ltr'
    entries+=f'<article lang="{lang}" dir="{direction}"><h3>{esc(name)}</h3><p>{esc(note)}</p><a hreflang="en" href="../explore/en/index.html#check">{esc(cta)} →</a></article>'
page('languages','Languages','Choose a localized invoice demo or review proposed translations.',f'''<section><small>Choose a language</small><h1>Check an invoice.</h1><p>Open the free checker in one of six languages. The technical directory uses English operation names.</p><div class="languages">{languages}</div></section>
<h2>Translation previews</h2><p>Draft 1 · Awaiting language review. Only these introductions are translated. All fourteen links below open the English tool.</p><div class="grid">{entries}</div>''')
