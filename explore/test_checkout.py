"""Offline demo only. No payment infrastructure or live data."""
import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

def save(page,button):
    with page.expect_download() as event:
        page.click(button)
    return json.loads(event.value.path().read_text(encoding='utf8'))

def exercise(page):
    page.click('#review')
    assert page.is_disabled('#demo')
    page.click('#sample')
    page.click('#review')
    page.click('#demo')
    assert page.is_visible('#delivery')
    receipt=save(page,'#receipt')
    result=save(page,'#save')
    assert receipt['demo_id']==result['demo_id']==page.inner_text('#demoId')
    assert receipt['amount_atomic']=='0' and receipt['mode']=='local_demo'
    assert receipt['paid'] is False and receipt['settled'] is False
    assert receipt['payment_reference'] is None and 'fields' not in receipt
    assert result['fields']==dict(issuer='Example Co.',date='2026-12-29',reference='INV-2048',currency='USD',total='125.00')
    assert result['needs_review']==[]
    page.click('#demo')
    assert page.inner_text('#demoId')==receipt['demo_id']
    page.click('#raw summary')
    assert json.loads(page.text_content('#raw pre'))==result
    for width in (320,390,768,1440):
        page.set_viewport_size({'width':width,'height':940})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.fill('#document','Issuer: Test Private Co.\nTotal: 13\nTotal: 20\nDate: 2026-02-30')
    assert not page.is_visible('#delivery') and not page.text_content('#values')
    assert not page.text_content('#demoId') and not page.text_content('#raw pre')
    page.click('#run')
    page.click('#review')
    page.click('#demo')
    other=save(page,'#receipt')
    assert other['demo_id']!=receipt['demo_id'] and 'Private' not in json.dumps(other)
    partial=save(page,'#save')
    assert partial['fields']['total'] is None and partial['fields']['date'] is None
    assert len(partial['needs_review'])==4 and not partial['sample']
    page.click('#again')
    assert not page.input_value('#document') and not page.text_content('#raw pre')
    assert not page.text_content('#demoId') and page.is_disabled('#demo')

if __name__=='__main__':
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM'))
        page=browser.new_page()
        page.set_default_timeout(4000)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:errors.append(r.url) if r.url.startswith('http') else None)
        paths=sorted(Path(__file__).parent.glob('*/index.html'))
        assert len(paths)==6
        for path in paths:
            page.goto(path.resolve().as_uri())
            exercise(page)
        assert errors==[],errors
        browser.close()
        print('6 locales, 24 layouts, repeat demo, result/receipt, reset and no HTTP passed')
