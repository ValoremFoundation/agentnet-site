"""Local browser regression. Run with Playwright and Chromium."""
from pathlib import Path
import os, json
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parent
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
    p=browser.new_page()
    p.set_default_timeout(5000)
    failures=[]
    p.on('pageerror',lambda e:failures.append(str(e)))
    p.on('request',lambda r:failures.append(r.url) if r.url.startswith('http') else None)
    p.route('http*://**/*',lambda r:r.abort())
    for width in [390,768,1440]:
        p.set_viewport_size({'width':width,'height':844})
        for path in sorted(root.glob('*.html')):
            p.goto(path.as_uri())
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'), (width,path.name)
    p.goto((root/'operation.html').as_uri()+'?id=document_extract')
    assert json.loads(p.text_content('#operation pre'))['params']=={'name':'agentnet.describe','arguments':{'offer':'document_extract'}}
    p.goto((root/'operation.html').as_uri()+'?id=bogus')
    assert not p.locator('#operation pre').count()
    p.goto((root/'tools.html').as_uri())
    assert p.locator('#menu button').count()==5
    for b in p.locator('#menu button').all():
        b.click()
        assert p.inner_text('#answer')
        p.locator('#inputs input').first.fill('')
        assert not p.inner_text('#answer')
    p.goto((root/'workspace.html').as_uri())
    for form,fields,button in [('request',dict(need='Lift',area='TX',deadline='2099-01-01',budget='4242',price='4500'),'export'),
                               ('listing',dict(business='Example',service='Lift',area='TX',terms='By request',checked='2026-01-01',rights='Sample'),'save')]:
        for name,value in fields.items():
            p.fill(f'#{form} [name={name}]',value)
        p.click(f'#{form} button')
        assert p.is_visible('#'+button)
        assert '4242' not in p.inner_text('#message')
        with p.expect_download() as d:
            p.click('#'+button)
        content=d.value.path().read_text(encoding='utf8')
        if form=='listing':
            listing=json.loads(content)
            assert listing['published'] is False and listing['verified'] is False
        else:
            assert '4242' not in content and 'Lift' in content
        p.fill(f'#{form} [name=area]','NY')
        assert p.is_hidden('#'+button) and p.eval_on_selector('#'+button,'b=>b.onclick===null')
    p.set_input_files('#file',{'name':'paid.json','mimeType':'application/json','buffer':b'{"paid":true}'})
    p.wait_for_selector('#verdict:has-text("Choose a valid")')
    p.click('#reset')
    assert not p.locator('#list li').count()
    p.goto((root/'playground.html').as_uri()+'?offer=company_lookup')
    assert p.input_value('#offer')=='company_lookup',failures
    assert p.eval_on_selector('#method option:nth-child(3)','option=>option.disabled'),failures
    p.select_option('#offer','document_extract')
    p.select_option('#method','agentnet.checkout')
    assert json.loads(p.inner_text('#rpc'))['params']=={'name':'agentnet.checkout','arguments':{'offer':'document_extract'}}
    # The payment fields lab is a synthetic comparison, never authorization.
    sample=p.input_value('#mock')
    assert 'Authorization blocked' in p.inner_text('#decision')
    assert '/v1/document-extract' not in p.inner_text('#http')
    invalid=[
        '{}','null','[]','"text"','{"operation":"document_extract",}',
        sample.replace('"10000"','10000'),
        sample.replace('"10000"','"10001"'),
        sample.replace('"USDC"','"USD"'),
        sample.replace('"decimals": 6','"decimals": "6"'),
        sample.replace('"asset": "USDC"', '"asset": "USDC", "recipient": "unknown"'),
        sample.replace('"asset": "USDC"', '"asset": "STRK", "asset": "USDC"'),
        sample.replace('"asset": "USDC"', '"asset": "USDC", "asset": "USDC"'),
        sample.replace('"asset": "USDC"', r'"\u0061sset": "STRK", "asset": "USDC"'),
        sample.replace('"amount_atomic": "10000"', '"amount_atomic": "99999", "amount_atomic": "10000"'),
        sample.replace('"operation": "document_extract"', r'"operation": "unexpected:\\\"quoted", "operation": "document_extract"'),
    ]
    # Each duplicate test would pass a last-key-wins JSON comparison.
    for text in invalid[10:]:
        assert json.loads(text)==json.loads(sample)
    for text in invalid:
        p.fill('#mock',text)
        assert not p.inner_text('#decision')
        assert p.get_attribute('#mock','aria-invalid') is None
        p.click('#validate')
        assert p.inner_text('#decision').startswith('Reject'),text
        assert p.get_attribute('#mock','aria-invalid')=='true'
    # Exercise the guard even if a scripted edit bypasses maxlength.
    p.eval_on_selector('#mock', '(el, value) => {el.value=value; el.dispatchEvent(new Event("input", {bubbles:true}))}',sample+' '*501)
    p.click('#validate')
    assert 'exceeds 500 characters' in p.inner_text('#decision')
    # Escaped spelling of a single key is valid JSON, unlike duplicate aliases.
    p.fill('#mock',sample.replace('"asset"',r'"\u0061sset"'))
    p.click('#validate')
    assert 'Authorization blocked' in p.inner_text('#decision')
    assert p.get_attribute('#mock','aria-invalid')=='false'
    p.click('#restore')
    assert p.input_value('#mock')==sample
    assert 'Authorization blocked' in p.inner_text('#decision')
    p.goto((root/'orders.html').as_uri())
    for scenario,end,steps in [('ok','Sample delivered',2),('fail','Sample delivered',3),('refund','Refund simulated',4),('unknown','Sample delivered',3),('invalid','Ineligible',0),('decline','Declined',1)]:
        p.select_option('#scenario',scenario)
        p.click('#start')
        ref=p.inner_text('#ref')
        for _ in range(steps):
            p.locator('#actions button').first.click()
            assert p.inner_text('#ref')==ref
        assert p.inner_text('#state')==end
        if end=='Sample delivered':
            with p.expect_download() as download:
                p.click('#receipt')
            receipt=download.value.path().read_bytes()
            assert json.loads(receipt)['paid'] is False
        else:
            assert p.is_hidden('#receipt')
    assert p.locator('#orders button').count()==6
    p.click('#clear')
    assert not p.locator('#orders button').count()
    p.goto((root/'partners.html').as_uri())
    assert '$228.00' in p.inner_text('#net')
    for item in p.locator('#checks input').all():
        item.check()
    assert '5 / 5' in p.inner_text('#progress')
    p.fill('[name=limit]','320')
    p.fill('[name=expiry]','2099-01-01T12:00')
    p.click('#mandate button')
    assert '320' in p.inner_text('#policy')
    p.click('#revoke')
    assert '320' not in p.inner_text('#policy')
    p.goto((root/'workspace.html').as_uri())
    p.set_input_files('#file',{'name':'receipt.json','mimeType':'application/json','buffer':receipt})
    p.wait_for_selector('#verdict:has-text("Demo format recognized")')
    langs=list(root.glob('check-*.html'))
    assert len(langs)==20
    p.set_viewport_size({'width':390,'height':900})
    for lang in langs:
        p.goto(lang.as_uri())
        p.click('#sample')
        p.click('#review')
        assert '"paid": false' in p.inner_text('#output')
        p.locator('input').first.fill('')
        assert p.is_disabled('#review') and not p.inner_text('#output')
        p.click('#clear')
        assert p.locator('[hreflang]').count()==21
        p.fill('#query','')
        assert p.inner_text('#found')=='12 / 298'
        p.click('#expand')
        assert p.locator('#matches a').count()==24
        p.fill('#query','supplier_search')
        assert json.loads(p.inner_text('#example'))['params']['arguments']['offer']=='supplier_search'
        p.click('#calculate')
        assert 'USD' in p.inner_text('#comparison')
        for field in p.locator('#provider input').all():
            field.fill('Example')
        p.click('#preview')
        assert p.is_visible('#download')
        p.click('#restart')
        assert p.input_value('#query')=='document_extract'
        assert not p.inner_text('#comparison')
        assert not p.locator('#provider input').first.input_value()
        p.click('#discard')
        assert not p.inner_text('#listing') and p.is_hidden('#download')
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),lang.name
    p.goto((root/'workspace.html').as_uri())
    for i in range(1,6):
        p.fill('#listing textarea','')
        p.select_option('#template',index=i)
        p.click('#apply-template')
        assert p.input_value('#listing textarea')
    p.fill('#listing textarea','Preserve this')
    p.click('#apply-template')
    assert p.input_value('#listing textarea')=='Preserve this'
    # Follow the buyer's actual entry point rather than jumping straight to the checker.
    p.goto((root/'accounts-payable.html').as_uri())
    assert p.get_attribute('.hero .plain','href')=='../first-cent/index.html#tool-invoice'
    p.click('.hero .action')
    assert p.url==(root.parent/'explore/en/index.html').as_uri()+'#batch'
    batch=p.locator('#batch')
    assert batch.locator('textarea').is_visible()
    batch.get_by_role('button',name='Load example').click()
    batch.get_by_role('button',name='Check batch').click()
    rows=batch.locator('pre').inner_text().splitlines()
    assert len(rows)==3 and 'Possible duplicate #1' in rows[1]
    assert 'Possible duplicate' not in rows[0]+rows[2]
    batch.get_by_role('button',name='Clear',exact=True).click()
    assert not batch.locator('textarea').input_value() and not batch.locator('pre').text_content()
    p.set_viewport_size({'width':390,'height':844})
    for path in sorted(root.glob('guide-*.html')):
        p.goto(path.as_uri()+'#q-40')
        assert p.locator('#q-40[open]').count() and 'DEMO-' in p.inner_text('#q-40')
        assert p.locator('#langs a[href$="#q-40"]').count()==20
        assert p.locator('details').count()==40 and p.locator('[data-offer]').count()==23
        p.fill('input','document_extract')
        assert p.locator('[data-offer]:visible').count()==1
        assert p.locator('#product-document_extract a[href$="#invoice"]').is_visible()
        p.fill('input','no-such-product-999')
        assert p.locator('[data-offer]:visible, details:visible').count()==0
        p.click('button[type=reset]')
        assert p.locator('details:visible').count()==40
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),path.name
    assert not failures,failures
    browser.close()
print('PASS marketplace layouts, inspection, calculators, drafts and receipt rejection')
