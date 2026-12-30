from pathlib import Path
import os
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM'))
    page=b.new_page()
    page.set_default_timeout(4000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.route('https://**/*',lambda route:route.abort())
    root=Path(__file__).resolve().parent
    page.goto((root.parent/'index.html').as_uri())
    page.on('request',lambda r:errors.append(r.url) if r.url.startswith('http') else None)
    page.click('a[href="./explore/en/index.html#checkout"]')
    assert page.is_visible('#terms')
    for path in sorted(root.glob('*/index.html')):
        page.goto(path.as_uri()); page.reload()
        page.click('#quick')
        assert page.is_visible('#terms') and page.is_disabled('#demo')
        page.click('nav a[href="#suppliers"]')
        page.fill('#find','missing supplier')
        assert page.is_visible('#none')
        page.fill('#find','Laredo crane')
        assert page.locator('#directory article').count()==1
        page.click('#directory button')
        assert 'Suarez' in page.inner_text('#recipient')
        page.click('#example')
        page.click('nav a[href="#suppliers"]')
        page.fill('#find','Suarez')
        page.click('#directory button')
        page.click('#request button')
        with page.expect_download() as dl:
            page.click('#export')
        draft=dl.value.path().read_text(encoding='utf8')
        assert 'Suarez' in draft and '50 t' in draft
        page.fill('[name="qty"]','2')
        assert not page.is_visible('#export')
        page.fill('[name="reply"]','2099-12-31')
        page.click('#request button')
        assert not page.is_visible('#export')
        page.click('nav a[href="#provider"]')
        for node,val in zip(page.locator('#store input,#store textarea').all(),['<b>Example</b>','Laredo','Lift']):
            node.fill(val)
        page.click('#store button')
        assert '<b>Example</b>' in page.inner_text('#profile') and not page.locator('#profile b').count()
        with page.expect_download() as ds:
            page.click('#saveStore')
        import json
        assert json.loads(ds.value.path().read_text())['published'] is False
        for width in (320,390,768,1440):
            page.set_viewport_size({'width':width,'height':900})
            for area in ['rfq','suppliers','provider']:
                page.evaluate("area=>document.querySelector('nav a[href=\"#'+area+'\"]').click()",area)
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), (area,width,path)
    assert not errors,errors
    print('Six locales passed direct checkout, discovery, draft download, deadline, store preview and layout checks')
    b.close()
