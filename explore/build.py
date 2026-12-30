"""Run with the path to the reviewed flagship checkout. No network needed."""
from pathlib import Path
from html import escape
import json, sys

here = Path(__file__).resolve().parent
repo = Path(sys.argv[1])
def read(path):
    return json.loads(path.read_text(encoding='utf8'))

rows = read(repo/'catalog/operations.json')['operations']
offers = read(repo/'pilots/offers.json')
site = read(here.parent/'pilots/offers.json')
assert offers['status']==site['status']=='request_only' and not offers['x402']['enabled'] and not site['x402']['enabled']
assert [r['id'] for r in offers['offers']]==['rfq-brief','supplier-shortlist','quote-comparison']
for a,b in zip(offers['offers'],site['offers'],strict=True):
    assert all(b[k]==v for k,v in a.items())
    assert any(r['id']==a['id'] and r['status']=='Request only' for r in rows)
assert len(set(r['id'] for r in rows))==len(rows)
compact = [[r['id'],r['family'],r['status']] for r in rows]
(here/'catalog.js').write_text('const catalog='+json.dumps(compact,ensure_ascii=True)+';\n',encoding='utf8')
contract=read(repo/'catalog/document-review.json')
if (contract['checkout_enabled'] is not False or contract['preview_charge'] != 0
    or contract['operation']!='document_extract' or contract['max_utf8_bytes']!=32768
    or contract['planned_price']!={'amount_atomic':'10000','decimals':6,'asset':'USDC','basis':'per_document'}
    or not any(r['id']=='document_extract' and r['status']=='Local tests' and not r['payable'] for r in rows)):
    raise ValueError('Review commercial release before enabling extraction')
checkout='0.01 USDC'
copy={r[0]:r for r in (line.split('|') for line in (here/'checker.txt').read_text(encoding='utf8').splitlines())}
checkout_copy={r[0]:r for r in (line.split('|') for line in (here/'checkout.txt').read_text(encoding='utf8').splitlines())}
sourcing={r[0]:r for r in (line.split('|') for line in (here/'sourcing.txt').read_text(encoding='utf8').splitlines())}
langs=[line.split('|') for line in (here/'locales.txt').read_text(encoding='utf8').splitlines()]
base='https://agentic.advalorem.io/explore/'
links=''.join(f'<link rel="alternate" hreflang="{t[0]}" href="{base}{t[0]}/">' for t in langs)
links+=f'<link rel="alternate" hreflang="x-default" href="{base}en/">'
for raw in langs:
    assert len(raw)==34
    t=list(map(escape,raw))
    lang=t[0]
    c=list(map(escape,copy[lang]))
    u=list(map(escape,sourcing[lang]))
    if len(u)!=31: raise ValueError(lang)
    d=list(map(escape,checkout_copy[lang]))
    if len(d)!=21: raise ValueError(lang)
    assert len(c)==33
    strings=escape(json.dumps(c,ensure_ascii=False))
    aliases=escape(json.dumps(contract['aliases'],ensure_ascii=False))
    families=''.join(f'<option>{escape(f)}</option>' for f in sorted(set(r['family'] for r in rows)))
    selector=''.join(f'<option value="{l[0]}" {"selected" if lang==l[0] else ""}>{l[1]}</option>' for l in langs)
    cards=''
    for i,r in enumerate(offers['offers']):
        j=7+2*i
        cards+=f'''<article><div class="row"><b>0{i+1}</b><span>{t[27]}</span></div>
        <h2>{t[j]}</h2><p>{t[j+1]}</p><small>{t[13]}</small>
        <strong>US${r["usd_cents"]/100:g}</strong>
        <button data-id="{r['id']}">{t[14]}</button></article>'''
    page=f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>{c[2]} · {t[4]} · AgentNet</title><meta name="description" content="{c[3]} {t[3]}">
    <link rel="canonical" href="{base}{lang}/">{links}
    <link rel="stylesheet" href="../style.css"><script defer src="../catalog.js"></script><script defer src="../app.js"></script><script defer src="../checker.js"></script><script defer src="../sourcing.js"></script></head>
    <body><header><a href="../../"><b>◈</b> AgentNet</a><a id="quick" href="#checkout">{d[1]} · {checkout}</a><select aria-label="Language · {t[1]}">{selector}</select></header>
    <main><section class="hero"><small>ADVALOREM / AGENTNET</small><h1>{t[2]}</h1>
    <nav><a href="#check">{c[1]}</a><a href="#rfq">{u[1]}</a><a href="#suppliers">{u[2]}</a><a href="#buyer">{t[4]}</a><a href="#provider">{t[5]}</a><a href="#agent">{t[6]}</a></nav></section>
    <section id="check" data-copy="{strings}" data-aliases="{aliases}">
    <div class="workspace"><div class="editor">
    <div class="row"><h2>{c[2]}</h2><small>01 / 02</small></div><p>{c[3]}</p>
    <div class="row"><button id="sample">{c[4]}</button><label class="file">{c[29]}<input type="file" accept=".txt,text/plain" id="file"></label>
    <button id="clear">{c[5]}</button></div>
    <textarea id="document" aria-label="{c[6]}" placeholder="{c[6]}" spellcheck="false" autocomplete="off" autocorrect="off" autocapitalize="off"></textarea>
    <div class="row"><span id="source">{c[28]}</span><small id="size">0 / 32 KiB</small></div>
    <p id="error" role="alert"></p><button class="primary" id="run">{c[7]}</button><p class="privacy">{c[8]}</p>
    </div><aside><div class="row"><h2>{c[9]}</h2><small>02 / 02</small></div>
    <div class="meter"><div id="fill"></div></div><div id="score" role="status"></div>
    <div id="fields"></div><p class="privacy">{c[24]}</p>
    <button id="download" hidden>{c[21]}</button>
    <div class="price"><div class="row"><strong>{checkout}</strong><small>{c[19]}</small></div>
    <p>{c[32]}</p><button id="review" aria-expanded="false" aria-controls="terms">{c[17]}</button>
    <div id="terms" hidden>
      <div class="row"><h3>{d[1]}</h3><span>{d[17]}</span></div>
      <div class="steps"><b>{d[18]}</b><b>{d[19]}</b><b>{d[20]}</b></div>
      <div class="bill"><div class="row">{c[18]}<em>{d[16]}</em></div>
      <div class="row">{d[2]}<strong>0.00 USDC</strong></div></div>
      <p>{c[20]}</p><p id="hint">{d[4]}</p>
      <div id="reviewStart" hidden>
        <button id="reviewSample" class="primary" aria-controls="delivery">{c[4]}</button>
        <button id="reviewInput" aria-controls="document">{c[25]}</button>
      </div>
      <button id="demo" class="primary" disabled>{d[3]}</button>
      <button id="back">{c[26]}</button>
    </div></div></aside></div>
    <section id="delivery" hidden aria-labelledby="resultTitle">
      <div class="row"><h2 id="resultTitle" tabindex="-1">{d[5]}</h2><small>{d[1]}</small></div>
      <div class="workspace"><div class="editor">
        <div id="values"></div>
        <details id="raw"><summary>{d[14]}</summary><pre></pre></details>
        <button id="save" class="primary">{d[6]}</button><p class="privacy">{d[15]}</p>
      </div><aside class="ticket"><div class="row"><h3>{d[7]}</h3><small>AgentNet</small></div>
        <dl><dt>{d[9]}</dt><dd id="demoId"></dd><dt>{d[10]}</dt><dd id="created"></dd></dl>
        <div class="row">{d[11]}<strong>0.00 USDC</strong></div>
        <p>{d[12]}</p><button id="receipt">{d[8]}</button>
      </aside></div><button id="again">{d[13]}</button>
    </section>
    </section>
    <section id="rfq" hidden>
      <div class="workspace"><div class="editor"><div class="row"><h2>{u[1]}</h2><button id="example">{u[24]}</button></div>
      <form id="request" autocomplete="off">
      <label>{u[3]}<textarea name="job" required maxlength="500"></textarea></label>
      <label>{u[4]}<input name="qty" required maxlength="80"></label>
      <label>{t[16]}<input name="area" required maxlength="120"></label>
      <div class="dates"><label>{t[17]}<input name="reply" required type="date"></label>
      <label>{u[5]}<input name="service" required type="date"></label></div>
      <label>{u[6]}<textarea name="notes" maxlength="500"></textarea></label>
      <button class="primary">{u[7]}</button></form></div>
      <aside><small>{u[28]}</small><h2>{u[9]}</h2>
      <p id="recipient"></p><button id="remove" hidden>{c[5]}</button><pre id="draft" aria-live="polite"></pre><p id="ask">{u[10]}</p>
      <button id="export" hidden>{u[8]}</button><p>{u[11]}</p>
      <a href="#suppliers">{u[2]}</a></aside></div></section>
    <section id="suppliers" hidden>
      <div class="row"><h2>{u[2]}</h2><a href="#provider">{t[5]}</a></div>
      <p>{u[13]}</p><label>{u[12]}<input type="search" id="find" maxlength="100"></label>
      <div id="directory" class="workspace"></div><p id="none" hidden>{t[31]}</p>
      <a href="#rfq">{u[1]}</a></section>
    <section id="buyer"><p>{t[3]}</p><div class="cards">{cards}</div></section>
    <section id="provider"><div class="workspace"><div class="editor">
      <h2>{u[18]}</h2><form id="store" autocomplete="off">
      <label>{u[19]}<input name="business" required maxlength="100"></label>
      <label>{u[20]}<input name="area" required maxlength="120"></label>
      <label>{u[21]}<textarea name="service" required maxlength="500"></textarea></label>
      <button class="primary">{u[22]}</button></form></div>
      <aside><small>{u[23]}</small><div id="profile" aria-live="polite"></div><button hidden id="saveStore">{u[8]} · JSON</button>
      <h2>{t[5]}</h2><p>{t[21]}</p><a class="cta" href="{offers['provider_url']}">{t[22]}</a></aside></div></section>
    <section id="agent"><h2>{t[6]}</h2><p>{t[29]}</p><code>agentnet.checkout({{"offer":"document_extract"}}) · {d[1]}</code>
    <a class="cta" href="https://github.com/ValoremFoundation/agentnet/tree/main/pilots">GitHub · MCP</a></section>
    <details id="catalog"><summary>{t[23]} · {len(rows)}</summary><label>{t[24]}<input id="search" type="search"></label>
    <select id="family" aria-label="{c[27]}"><option value="">{c[27]}</option>{families}</select>
    <div id="results" data-status="{t[25]}|{t[26]}|{t[27]}" data-empty="{t[31]}"></div>
    <div class="row"><button id="prev">{t[33]}</button><output></output><button id="next">{t[32]}</button></div></details>
    <div hidden id="labels" data-words="{escape(json.dumps(u,ensure_ascii=False))}"></div>
    <noscript><a href="{offers['buyer_url']}">{t[19]}</a><style>article button,details,#quick,#store,nav a[href="#rfq"],nav a[href="#suppliers"],#check,nav a[href="#check"]{{display:none}}</style></noscript></main><dialog><div class="row"><h2></h2><button id="close">{t[30]} ×</button></div>
    <form><label>{t[15]}<textarea required maxlength="500"></textarea></label>
    <label>{t[16]}<input required maxlength="120"></label><label>{t[17]}<input required maxlength="120"></label>
    <button type="submit">{t[18]}</button></form><output aria-live="polite" data-copied="{t[28]}"></output>
    <p>{t[20]}</p><a href="{offers['buyer_url']}" target="_blank" rel="noopener">{t[19]}</a></dialog></body></html>'''
    dest=here/lang
    dest.mkdir(exist_ok=True)
    (dest/'index.html').write_text(page,encoding='utf8')
