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
 p.goto('http://localhost:8765/otaru?from=shanghai&preset=funami_sign&lang=zh&tod=day&still=1&scene=vista',wait_until='domcontentloaded')
 p.wait_for_function("otaruViewer.ready&&!otaruViewer.isTransitioning()",timeout=60000)
 p.evaluate("window.w=otaruViewer;window.f=w.funami;void 0")
 p.add_style_tag(content="#btn-restore-ui{display:none!important}")
 def grab(k):
  p.wait_for_timeout(420)
  p.screenshot(path=str(out/(k+'.jpg')),quality=95)
  assert p.evaluate("w.cameraSafe()")
 def click(s):p.locator(s).evaluate('(b)=>b.click()')
 p.evaluate("document.body.classList.add('ui-hidden')")
 grab("snow_sign")
 p.evaluate("""()=>{
 const cap=f.root.getObjectByName('Mirror snow');cap.geometry.computeBoundingSphere();
 const c=cap.geometry.boundingSphere.center;w.controls.target.copy(f.world(113,c.y-.43,c.z));
 w.camera.position.copy(f.world(103,f.level(103)+2.61,c.z+1.82));w.controls.target.lerp(w.camera.position,-3.65);let l=document.querySelector('#mm');l.value=150;l.oninput({target:l});w.camera.updateProjectionMatrix();
 }""")
 grab('snow_mirror')
 click('[data-mm="0"]')
 p.evaluate("w.camera.position.copy(f.world(161,f.level(165)+39,69));w.controls.target.copy(f.world(166,f.level(166),12));w.camera.fov=38;w.camera.updateProjectionMatrix()")
 grab('snow_side')
 p.evaluate("w.setPreset('funami_harbor',true)")
 grab("snow_harbor")
 p.evaluate("w.setPreset('funami_shops',true)")
 grab("snow_shops")
 p.evaluate("w.setPreset('otaru_ropeway',true);w.mood('night')")
 p.wait_for_timeout(1250)
 assert p.locator('#slope-fill').get_attribute('aria-pressed')=='false'
 grab('tengu_night')
 click('#slope-fill')
 assert p.locator('#slope-fill').get_attribute('aria-pressed')=='true'
 grab('tengu_fill')
 p.evaluate("w.mood('blue')")
 grab('tengu_blue')
 p.evaluate("document.body.classList.remove('ui-hidden')")
 grab('tengu_ui')
 p.evaluate("document.body.classList.add('ui-hidden');w.mood('night')")
 for area in ['village','base','slope','top']:
  click('[data-ride='+area+']');p.wait_for_function('!w.isTransitioning()');grab('lights_'+area)
 click('#btn-reset')
 assert p.locator('#slope-fill').get_attribute('aria-pressed')=='false'
 p.evaluate("w.mood('day')")
 assert p.locator('#slope-fill').evaluate('b=>b.hidden')
 assert not errs
 b.close()
 print("winter shots OK")
