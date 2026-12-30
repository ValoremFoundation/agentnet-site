from pathlib import Path
import json, os
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM'))
    page=browser.new_page()
    page.set_default_timeout(4000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:errors.append(r.url) if r.url.startswith('http') else None)
    page.goto((root/'index.html').as_uri())
    assert page.locator('#answers details').count()==40
    assert page.locator('#translations details').count()==25
    assert page.locator('#answers details:visible').count()==40
    for lang,term in [('es','factura'),('pt','fatura'),('fr','facture'),('de','RECHNUNG'),('zh-Hans','发票')]:
        page.fill('#filter',term)
        assert page.is_visible('#answer-1-'+lang)
        page.click(f'#languages a[lang="{lang}"]')
        assert page.locator('#translations details:visible').count()==5
        assert page.locator('#answers details:visible').count()==0
        for n in (1,2,7,34,40):
            selector=f'#answer-{n}-{lang}'
            page.locator(selector+' summary').click()
            target='check' if n==7 else 'checkout'
            assert page.get_attribute(selector+' a','href')==f'../explore/{lang}/index.html#{target}'
        page.set_viewport_size({'width':320,'height':900})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.click(f'#answer-1-{lang} a')
        page.wait_for_selector('#terms')
        assert page.get_attribute('html','lang')==lang
        assert '0.00 USDC' in page.inner_text('#terms')
        assert page.is_disabled('#demo')
        page.goto((root/'index.html').as_uri()+'#answer-34-'+lang)
        page.wait_for_selector(f'#answer-34-{lang}[open]')
    page.fill('#filter','0,01 USDC')
    assert page.locator('#translations details:visible').count()==5
    page.fill('#filter','demonstration recu')
    assert page.is_visible('#answer-40-fr')
    page.fill('#filter','unmatched-question-1234')
    assert 'No matches' in page.inner_text('#matches')
    page.click('#languages a[lang="en"]')
    assert page.locator('#answers details:visible').count()==40
    for w in [320,390,768,1440]:
        page.set_viewport_size({'width':w,'height':900})
        page.locator('#play details').evaluate('(el)=>el.open=true')
        for i,val in enumerate(['25.00 less','Totals match','2.4800','1.00 USDC','3/5']):
            page.locator('#choices button').nth(i).click()
            assert val in page.inner_text('#answer')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,i)
    replay=(root/'review.jsonl').read_text(encoding='utf8').encode()
    assert json.loads(replay.splitlines()[-1])==json.loads(page.input_value('#payload'))
    assert page.is_visible('#play details pre >> nth=0')
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.click('#inspect')
    assert json.loads(page.inner_text('#snapshot'))['checkout_enabled'] is False
    page.fill('#payload','{"pay":true}')
    page.click('#inspect')
    assert not page.is_visible('#snapshot')
    with page.expect_download() as download:
        page.click('a[download="review.jsonl"]')
    assert download.value.path().read_bytes()==replay
    page.click('#reset')
    assert page.is_visible('#snapshot')
    page.fill('#filter','invoice')
    assert 0<page.locator('#answers details:visible').count()<40
    page.locator('#choices button').first.click()
    page.locator('#calc input').first.fill('-1')
    page.click('#calc button')
    assert 'Check inputs' in page.inner_text('#answer')
    page.locator('#choices button').nth(2).click()
    page.locator('#calc input').last.fill('0')
    page.click('#calc button')
    assert 'Check inputs' in page.inner_text('#answer')
    page.click('a.cta')
    page.wait_for_selector('#terms')
    assert page.is_disabled('#demo')
    page.goto((root/'index.html').as_uri())
    page.click('#freight summary')
    page.set_viewport_size({'width':320,'height':920})
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    with page.expect_download() as download:
        page.click('#freight a[download]')
    body=download.value.path().read_bytes()
    assert body.decode().strip()==page.inner_text('#freight-input')
    page.click('#freight aside a')
    page.set_input_files('#file',{'name':'freight-example.txt','mimeType':'text/plain','buffer':body})
    page.wait_for_selector('#fields .hit')
    page.click('#review')
    for broker in (True,False):
        if not broker:
            page.fill('#document','\n'.join(line for line in body.decode().splitlines() if not line.startswith('Issuer:')))
            page.click('#run')
            if not page.is_visible('#terms'):
                page.click('#review')
        page.click('#demo')
        result=json.loads(page.text_content('#raw pre'))
        assert result['mode']=='local_demo'
        assert result['fields']=={'reference':'DEMO-FR-901','date':'2026-12-29',
            'issuer':'Example Freight Broker' if broker else None,'total':'620.00','currency':'USD'}
        assert result['needs_review']==([] if broker else ['issuer'])
        with page.expect_download() as demo:
            page.click('#receipt')
        receipt=json.loads(demo.value.path().read_bytes())
        assert receipt['paid'] is False and receipt['settled'] is False and receipt['amount_atomic']=='0'
    assert not errors,errors
    browser.close()
    print('Passed 5 tools × 4 widths, 40 answers, 25 translations, localized checkout links, invalid inputs, recorded MCP review, one-click checkout, freight broker and missing issuer, zero demo charges and no HTTP')
