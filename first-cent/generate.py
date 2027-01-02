"""Build static first-cent content. Run from any directory."""
import json
from urllib.parse import quote
from html import escape
from pathlib import Path

root=Path(__file__).resolve().parent
source=json.loads((root/'snapshot.json').read_text())
expected_price={'asset':'USDC','amount_atomic':'10000','decimals':6,'basis':'per_document'}
if (source['id']!='document_extract' or source['mode']!='review_only'
    or source['due_now_atomic']!='0' or source['planned_price']!=expected_price
    or source['payment_requirements'] is not None
    or any(source[k] is not False for k in ('checkout_enabled','submitted','paid','accepts_documents_over_mcp'))):
    raise ValueError('Reconcile changed commercial terms with the public experience')
replay=(root/'review.jsonl').read_text(encoding='utf8')
init,ready,request=map(json.loads,replay.splitlines())
if (init!={'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2025-06-18',
          'capabilities':{},'clientInfo':{'name':'first-cent-review','version':'1'}}}
    or ready!={'jsonrpc':'2.0','method':'notifications/initialized'}
    or request!={'jsonrpc':'2.0','id':2,'method':'tools/call','params':{
          'name':'agentnet.checkout','arguments':{'offer':source['id']}}}):
    raise ValueError('Only the read-only checkout sequence belongs in this example')
groups=['First purchase','Document checks','Requests for quotes','Supplier search','Comparing costs','Selling a service','Agent integration','Payment and receipts']
links=['#play','../explore/en/index.html#check','../explore/en/index.html#rfq','../explore/en/index.html#suppliers','#tools','../explore/en/index.html#provider','#play','../explore/en/index.html#checkout']
rows=[r.split('|') for r in (root/'answers.txt').read_text(encoding='utf8').splitlines()]
if len(rows)!=40 or len(set(q for q,a in rows))!=40:
    raise ValueError('Expected 40 distinct questions')
tool_links={
    21:('quotes','Compare delivered quotes'),22:('unit-cost','Compare unit costs'),
    23:('quotes','Compare delivered quotes'),24:('invoice','Check invoice arithmetic'),
    25:('usage','Estimate document costs'),26:('listing','Review listing readiness'),
    30:('listing','Review listing readiness')
}
blocks=[]
for i,group in enumerate(groups):
    items=[]
    for j,(q,a) in enumerate(rows[5*i:5*i+5]):
        key='answer-'+str(5*i+j+1)
        target = links[i]
        label = 'Explore ' + group.lower()
        if i == 0:
            target = links[1] if j == 2 else links[-1]
            label = 'Check a document' if j == 2 else 'Review checkout'
        if 5*i+j+1 in tool_links:
            slug,label=tool_links[5*i+j+1]
            target='#tool-'+slug
        if key == 'answer-31':
            target = 'https://github.com/ValoremFoundation/agentnet/blob/8d7386ae30c641ce582e482d7a1ffd846170b4ac/docs/first-cent.md'
            label = 'Open the developer example'
        if key == 'answer-33':
            target,label='../docs/index.html','Read the MCP guide'
        if key == 'answer-34':
            target,label=links[1],'Check a document'
        items.append(f'<details id="{key}"><summary>{escape(q)}</summary><p>{escape(a)}</p><a href="{target}">{escape(label)} →</a></details>')
    guide=['document_extract','accounts-payable','rfq-brief','field-services','procurement','workspace','developers','trust'][i]
    blocks.append(f'<section><h3>{group}</h3>{"".join(items)}<a href="../market/{guide}.html">Related guide · {group} →</a></section>')
template=(root/'page.template').read_text(encoding='utf8')
languages,translations=[],[]
locales=['es','pt','fr','de','zh-Hans']
mcp_labels={'es':'Guía de MCP (en inglés)','pt':'Guia de MCP (em inglês)',
            'fr':'Guide MCP (en anglais)','de':'MCP-Leitfaden (Englisch)',
            'zh-Hans':'MCP 指南（英语）'}
sections=(root/'checkout-languages.txt').read_text(encoding='utf8').strip().split('\n\n')
for expected,section in zip(locales,sections,strict=True):
    header,*entries=section.splitlines()
    lang,title,check,review=header.split('|')
    pairs=[entry.split('|') for entry in entries]
    if lang!=expected or [n for n,q,a in pairs]!=['1','2','7','8','33','34','40']:
        raise ValueError('Unexpected checkout translation set')
    languages.append(f'<a href="#guide-{lang}" lang="{lang}">{escape(title)}</a>')
    items=[]
    for n,q,a in pairs:
        path,label=('check',check) if n in ('7','8','34') else ('checkout',review)
        target=f'../explore/{lang}/index.html#{path}'
        if n=='33':
            target,label='../docs/index.html',mcp_labels[lang]
        items.append(f'<details id="answer-{n}-{lang}"><summary>{escape(q)}</summary><p>{escape(a)}</p>'
                     f'<a href="{target}">{escape(label)} →</a></details>')
    translations.append(f'<section lang="{lang}" id="guide-{lang}"><h3>{escape(title)}</h3>{"".join(items)}</section>')
example=template.split('<pre id="freight-input">',1)[1].split('</pre>',1)[0]
template=template.replace('FREIGHT_TEXT',quote(example+'\n',safe=''))
template=template.replace('REPLAY_DATA',quote(replay,safe=''))
template=template.replace('<!-- languages -->',''.join(languages)).replace('<!-- translations -->','\n'.join(translations))
(root/'index.html').write_text(template.replace('<!-- call -->',escape(json.dumps(request,separators=(',',':')),quote=False)).replace('<!-- answers -->','\n'.join(blocks)).replace('<!-- snapshot -->',escape(json.dumps(source,indent=2))),encoding='utf8')
