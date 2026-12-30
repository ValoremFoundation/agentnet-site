"""Build static first-cent content. Run from any directory."""
import json
from html import escape
from pathlib import Path

root=Path(__file__).resolve().parent
source=json.loads((root/'snapshot.json').read_text())
if source['checkout_enabled'] is not False or source['due_now_atomic']!='0' or source['planned_price']['amount_atomic']!='10000' or source['payment_requirements'] is not None:
    raise ValueError('Reconcile changed commercial terms with the public experience')
groups=['First purchase','Document checks','Requests for quotes','Supplier search','Comparing costs','Selling a service','Agent integration','Payment and receipts']
links=['#play','../explore/en/index.html#check','../explore/en/index.html#rfq','../explore/en/index.html#suppliers','#tools','../explore/en/index.html#provider','#play','../explore/en/index.html#checkout']
rows=[r.split('|') for r in (root/'answers.txt').read_text(encoding='utf8').splitlines()]
if len(rows)!=40 or len(set(q for q,a in rows))!=40:
    raise ValueError('Expected 40 distinct questions')
blocks=[]
for i,group in enumerate(groups):
    items=[]
    for j,(q,a) in enumerate(rows[5*i:5*i+5]):
        key='answer-'+str(5*i+j+1)
        items.append(f'<details id="{key}"><summary>{escape(q)}</summary><p>{escape(a)}</p><a href="{links[i]}">Explore {group.lower()} →</a></details>')
    blocks.append(f'<section><h3>{group}</h3>{"".join(items)}</section>')
template=(root/'page.template').read_text(encoding='utf8')
(root/'index.html').write_text(template.replace('<!-- answers -->','\n'.join(blocks)).replace('<!-- snapshot -->',escape(json.dumps(source,indent=2))),encoding='utf8')
