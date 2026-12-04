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
 p.goto('http://localhost:8765/otaru?from=shanghai&preset=funami_marketwide&lang=zh&tod=night&motion=1&scene=bus',wait_until='domcontentloaded')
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
 grab('market54')
 assert p.evaluate('f.flora.closest>=.96&&f.flora.bare>=3&&f.visits.length>=3')
 street('market_close',[362,27,14],[339,21,31],34)
 click('[data-tod="day"]')
 p.wait_for_timeout(1500)
 street('market_day',[373,39,17],[338,20,41],38)
 click('[data-tod="night"]')
 p.wait_for_timeout(1500)
 street('market_window',[350,24.7,24.81],[336,20,30.6],34)
 print(p.evaluate('[f.flora,f.visits.length,f.level(338)]'))
 p.evaluate("w.setPreset('funami_sign',true)")
 street('lamp_detail',[140,54.8,-.4],[156,51.3,-2.9],18)
 for x,side in [(199,-1),(127,1)]:
  h=p.evaluate('x=>f.level(x)+6',x)
  p.evaluate("w.setPreset('funami_sign',true)")
  street('pole'+str(x),[x+side*20,h+2.6,-1.5],[x,h,(-.74 if x==199 else -2)+side*2.94],22)
 street('poles',[116,60,-.7],[185,43,-2],20)
 p.evaluate("w.setPreset('otaru_ropeway',true);window.b=w.ride.bus;void 0")
 for name,sec,c,t,F in [
  ('front',12,[20,6,10],[3,.9,0],40),
  ('tail',35,[-13,3.9,8],[-3,1,0],42),
  ('side',15,[19,17,-22],[5,0,0],39)]:
  p.evaluate("""([s,c,t,F])=>{w.ride.seekBus(s);w.setPreset('otaru_ropeway',true);
    let at=q=>b.coach.localToWorld(w.camera.position.clone().fromArray(q));
    w.camera.position.copy(at(c));w.controls.target.copy(at(t));w.camera.fov=F;w.camera.updateProjectionMatrix()}""",[sec,c,t,F])
  p.wait_for_timeout(950)
  grab('coach_'+name)
  assert p.evaluate('b.fx.power.value>.5')
  print(name,p.evaluate('[b.diag.t,b.fx.power.value]'))
 for preset,detail in [('funami_lane','bend'),('funami_baywide','pier')]:
  p.goto('http://localhost:8765/otaru?from=shanghai&lang=zh&tod=night&motion=1&preset='+preset+'&detail='+detail,wait_until='domcontentloaded')
  p.wait_for_function('window.otaruViewer?.ready&&!otaruViewer.isTransitioning()',timeout=90000)
  p.evaluate("window.w=otaruViewer;window.f=w.funami;document.body.classList.add('ui-hidden')")
  p.add_style_tag(content="#btn-restore-ui{display:none!important}")
  grab(detail+'54')
 assert not errs,errs
 b.close()
