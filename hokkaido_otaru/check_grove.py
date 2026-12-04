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

 p.evaluate("""()=>{const fn=f.guests.update;window.at=4; f.guests.update=()=>fn(at);}""")

 for view in ['visitors','grove']:
  if view=='grove':
   p.goto(p.url+'&detail=grove',wait_until='domcontentloaded')
   p.wait_for_function("otaruViewer.ready&&!otaruViewer.isTransitioning()",timeout=60000)
   p.evaluate("window.w=otaruViewer;window.f=w.funami;document.body.classList.add('ui-hidden')")
   p.add_style_tag(content="#btn-restore-ui{display:none!important}")
  for d in ['day','night']:
   p.evaluate("d=>{w.setPreset('jr_visitors',true);w.mood(d)}",d)
   grab(view+'_'+d)
 print(p.evaluate("""()=>{
   const g=f.root.getObjectByName('Winter plaza trees').geometry;
   for(const v of g.attributes.position.array) if(!Number.isFinite(v))throw Error('bad vertex');
   return {vertices:g.attributes.position.count};
 }"""))
 assert not errs,errs
 b.close()
