from playwright.sync_api import sync_playwright
from pathlib import Path
import os
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM'))
    page=browser.new_page(); page.set_default_timeout(3000)
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    for w in [390,1440]:
        page.set_viewport_size({'width':w,'height':950})
        for path in sorted(Path(__file__).parent.glob('*/index.html')):
            page.goto(path.resolve().as_uri())
            assert page.locator('html').get_attribute('lang')==path.parent.name
            assert page.locator('[hreflang]').count()==7
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            page.click('nav a[href="#buyer"]')
            for b in page.locator('#buyer article button').all():
                b.click()
                for el,value in zip(page.locator('dialog form input,dialog form textarea').all(),['Crane','Laredo','Friday']):
                    el.fill(value)
                page.locator('dialog form button').click()
                assert b.get_attribute('data-id') in page.inner_text('dialog output')
                page.click('#close')
            for dest in ['provider','agent','buyer']:
                page.click(f'nav a[href="#{dest}"]')
                assert page.is_visible('#'+dest)
            page.click('#catalog summary')
            page.click('#next')
            assert '9–16 / 298' in page.inner_text('#catalog output')
            page.fill('#search','rfq-brief')
            assert page.locator('#results .row').count()==1
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert not errors, errors
    browser.close()
    print('12 layouts, 36 drafts, navigation and search passed')
