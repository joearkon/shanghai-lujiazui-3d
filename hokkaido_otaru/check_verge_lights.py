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
 p.goto('http://localhost:8765/otaru?from=shanghai&preset=otaru_ropeway&lang=zh&tod=night&motion=1&scene=village&verge=near',wait_until='domcontentloaded')
 p.wait_for_function("otaruViewer.ready&&!otaruViewer.isTransitioning()",timeout=60000)
 p.evaluate("window.w=otaruViewer;window.f=w.funami;void 0")
 p.add_style_tag(content="#btn-restore-ui{display:none!important}")
 def grab(k):
  p.wait_for_timeout(420)
  p.screenshot(path=str(out/(k+'.jpg')),quality=95)
  assert p.evaluate("w.cameraSafe()")
 def click(s):p.locator(s).evaluate("b=>b.click()")

 p.evaluate("document.body.classList.add('ui-hidden')")

 assert p.evaluate("w.ride.vergeLights.length>450 && w.scene.getObjectByName('Mogami roadside posts').count>1000")
 grab('verge_down')
 for k,c,t,F in [
 ('high',[-2137,312,2130],[-2021,172,2064],31),
 ('long',[-2180,337,2160],[-2010,175,2054],33),
 ('near',[-2048,180,2077],[-2027,174.1,2068],37),
 ('reverse',[-2016,176,2058],[-2041,179,2076],31),
 ('day',[-2052,181,2080],[-2024,179.2,2064],30)]:
  if k=='day':p.evaluate("w.mood('day')")
  p.evaluate("""([c,t,F])=>{w.camera.position.fromArray(c);w.controls.target.fromArray(t);w.camera.fov=F;w.camera.updateProjectionMatrix()}""",[c,t,F])
  grab('verge_'+k)
  print(k,p.evaluate('w.camera.position.toArray()'))
 assert not errs,errs
 b.close()
