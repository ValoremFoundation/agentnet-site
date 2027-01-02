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
    assert page.locator('#translations details').count()==35
    assert page.locator('#answers details:visible').count()==40
    for lang,term in [('es','factura'),('pt','fatura'),('fr','facture'),('de','RECHNUNG'),('zh-Hans','发票')]:
        page.fill('#filter',term)
        assert page.is_visible('#answer-1-'+lang)
        page.click(f'#languages a[lang="{lang}"]')
        assert page.locator('#translations details:visible').count()==7
        assert page.locator('#answers details:visible').count()==0
        for n in (1,2,7,8,33,34,40):
            selector=f'#answer-{n}-{lang}'
            page.locator(selector+' summary').click()
            target='check' if n in (7,8,34) else 'checkout'
            expected='../docs/index.html' if n==33 else f'../explore/{lang}/index.html#{target}'
            assert page.get_attribute(selector+' a','href')==expected
        page.set_viewport_size({'width':320,'height':900})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.click(f'#answer-1-{lang} a')
        page.wait_for_selector('#terms')
        assert page.get_attribute('html','lang')==lang
        assert '0.00 USDC' in page.inner_text('#terms')
        assert page.is_disabled('#demo')
        page.goto((root/'index.html').as_uri()+'#answer-33-'+lang)
        page.wait_for_selector(f'#answer-33-{lang}[open]')
        page.fill('#filter','document_extract tools/list')
        assert page.is_visible('#answer-33-'+lang)
        page.goto((root/'index.html').as_uri()+'#answer-34-'+lang)
        page.wait_for_selector(f'#answer-34-{lang}[open]')
    # Search by the canonical ID and the buyer's word for invoice.
    for lang,term in [('en','invoice'),('es','factura'),('pt','fatura'),('fr','facture'),
                      ('de','Rechnung'),('zh-Hans','发票')]:
        selector='#answer-34'+('' if lang=='en' else '-'+lang)
        page.fill('#filter',term+' MCP document_extract')
        assert page.is_visible(selector)
        assert page.get_attribute(selector+' a','href')==f'../explore/{lang}/index.html#check'
    page.fill('#filter','remote MCP document_extract')
    assert page.is_visible('#answer-33')
    assert 'tools/list' in page.text_content('#answer-33 p')
    assert 'https://agentnet.advalorem.io/chatgpt/mcp' in page.text_content('#answer-33 p')
    assert page.get_attribute('#answer-33 a','href')=='../docs/index.html'
    for lang in ('es','pt','fr','de','zh-Hans'):
        assert 'tools/list' in page.text_content('#answer-33-'+lang+' p')
        assert page.get_attribute('#answer-33-'+lang+' a','href')=='../docs/index.html'
    page.fill('#filter','0,01 USDC')
    assert page.locator('#translations details:visible').count()==5
    # Both limits and currency ambiguity are disclosed in all six languages.
    page.fill('#filter','12$50')
    assert page.locator('#answers details:visible').count()==1
    assert page.locator('#translations details:visible').count()==5
    for lang in ('en','es','pt','fr','de','zh-Hans'):
        suffix='' if lang=='en' else '-'+lang
        seven=page.text_content('#answer-7'+suffix+' p')
        digits=seven.replace(',', '').replace(' ', '').replace('\u00a0', '')
        assert '20000' in digits and '32768' in digits and 'UTF-8' in seven
        eight='#answer-8'+suffix
        assert page.is_visible(eight) and '€1250 USD' in page.text_content(eight+' p')
        assert page.get_attribute(eight+' a','href')==f'../explore/{lang}/index.html#check'
    page.fill('#filter','demonstration recu')
    assert page.is_visible('#answer-40-fr')
    page.fill('#filter','unmatched-question-1234')
    assert 'No matches' in page.inner_text('#matches')
    page.click('#languages a[lang="en"]')
    assert page.locator('#answers details:visible').count()==40
    for w in [320,390,768,1440]:
        page.set_viewport_size({'width':w,'height':900})
        page.locator('#play details').evaluate('(el)=>el.open=true')
        for i,val in enumerate(['25.00 less','Totals match','2.4800','0.01 USDC','3/5']):
            page.locator('#choices button').nth(i).click()
            assert val in page.inner_text('#answer')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,i)
    # Each guide link must select the tool it describes, including on direct entry.
    start=(root/'index.html').as_uri()
    for n,slug in [(21,'quotes'),(22,'unit-cost'),(23,'quotes'),(24,'invoice'),
                   (25,'usage'),(26,'listing'),(30,'listing')]:
        link=page.locator(f'#answer-{n} a')
        assert link.get_attribute('href')=='#tool-'+slug
        page.click(f'#answer-{n} summary')
        link.click()
        page.wait_for_selector(f'#tool-{slug}[aria-pressed=true]')
    page.goto(start+'#tool-usage')
    page.reload()
    assert '0.01 USDC proposed · 0.00 due now'==page.inner_text('#answer')
    page.fill('#calc input','100')
    page.click('#calc button')
    assert '1.00 USDC proposed' in page.inner_text('#answer')
    page.click('#tool-invoice')
    page.click('#tool-usage')
    assert page.input_value('#calc input')=='100'
    page.click('#more')
    page.wait_for_selector('#terms')
    assert page.is_disabled('#demo') and '0.00 USDC' in page.inner_text('#terms')
    page.goto(start+'#tool-quotes')
    # Correct the named field in place, without losing the rest of the draft.
    for slug,idx,bad,fix,label,expected in [
        ('quotes',3,'-1','25','B · Delivery','25.00 less'),
        ('invoice',2,'641','20','Discount','Totals match'),
        ('unit-cost',1,'0','250','Usable units','2.4800'),
        ('usage',0,'2.5','3','Documents','0.03 USDC proposed · 0.00 due now')]:
        page.click('#tool-'+slug)
        field=page.locator('#calc input').nth(idx)
        field.fill(bad)
        page.click('#calc button')
        assert label in page.inner_text('#answer')
        assert field.get_attribute('aria-describedby')=='answer'
        assert field.get_attribute('aria-invalid')=='true' and field.evaluate('e=>e===document.activeElement')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        field.fill(fix)
        assert not page.inner_text('#answer') and not page.locator('#calc [aria-invalid]').count()
        page.click('#calc button')
        assert expected in page.inner_text('#answer')
    page.goto(start+'#tool-listing')
    page.set_viewport_size({'width':320,'height':900})
    assert page.is_hidden('#listing')
    page.click('#calc button')
    assert page.locator('#calc [aria-invalid=true]').count()==2
    assert page.locator('#calc input').nth(3).evaluate('e=>e===document.activeElement')
    values=['Rigging preview','Sample area','Per lift','Two days','PRIVATE_TEST_NOTE']
    for i,val in enumerate(values):
        page.locator('#calc input').nth(i).fill(val)
    page.click('#calc button')
    assert '5/5' in page.inner_text('#answer')
    page.click('#tool-usage')
    page.click('#tool-listing')
    assert page.is_hidden('#listing') and not page.input_value('#description')
    assert 'Draft restored' in page.inner_text('#answer')
    assert page.locator('#calc input').last.input_value()==values[4]
    assert values[4] not in page.inner_text('#answer')
    page.click('#calc button')
    assert page.is_visible('#listing')
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    # Stub the clipboard to exercise user consent and denial without actual OS writes.
    page.evaluate("""Object.defineProperty(navigator,'clipboard',{configurable:true,
        value:{writeText:async v=>{window.testCopy=v}}})""")
    page.click('#copyDraft')
    draft=page.evaluate('window.testCopy')
    assert all(x in draft for x in (values[0],values[2],values[3]))
    assert values[4] not in draft and values[1] not in draft
    assert page.url==start+'#tool-listing'
    page.evaluate("()=>{navigator.clipboard.writeText=async()=>{throw Error('denied')}}")
    page.click('#copyDraft')
    assert 'Text selected' in page.inner_text('#copyState')
    page.locator('#calc input').last.fill('')
    assert page.is_hidden('#listing') and not page.input_value('#description')
    page.click('#more')
    page.wait_for_selector('#store')
    page.fill('#store [name=business]','Synthetic test')
    page.fill('#store [name=area]',values[1])
    page.fill('#store [name=service]',draft)
    page.click('#store button')
    with page.expect_download() as downloaded:
        page.click('#saveStore')
    listing=json.loads(downloaded.value.path().read_bytes())
    assert listing['published'] is False and listing['mode']=='private_draft'
    assert listing['service']==draft and values[4] not in str(listing)
    page.goto(start+'#tool-usage')
    assert page.input_value('#calc input')=='1'
    page.goto(start)
    page.locator('#play details').evaluate('(el)=>el.open=true')
    replay=(root/'review.jsonl').read_text(encoding='utf8').encode()
    assert json.loads(replay.splitlines()[-1])==json.loads(page.input_value('#payload'))
    assert page.is_visible('#play details pre >> nth=0')
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.click('#inspect')
    assert json.loads(page.inner_text('#snapshot'))['checkout_enabled'] is False
    sample=page.input_value('#payload')
    # Formatting and member order do not change the call.
    reordered=json.dumps(dict(reversed(list(json.loads(sample).items()))),indent=2)
    page.fill('#payload',reordered)
    assert page.is_hidden('#snapshot')
    page.click('#inspect')
    assert page.is_visible('#snapshot') and page.get_attribute('#payload','aria-invalid')=='false'
    page.set_viewport_size({'width':320,'height':900})
    for invalid,hint in [
        ('{','JSON object'),
        ('{"pay":true}','tools/call'),
        (sample.replace('"id":2','"id":"2"'),'numeric id'),
        (sample.replace('agentnet.checkout','agentnet.purchase'),'agentnet.checkout'),
        (sample.replace('document_extract','other'),'document_extract'),
        (sample.replace('"id":2','"id":3,"id":2'),'duplicate keys'),
        (sample.replace('"offer":',r'"off\u0065r":"other","offer":'),'duplicate keys'),
        (sample.replace('"offer":','"offer":"other","offer":'),'duplicate keys'),
        (sample.replace('"offer":','"document":"PRIVATE_TEST_NOTE","offer":'),'only offer'),
    ]:
        page.fill('#payload',invalid)
        assert page.is_hidden('#snapshot') and not page.text_content('#verdict')
        assert page.get_attribute('#payload','aria-invalid') is None
        page.click('#inspect')
        assert page.is_hidden('#snapshot') and page.get_attribute('#payload','aria-invalid')=='true'
        assert hint in page.inner_text('#verdict') and 'PRIVATE_TEST_NOTE' not in page.inner_text('#verdict')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    with page.expect_download() as download:
        page.click('a[download="review.jsonl"]')
    assert download.value.path().read_bytes()==replay
    page.click('#reset')
    assert page.input_value('#payload')==sample and page.get_attribute('#payload','aria-invalid')=='false'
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
    print('Passed direct links, private storefront export, clipboard fallback, 5 tools × 4 widths, 40 answers, 35 translations, localized checkout and MCP links, invalid inputs, recorded MCP review, one-click checkout, freight broker and missing issuer, zero demo charges and no HTTP')
