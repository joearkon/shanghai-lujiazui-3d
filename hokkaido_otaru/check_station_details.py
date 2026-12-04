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
 p.goto('http://localhost:8765/otaru?from=shanghai&preset=funami_lane&lang=zh&tod=night&motion=1&scene=slope',wait_until='domcontentloaded')
 p.wait_for_function("otaruViewer.ready&&!otaruViewer.isTransitioning()",timeout=60000)
 p.evaluate("window.w=otaruViewer;window.f=w.funami;void 0")
 p.add_style_tag(content="#btn-restore-ui{display:none!important}")
 def grab(k):
  p.wait_for_timeout(420)
  p.screenshot(path=str(out/(k+'.jpg')),quality=95)
  assert p.evaluate("w.cameraSafe()")
 def click(s):p.locator(s).evaluate("b=>b.click()")

 p.evaluate("document.body.classList.add('ui-hidden')")
 grab('yards_main')
 print('yard props',p.evaluate('f.root.userData.yardProps'))
 print("visibility",p.evaluate("""()=>{
  const a=[-16,-8,0,8,16].map(d=>{f.update((73+d)*96/376);return f.cars[1].userData.coverage.value});
  if(Math.abs(a[1]-.5)>1e-5||a[2]>1e-6||Math.abs(a[3]-.5)>1e-5)throw Error(a);
  return a;}"""))
 for k,pos,tar,fov in [
 ('homes',[223,109,-11],[160,37,0],37),
 ('south',[185,106,-37],[263,27,46],41),
 ('bend',[226,113,25],[232,30,-112],39),
 ('back',[209,62,64],[171,34,18],39)]:
  p.evaluate("""([c,t,F])=>{w.camera.position.copy(f.world(...c));w.controls.target.copy(f.world(...t));w.camera.fov=F;w.camera.updateProjectionMatrix()}""",[pos,tar,fov])
  grab('yards_'+k)
 p.evaluate("w.setPreset('otaru_ropeway',true)")
 grab('slope_default')
 for i,st in enumerate(['top','base']):
  click('[data-ride='+st+']');p.wait_for_function('!w.isTransitioning()')
  for label,c,t,F in [('platform',[11,5,6],[-3.5,2.52,0],29),('drifts',[-2 if not i else -25,-1+i*2,25],[-13,-8.9+i*2,12.1],36)]:
   p.evaluate("""([i,c,t,F])=>{const st=w.ride.stations[i],W=q=>st.localToWorld(w.camera.position.clone().fromArray(q));w.camera.position.copy(W(c));w.controls.target.copy(W(t));w.camera.fov=F;w.camera.updateProjectionMatrix()}""",[i,c,t,F])
   grab(label+'_'+st)
 assert not errs,errs
 b.close()