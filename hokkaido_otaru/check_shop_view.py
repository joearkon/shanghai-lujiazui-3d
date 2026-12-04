from pathlib import Path
from playwright.sync_api import sync_playwright
out=Path('qa_otaru/funami')
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',args=['--use-angle=d3d11'])
 p=b.new_page(viewport={'width':1440,'height':900})
 errs=[]
 def error(e):print(str(e)[:500]);errs.append(str(e))
 p.on('console',lambda m:error(m.text) if m.type=='error' else None)
 p.on('pageerror',error)
 p.goto('http://localhost:8765/otaru?from=shanghai&preset=funami_shops&detail=market&lang=zh&tod=night&motion=1&scene=bus',wait_until='domcontentloaded')
 p.wait_for_function("otaruViewer.ready&&!otaruViewer.isTransitioning()",timeout=60000)
 p.evaluate("window.w=otaruViewer;window.f=w.funami;void 0")
 p.add_style_tag(content="#btn-restore-ui{display:none!important}")
 def grab(k):
  p.wait_for_timeout(420)
  p.screenshot(path=str(out/(k+'.jpg')),quality=95)
  assert p.evaluate("w.cameraSafe()")
 def click(s):p.locator(s).evaluate("b=>b.click()")

 p.evaluate("document.body.classList.add('ui-hidden')")

 assert p.evaluate("w.state.preset==='funami_shops'&&w.controls.getDistance()<14")
 grab('shop_night')
 click('[data-tod="day"]')
 p.wait_for_timeout(950)
 grab('shop_day')
 click('[data-local="funami_marketwide"]')
 p.wait_for_function('!w.isTransitioning()')
 assert p.evaluate('w.controls.getDistance()>45')
 grab('shop_wide')
 click('[data-local="funami_shops"]')
 p.wait_for_function('!w.isTransitioning()')
 assert p.evaluate('w.controls.getDistance()<14')
 click('[data-tod="night"]')
 p.set_viewport_size({'width':980,'height':880})
 p.wait_for_timeout(900)
 grab('shop_narrow')
 assert not errs,errs
 b.close()
