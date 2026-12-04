from pathlib import Path
from playwright.sync_api import sync_playwright
out=Path('qa_otaru/funami')
out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',args=['--use-angle=d3d11'])
 p=b.new_page(viewport={'width':1440,'height':900})
 errs=[]
 def error(e):print(str(e)[:500]);errs.append(str(e))
 p.on('console',lambda m:error(m.text) if m.type=='error' else None)
 p.on('pageerror',error)
 p.goto('http://localhost:8765/otaru?from=shanghai&preset=funami_seven&lang=zh&tod=day&motion=1',wait_until='domcontentloaded')
 p.wait_for_function("otaruViewer.ready&&!otaruViewer.isTransitioning()",timeout=60000)
 p.evaluate("window.w=otaruViewer;window.f=w.funami;void 0")
 p.add_style_tag(content="#btn-restore-ui{display:none!important}")
 def grab(k):
  p.wait_for_timeout(420)
  p.screenshot(path=str(out/(k+'.jpg')),quality=95)
  assert p.evaluate("w.cameraSafe()")
 assert p.locator("[data-local=funami_seven]").is_visible()
 assert p.evaluate("""()=>{
   const leaf=f.root.getObjectByName('Seven sliding door');
   const gap=t=>{f.update(t);return leaf.position.length()};
   return gap(0)<.01&&gap(9)>.8&&gap(18)<.01&&gap(27)>.8&&gap(38)<.01;
 }""")
 grab('seven_ui')
 p.evaluate("document.body.classList.add('ui-hidden')")
 grab('seven_day')
 p.evaluate("w.mood('night')")
 grab('seven_night')
 p.evaluate("w.camera.position.copy(f.world(365,21.48,-60)); w.controls.target.copy(f.world(338,21.66,-71.62));w.camera.fov=29;w.camera.updateProjectionMatrix()")
 grab('seven_close')
 p.evaluate("w.mood('day')")
 grab('seven_front')
 assert not errs,errs[:1]
 b.close()
 print("7-Eleven OK")
