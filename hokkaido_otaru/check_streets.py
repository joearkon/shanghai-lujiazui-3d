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
 p.goto('http://localhost:8765/otaru?from=shanghai&preset=jr_board&detail=street-trees&lang=zh&tod=night&motion=1&scene=bus',wait_until='domcontentloaded')
 p.wait_for_function("otaruViewer.ready&&!otaruViewer.isTransitioning()",timeout=60000)
 p.evaluate("window.w=otaruViewer;window.f=w.funami;void 0")
 p.add_style_tag(content="#btn-restore-ui{display:none!important}")
 def grab(k):
  p.wait_for_timeout(420)
  p.screenshot(path=str(out/(k+'.jpg')),quality=95)
  assert p.evaluate("w.cameraSafe()")
 def click(s):p.locator(s).evaluate("b=>b.click()")

 p.evaluate("document.body.classList.add('ui-hidden')")


 p.evaluate("""()=>{window.rail=f.local.update;f.local.update=()=>f.local.seek(window.phase||57.8);w.mood('night')}""")
 for key,t in [('open',57.85),('half',57.03),('shut',56.1)]:
  p.evaluate("t=>{phase=t;w.setPreset('jr_board',true)}",t)
  grab("train73_"+key)
 p.evaluate("""()=>{w.setPreset('funami_marketwide',true);w.camera.position.copy(f.world(360.4,31.8,26.9));w.controls.target.copy(f.world(341.8,20.7,40.66));w.controls.update()}""")
 for d in ['night','day']:
  p.evaluate("d=>w.mood(d)",d)
  grab("street73_"+d)
 for k in ['funami_shops','funami_seven','jr_visitors','funami_backstreet','jr_blocks']:
  p.evaluate("k=>{w.mood('night');w.setPreset(k,true)}",k)
  grab("check73_"+k)
 result=p.evaluate("f.flora.street")
 print(result)
 assert result['gap']>.87 and result['trees']>75
 assert not errs,errs
 b.close()
