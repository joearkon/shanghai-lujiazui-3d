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
 p.goto('http://localhost:8765/otaru?from=shanghai&preset=jr_blocks&lang=zh&tod=night&motion=1&scene=bus',wait_until='domcontentloaded')
 p.wait_for_function("otaruViewer.ready&&!otaruViewer.isTransitioning()",timeout=60000)
 p.evaluate("window.w=otaruViewer;window.f=w.funami;void 0")
 p.add_style_tag(content="#btn-restore-ui{display:none!important}")
 def grab(k):
  p.wait_for_timeout(420)
  p.screenshot(path=str(out/(k+'.jpg')),quality=95)
  assert p.evaluate("w.cameraSafe()")
 def click(s):p.locator(s).evaluate("b=>b.click()")

 p.evaluate("document.body.classList.add('ui-hidden')")

 p.evaluate("""()=>{
  const fn=f.update;window.at=8;f.update=(t,c)=>fn(at,c);
  if(!f.root.getObjectByName('Sapporo local'))throw Error('missing local train');
  for(let t=0;t<51;t+=.2){
    f.plaza.update(t,w.camera);
    const cars=f.plaza.cars;
    for(let j=0;j<3;j++){
      if(cars[j].position.distanceTo(cars[(j+1)%3].position)<5.2)throw Error('car gap');
      if(cars[j].position.x<304)throw Error('pedestrian area');
    }
  }
  if(w.camera.position.y>30)throw Error('elevated camera');
 }""")
 for key in ['jr_blocks','jr_train','jr_buses','jr_name','jr_facade','funami_sign']:
  for day in ['night','day']:
   p.evaluate("([k,t])=>{at=k==='jr_blocks'?5.38:31.26;w.setPreset(k,true);w.mood(t)}",[key,day])
   grab(key+'_'+day)
 p.evaluate("w.setPreset('jr_blocks',true);at=17.2");grab("plaza_depart")
 assert not errs,errs
 b.close()
