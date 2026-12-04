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
 p.goto('http://localhost:8765/otaru?from=shanghai&preset=funami_sign&lang=zh&tod=day&motion=1&weather=heavy',wait_until='domcontentloaded')
 p.wait_for_function("otaruViewer.ready&&!otaruViewer.isTransitioning()",timeout=60000)
 p.evaluate("window.w=otaruViewer;window.f=w.funami;void 0")
 p.add_style_tag(content="#btn-restore-ui{display:none!important}")
 def grab(k):
  p.wait_for_timeout(420)
  p.screenshot(path=str(out/(k+'.jpg')),quality=95)
  assert p.evaluate("w.cameraSafe()")
 def click(s):p.locator(s).evaluate("b=>b.click()")
 assert p.evaluate("w.state.snow===148")
 grab('weather_ui')
 p.evaluate("document.body.classList.add('ui-hidden');window.wx=w.scene.getObjectByName('Winter snowfall');void 0")
 for m in ['light','heavy','storm']:
  click('[data-weather='+m+']')
  grab('snowfall_'+m)
  count=p.evaluate('w.getStats().snow')
  print(m,count)
  assert count==dict(light=2200,heavy=13035,storm=36000)[m]
 p.evaluate("w.mood('night')")
 grab('weather_night')
 click('#snow-wind')
 p.wait_for_timeout(250)
 assert p.evaluate("wx.material.uniforms.wAir.value===0")
 print('anchors',p.evaluate("""()=>{
 const a=f.root.getObjectByName('Wind cables').geometry.attributes.sway;
 for(let i=0;i<a.count;i+=105)if(Math.max(Math.abs(a.getW(i)),Math.abs(a.getW(i+100)))>1e-8)throw Error('Loose anchor');
 return a.count/105;}"""))
 click('#snow-wind')
 click('[data-weather=heavy]')
 p.evaluate("w.setPreset('funami_shops',true);w.mood('blue')")
 grab('weather_shops')
 p.evaluate("w.setPreset('funami_taxi',true);w.mood('day')")
 grab('weather_taxi')
 click('[data-weather=light]')
 p.evaluate("""window.sample=f.update; f.update=()=>sample(3.5); w.camera.position.copy(f.world(324,f.level(324)+2.61,2.6)); w.controls.target.copy(f.world(345,f.level(332)-1.25,-14));w.camera.fov=27; w.camera.updateProjectionMatrix()""")
 grab('walking_pair')
 p.evaluate("f.update=sample; w.setPreset('funami_sign',true);w.mood('blue')")
 p.evaluate("""()=>{w.setPreset("funami_seven",true);w.mood('day');let c=f.world(353,21.1,-60);let t=f.world(339,21.3,-68.45);w.camera.position.copy(c);w.controls.target.copy(t.lerp(c,-.57));w.camera.fov=23;w.camera.updateProjectionMatrix()}""")
 grab('seven_entry')
 p.evaluate("w.mood('blue')")
 grab('seven_entry_blue')
 click('#btn-reset')
 assert p.evaluate('w.state.wind && w.state.snow===100')
 assert not errs,errs[:1]
 b.close()