"""Offline language coverage and commercial invariants for review copies."""
from pathlib import Path
import re,json
from html import escape
root=Path(__file__).resolve().parent
keys=json.loads((root/'guides/products.json').read_text())
labels=[line.split('|') for line in (root/'guides/names.txt').read_text().splitlines()]
languages={row[0] for row in labels}
assert len(languages)==20 and len(set(keys))==23
assert len(list(root.glob('guide-*.html')))==20
for code,guide,faq,planned,local,request,*names in labels:
    file=f'guide-{code}.html'
    s=(root/file).read_text()
    assert f'href="{file}"' in (root/f'check-{code}.html').read_text()
    assert f'href="{file}"' in (root/'languages.html').read_text()
    assert 'content="noindex"' in s and file not in (root.parent/'sitemap.xml').read_text()
    assert set(re.findall(r'hreflang="([^"]+)"',s))==languages|{'x-default'}
    assert ('dir="rtl"' in s)==(code in ('he','ar'))
    assert '0 USDC</bdi>' in s
    assert re.findall('data-offer="([^"]+)"',s)==keys
    for key,title in zip(keys,names,strict=True):
        content=s.split(f'data-offer="{key}">')[1].split('</article>')[0]
        price={'rfq-brief':'USD 9','quote-comparison':'USD 49','supplier-shortlist':'USD 29',
               'document_extract':'0.01 USDC'}.get(key,'')
        state=request if price.startswith('USD ') else local if key in ('document_extract','supplier_search') else planned
        assert f'<small>{escape(state)} <bdi>{price}</bdi></small>' in content
        assert f'<h3>{escape(title)}</h3>' in content and f'href="{key}.html"' in content
    answers=re.findall(r'<details id="q-(\d+)"><summary>.*?</summary><p dir="auto">(.+?)</p>',s)
    assert [int(n) for n,_ in answers]==list(range(1,41))
    assert len(set(a for n,a in answers))==40
    for n,term in [(7,'32'),(15,'9'),(31,'review_checkout.py --discover invoice'),(32,'document_extract'),(32,'agentnet.checkout'),(33,'next_offset'),(36,'10000'),(37,'checkout_enabled'),(40,'DEMO-')]:
        assert term in s.split(f'id="q-{n}"')[1].split("</details>")[0],(code,n,term)
    for path in re.findall(r'href="([^"]+)"',s):
        if path.startswith('https://'): continue
        name,_,anchor=path.partition('#')
        target=root/(name or file)
        assert target.is_file() and (not anchor or f'id="{anchor}"' in target.read_text()),(code,path)
print('PASS 20 review guides, 800 answers, 460 product entries, prices, availability, anchors and noindex')

# Public offer discovery is dynamic; the generated preview must not
# misrepresent its disabled checkout as a current runtime offer count.
network=(root/'network.html').read_text(encoding='utf8')
baseline=json.loads((root/'commerce.json').read_text(encoding='utf8'))
assert 'This preview build</small><h2>Review only</h2>' in network
assert 'These are not live offer counts.' in network
assert 'Public catalog state' not in network and '0 payable' not in network
assert 'href="https://agentnet.advalorem.io/catalog.json"' in network
assert 'A listed price is not proof of an executable checkout.' in network
assert 'href="../first-cent/index.html"' in network
assert 'Commercial data · '+baseline['as_of'] in network
assert 'Current conversion, revenue and contribution are unknown' in network
assert 'confirmed settlement, delivery, receipt and reconciliation' in network
print('PASS preview availability, current catalog link and dated commercial evidence')

# Even a positive aggregate is a dated report, not an order or proof of first cent.
from commerce_view import render_baseline
assert render_baseline(baseline) in network
assert escape(baseline['reference']) in network
assert 'Aggregate totals cannot establish a specific document_extract purchase.' in network
assert '0 USDC due in this preview' in network
positive=render_baseline({**baseline,'external_fulfilled':1,'verified_revenue_usd_micros':10000,
                          'reference':'Synthetic aggregate <not a receipt>'})
assert '1 fulfilled' in positive and 'USD 0.010000' in positive
assert 'Synthetic aggregate &lt;not a receipt&gt;' in positive
assert 'Current conversion, revenue and contribution are unknown' in positive
assert 'Aggregate totals cannot establish a specific document_extract purchase.' in positive
unknown=render_baseline({**baseline,'external_fulfilled':None,'verified_revenue_usd_micros':None})
assert 'Fulfilled count unknown' in unknown and 'Revenue unknown' in unknown
assert '0 fulfilled' not in unknown and 'USD 0.000000' not in unknown
# A negative recognized-revenue aggregate may represent refunds; preserve it.
assert 'USD -0.010000' in render_baseline({**baseline,'verified_revenue_usd_micros':-10000})
for mismatch in [{'coverage':'live'},{'as_of':'20261229'},{'external_fulfilled':True},
                 {'external_fulfilled':-1},{'verified_revenue_usd_micros':False},
                 {'verified_revenue_usd_micros':0.01},{'reference':''}]:
    try: render_baseline({**baseline,**mismatch})
    except ValueError: pass
    else: raise AssertionError(mismatch)
print('PASS commercial provenance, missing versus zero, positive aggregate and invalid evidence fixtures')
