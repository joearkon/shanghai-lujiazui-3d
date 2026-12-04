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
 p.goto('http://localhost:8765/otaru?from=shanghai&preset=funami_shops&lang=zh&tod=night&motion=1',wait_until='domcontentloaded')
 p.wait_for_function("otaruViewer.ready&&!otaruViewer.isTransitioning()",timeout=60000)
 p.evaluate("window.w=otaruViewer;window.f=w.funami;void 0")
 p.add_style_tag(content="#btn-restore-ui{display:none!important}")
 def grab(k):
  p.wait_for_timeout(420)
  p.screenshot(path=str(out/(k+'.jpg')),quality=95)
  assert p.evaluate("w.cameraSafe()")
 def click(s):p.locator(s).evaluate("b=>b.click()")

 def defaults():
  p.wait_for_function("w.getStats().snow===13035")
  assert p.evaluate("w.state.snow===148 && w.state.wind")
  for sel in ('[data-focal=near]','[data-weather=heavy]','#snow-wind'):
   assert p.locator(sel).get_attribute('aria-pressed')=='true'
  assert p.locator('#iris').input_value()=='50'
  assert p.locator('#irisValue').text_content()=='50%'
  assert p.locator('#ctrl-snow').input_value()=='148'
  assert p.evaluate("w.scene.getObjectByName('Winter snowfall').material.uniforms.wAir.value>0")
 defaults()
 p.evaluate("document.querySelector('#optics').open=true")
 grab('defaults_ui')
 p.evaluate("document.body.classList.add('ui-hidden')")
 grab('defaults_shop')
 p.evaluate("w.setPreset('funami_harbor',true)")
 defaults()
 grab('defaults_harbor')
 p.locator('#iris').evaluate("el=>{el.value=0;el.dispatchEvent(new Event('input'))}")
 click('[data-focal=all]')
 click('#snow-wind')
 click('[data-weather=light]')
 click('#btn-reset')
 defaults()
 p.goto('http://localhost:8765/otaru?from=shanghai&preset=funami_shops&focus=all&weather=light&wind=0&motion=1',wait_until='domcontentloaded')
 p.wait_for_function("window.otaruViewer?.ready&&!otaruViewer.isTransitioning()",timeout=60000)
 assert p.evaluate("!otaruViewer.state.wind && otaruViewer.state.snow===100")
 assert p.locator('#iris').is_disabled()
 assert p.locator('[data-focal=all]').get_attribute('aria-pressed')=='true'
 assert not errs,errs
 b.close()
 print('defaults, switch, reset, URL overrides OK')
