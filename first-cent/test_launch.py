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
    assert not errors,errors
    browser.close()
    print('Passed 5 tools × 4 widths, 40 answers, invalid inputs, recorded MCP review, one-click checkout and no HTTP')
