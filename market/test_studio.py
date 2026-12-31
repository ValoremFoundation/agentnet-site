import os
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
 for width in (360,820,1440):
  p=b.new_page(viewport=dict(width=width,height=900))
  errors=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.on('request',lambda r:errors.append(r.url) if not r.url.startswith('file:') else None)
  p.goto(Path(__file__).with_name('studio.html').resolve().as_uri())
  assert '10000' in p.inner_text('#detail'),errors
  p.fill('#q','')
  assert p.locator('#results button').count()==298
  assert p.locator('#tool option').count()==8
  p.fill('#biz','<img src=x> Sample')
  p.check('#visible');p.check('#booking');p.click('#preview')
  assert p.locator('img').count()==0 and 'Equipment repair' in p.inner_text('#summary')
  assert 'Installation' not in p.text_content('#exported')
  assert 'https://example.org/book' in p.text_content('#exported')
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  p.uncheck('#visible');p.click('#preview')
  assert 'Equipment repair' not in p.text_content('#exported')
  assert not errors,errors
  print(width,'PASS')
  p.close()
 b.close()
