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
langs=[line.split('|') for line in (here/'locales.txt').read_text(encoding='utf8').splitlines()]
base='https://agentic.advalorem.io/explore/'
links=''.join(f'<link rel="alternate" hreflang="{t[0]}" href="{base}{t[0]}/">' for t in langs)
links+=f'<link rel="alternate" hreflang="x-default" href="{base}en/">'
for raw in langs:
    assert len(raw)==34
    t=list(map(escape,raw))
    lang=t[0]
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
    <title>{t[4]} · AgentNet</title><meta name="description" content="{t[3]}">
    <link rel="canonical" href="{base}{lang}/">{links}
    <link rel="stylesheet" href="../style.css"><script defer src="../catalog.js"></script><script defer src="../app.js"></script></head>
    <body><header><a href="../../"><b>◈</b> AgentNet</a><select aria-label="Language · {t[1]}">{selector}</select></header>
    <main><section class="hero"><small>ADVALOREM / AGENTNET</small><h1>{t[2]}</h1>
    <nav><a href="#buyer">{t[4]}</a><a href="#provider">{t[5]}</a><a href="#agent">{t[6]}</a></nav></section>
    <section id="buyer"><p>{t[3]}</p><div class="cards">{cards}</div></section>
    <section id="provider"><h2>{t[5]}</h2><p>{t[21]}</p><a class="cta" href="{offers['provider_url']}">{t[22]}</a></section>
    <section id="agent"><h2>{t[6]}</h2><p>{t[29]}</p><code>agentnet.discover → agentnet.describe → agentnet.price → agentnet.preview</code>
    <a class="cta" href="https://github.com/ValoremFoundation/agentnet/tree/main/pilots">GitHub · MCP</a></section>
    <details><summary>{t[23]} · {len(rows)}</summary><label>{t[24]}<input id="search" type="search"></label>
    <div id="results" data-status="{t[25]}|{t[26]}|{t[27]}" data-empty="{t[31]}"></div>
    <div class="row"><button id="prev">{t[33]}</button><output></output><button id="next">{t[32]}</button></div></details>
    <noscript><a href="{offers['buyer_url']}">{t[19]}</a><style>article button,details{{display:none}}</style></noscript></main><dialog><div class="row"><h2></h2><button id="close">{t[30]} ×</button></div>
    <form><label>{t[15]}<textarea required maxlength="500"></textarea></label>
    <label>{t[16]}<input required maxlength="120"></label><label>{t[17]}<input required maxlength="120"></label>
    <button type="submit">{t[18]}</button></form><output aria-live="polite" data-copied="{t[28]}"></output>
    <p>{t[20]}</p><a href="{offers['buyer_url']}" target="_blank" rel="noopener">{t[19]}</a></dialog></body></html>'''
    dest=here/lang
    dest.mkdir(exist_ok=True)
    (dest/'index.html').write_text(page,encoding='utf8')
