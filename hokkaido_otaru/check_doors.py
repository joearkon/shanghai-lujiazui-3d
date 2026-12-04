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
 p.goto('http://localhost:8765/otaru?from=shanghai&preset=jr_facade&detail=doors&lang=zh&tod=night&motion=1',wait_until='domcontentloaded')
 p.wait_for_function("otaruViewer.ready&&!otaruViewer.isTransitioning()",timeout=60000)
 p.evaluate("window.w=otaruViewer;window.f=w.funami;void 0")
 p.add_style_tag(content="#btn-restore-ui{display:none!important}")
 def grab(k):
  p.wait_for_timeout(420)
  p.screenshot(path=str(out/(k+'.jpg')),quality=95)
  assert p.evaluate("w.cameraSafe()")
 def click(s):p.locator(s).evaluate("b=>b.click()")

 p.evaluate("document.body.classList.add('ui-hidden')")


 p.evaluate("""()=>{const fn=f.entrances.update;window.at=0;f.entrances.update=()=>fn(at)}""")
 for name,t,d in [('door_slide',2,'day'),('door_swing',18.5,'night'),('door_right',6.6,'day'),('door_closed',11,'night')]:
  p.evaluate("([t,d])=>{at=t;w.mood(d)}",[t,d])
  grab(name)
 print(p.evaluate("""()=>{
    let distance=100;
    for(let i=0;i<990;i++){
      const pair=f.entrances.state(i/30);
      distance=Math.min(distance,Math.hypot(pair[1].x-pair[0].x,pair[1].z-pair[0].z));
      for(const p of pair){
        if(!Number.isFinite(p.x+p.z))throw Error('invalid path');
        if(Math.abs(p.x-291.49)<.12 && Math.max(p.slide,p.swing)<.95)throw Error('door not clear');
      }
    }
    if(distance<.65)throw Error('passengers too close');
    return {distance};
 }"""))
 assert not errs,errs
 b.close()
