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
 p.goto('http://localhost:8765/otaru?from=shanghai&preset=funami_sign&lang=zh&tod=day&motion=1&lens=1',wait_until='domcontentloaded')
 p.wait_for_function("otaruViewer.ready&&!otaruViewer.isTransitioning()",timeout=60000)
 p.evaluate("window.w=otaruViewer;window.f=w.funami;void 0")
 p.add_style_tag(content="#btn-restore-ui{display:none!important}")
 def grab(k):
  p.wait_for_timeout(420)
  p.screenshot(path=str(out/(k+'.jpg')),quality=95)
  assert p.evaluate("w.cameraSafe()")
 p.click('[data-focal=pick]')
 grab('lens_ui')
 p.evaluate("document.body.classList.add('ui-hidden')")
 p.mouse.click(400,591)
 p.wait_for_timeout(780)
 grab('lens_pick')
 def click(s):p.locator(s).evaluate('(b)=>b.click()')
 for mode in ['far','near','all']:
  click('[data-focal='+mode+']');grab('lens_'+mode)
 for n in [24,50,105]:
  click('[data-mm="'+str(n)+'"]');grab('zoom'+str(n))
 click('[data-mm="0"]')
 p.evaluate("w.setPreset('funami_ridge',true)")
 click('[data-focal=near]');grab('ridge_focus')
 click('[data-focal=all]')
 p.evaluate("w.setPreset('jr_yard',true);w.camera.position.copy(f.world(320,121,-23));w.controls.target.copy(f.world(347,27,214));w.camera.fov=27;w.camera.updateProjectionMatrix()")
 grab('outgrowth')
 p.evaluate("w.setPreset('funami_taxi',true);w.mood('night');window.update=f.update;window.i=0;f.update=()=>update(6+i++/60);void 0")
 p.wait_for_timeout(1400)
 grab('idle_cab');p.evaluate('i=1380');grab('headlights')
 p.evaluate("w.setPreset('funami_sign',true);w.mood('day');i=0")
 grab('trip')
 p.evaluate("w.mood('night');i=0");grab('trip_night')
 assert not errs
 b.close()
 print('photography OK')
