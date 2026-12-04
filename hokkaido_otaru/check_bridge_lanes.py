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
 p.goto('http://localhost:8765/otaru?from=shanghai&preset=funami_lane&lang=zh&tod=day&motion=1',wait_until='domcontentloaded')
 p.wait_for_function("otaruViewer.ready&&!otaruViewer.isTransitioning()",timeout=60000)
 p.evaluate("window.w=otaruViewer;window.f=w.funami;void 0")
 p.add_style_tag(content="#btn-restore-ui{display:none!important}")
 def grab(k):
  p.wait_for_timeout(420)
  p.screenshot(path=str(out/(k+'.jpg')),quality=95)
  assert p.evaluate("w.cameraSafe()")
 p.evaluate("document.body.classList.add('ui-hidden');w.mood('blue');window.orbit=(u,h,v,x,y,z,d)=>{w.camera.position.copy(f.world(u,h,v));w.controls.target.copy(f.world(x,y,z));w.camera.fov=d;w.camera.updateProjectionMatrix()};void 0")
 assert p.locator('[data-local=funami_lane]').get_attribute('aria-pressed')=='true'
 for mood in ['blue','day','night']:
  p.evaluate('k=>w.mood(k)',mood)
  grab('lane_'+mood)
 p.evaluate("document.body.classList.remove('ui-hidden')")
 grab("lane_ui")
 p.evaluate("document.body.classList.add('ui-hidden');w.mood('day');orbit(226,34.4,6.9,227,31,-39,45)")
 grab("lane_low")
 p.evaluate("orbit(229.3,35,-5,220,32,39,40)")
 grab("lane_south")
 assert not errs
 print('Bridge lanes OK')
 b.close()
