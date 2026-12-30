"""Browser acceptance on local generated pages. Zero external requests allowed."""
from pathlib import Path
import os, json
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM'))
    page=browser.new_page()
    page.set_default_timeout(3000)
    errors=[]
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda r: errors.append(r.url) if r.url.startswith('http') else None)
    pages=sorted(Path(__file__).resolve().parent.glob('*/index.html'))
    assert len(pages)==6
    for width in [390,1440]:
        page.set_viewport_size({'width':width,'height':900})
        for path in pages:
            page.goto(path.as_uri())
            page.click('#batch summary')
            page.locator('#batch button').first.click()
            page.locator('#batch button').nth(1).click()
            assert '#1' in page.inner_text('#batch pre').splitlines()[1]
            assert 'INV-' not in page.inner_text('#batch pre')
            page.click('.browse')
            page.locator('.filters select').nth(1).select_option('Local tests')
            assert page.locator('.entry').count()==2
            page.fill('#search','document_extract')
            page.click('.entry summary')
            req=json.loads(page.inner_text('.entry pre'))
            assert req['params']=={'name':'agentnet.describe','arguments':{'offer':'document_extract'}}
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            page.click('nav a[href="#provider"]')
            page.locator('.readiness input').first.check()
            assert page.inner_text('.readiness output')=='1 / 3'
            page.click('nav a[href="#agent"]')
            assert page.locator('.mcp-center details').count()==5
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    browser.close()
    assert not errors,errors
