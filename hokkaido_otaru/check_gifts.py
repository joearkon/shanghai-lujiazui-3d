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
 p.goto('http://localhost:8765/otaru?from=shanghai&preset=jr_visitors&lang=zh&tod=night&motion=1&scene=bus',wait_until='domcontentloaded')
 p.wait_for_function("otaruViewer.ready&&!otaruViewer.isTransitioning()",timeout=60000)
 p.evaluate("window.w=otaruViewer;window.f=w.funami;void 0")
 p.add_style_tag(content="#btn-restore-ui{display:none!important}")
 def grab(k):
  p.wait_for_timeout(420)
  p.screenshot(path=str(out/(k+'.jpg')),quality=95)
  assert p.evaluate("w.cameraSafe()")
 def click(s):p.locator(s).evaluate("b=>b.click()")

 p.evaluate("document.body.classList.add('ui-hidden')")

 p.evaluate("""()=>{window.at=4;const fn=f.update;f.update=(t,c)=>fn(window.at,c)}""")
 for tod,t in [('day',4),('night',4),('blue',12)]:
  p.evaluate("([d,t])=>{at=t;w.mood(d)}",[tod,t])
  grab("gifts_"+tod)
 p.set_viewport_size({'width':1000,'height':930})
 p.evaluate("w.mood('night');at=4")
 grab("gifts_narrow")
 p.set_viewport_size({'width':1440,'height':900})
 p.evaluate("w.setPreset('jr_facade',true)")
 grab("gifts_facade")
 p.evaluate("""()=>{w.setPreset('jr_visitors',true);for(let j=0;j<260;j++){
    f.guests.update(j/10);
    for(const {mesh} of f.guests.people){
       const {x,z}=mesh.position;
       if(x<290.2&&z>143.8&&z<149.9)throw Error('storefront clearance '+j);
    }
 }}""")
 assert not errs,errs
 b.close()
