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
 p.goto('http://localhost:8765/otaru?from=shanghai&preset=funami_shops&detail=gust&weather=storm&lang=zh&tod=blue&motion=1&scene=summit&join=1',wait_until='domcontentloaded')
 p.wait_for_function("otaruViewer.ready&&!otaruViewer.isTransitioning()",timeout=60000)
 p.evaluate("window.w=otaruViewer;window.f=w.funami;void 0")
 p.add_style_tag(content="#btn-restore-ui{display:none!important}")
 def grab(k):
  p.wait_for_timeout(420)
  p.screenshot(path=str(out/(k+'.jpg')),quality=95)
  assert p.evaluate("w.cameraSafe()")
 def click(s):p.locator(s).evaluate("b=>b.click()")

 p.evaluate("document.body.classList.add('ui-hidden')")

 def street(k,c,t,F):
  p.evaluate("""([c,t,F])=>{w.camera.position.copy(f.world(...c));w.controls.target.copy(f.world(...t));w.camera.fov=F;w.camera.updateProjectionMatrix()}""",[c,t,F])
  grab(k)
 p.evaluate("window.m=f.root.getObjectByName('Wind-lifted snow');void 0")
 grab("gust_cross")
 assert p.evaluate("m.visible&&m.count>0&&m.material.depthTest&&!m.material.depthWrite")
 click('#snow-wind')
 grab("wind_off")
 assert not p.evaluate('m.visible')
 click('#snow-wind')
 h=p.evaluate('f.level(357)')
 street('gust_low',[355,h+2.24,-19],[358,h+.47,3],37)
 click('[data-weather="light"]')
 click('[data-tod="day"]')
 p.evaluate("w.setPreset('otaru_ropeway',true)")
 grab('station_join')
 for key,c,t,F in [
   ('join_front',[8,6,26],[-18,-2,10],34),
   ('join_side',[3,16,13],[-19,-1,11],41),
   ('join_rear',[10,27,-46],[-19,2,-17],37)]:
  p.evaluate("""([c,t,F])=>{
    const st=w.ride.stations[0],at=q=>st.localToWorld(w.camera.position.clone().fromArray(q));
    w.camera.position.copy(at(c));w.controls.target.copy(at(t));w.camera.fov=F;w.camera.updateProjectionMatrix()
  }""",[c,t,F])
  grab(key)
 print('mist instances',p.evaluate('m.count'))
 assert not errs,errs
 b.close()
