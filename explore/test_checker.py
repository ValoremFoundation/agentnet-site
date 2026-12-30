"""Run alongside test_ui.py with Playwright Chromium."""
import json, os
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM'))
    page=b.new_page()
    page.set_default_timeout(4000)
    errors=[]
    outbound=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:outbound.append(r.url) if r.url.startswith('http') else None)
    for path in sorted(Path(__file__).parent.glob('*/index.html')):
        page.goto(path.resolve().as_uri())
        page.click('#sample')
        assert page.locator('.hit').count()==5,path
        page.click('#review')
        assert page.is_visible('#terms') and '0.01 USDC' in page.inner_text('.price')
        for width in (320,390,768,1440):
            page.set_viewport_size({'width':width,'height':940})
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), (path,width)
        page.click('#back')
        page.click('#clear')
        assert not page.is_visible('#download')
        page.click('#catalog summary')
        page.fill('#search','invoice')
        page.click('#results a[href="#checkout"]')
        assert page.is_visible('#document')
    page.goto((Path(__file__).parent/'en/index.html').resolve().as_uri())
    for value,n in [('Invoice: X01\nDate: 2025-02-29\nIssuer: Unknown\nTotal: 13 USD\nCurrency: EUR',2),
                    ('Total: 33\nTotal: 11',0),('Issuer: <img src=x onerror=alert(0)>',0),
                    ('',0),('界'*11000,0)]:
        page.fill('#document',value)
        page.click('#run')
        assert page.locator('.hit').count()==n
    assert page.inner_text('#error')
    page.set_input_files('#file',{'name':'order.txt','mimeType':'text/plain','buffer':b'Issuer: Confidential Name\nInvoice: INV-X'})
    page.wait_for_selector('#download')
    with page.expect_download() as event:
        page.click('#download')
    text=event.value.path().read_text()
    assert 'Confidential' not in text and 'INV-X' not in text and not json.loads(text)['charged']
    page.set_input_files('#file',{'name':'order.pdf','mimeType':'application/pdf','buffer':b'%PDF'})
    assert page.inner_text('#error') and not page.is_visible('#download')
    page.click('#catalog summary')
    page.select_option('#family',label='Information')
    assert 'Information' in page.inner_text('#results')
    assert not errors and not outbound,(errors,outbound)
    print('Six samples, 24 layouts, local report, invalid inputs and zero browser HTTP requests passed')
    b.close()
