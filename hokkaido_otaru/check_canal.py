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
 p.goto('http://localhost:8765/otaru?from=shanghai&preset=asakusa_classic&lang=zh&tod=night&motion=1',wait_until='domcontentloaded')
 p.wait_for_function("otaruViewer.ready&&!otaruViewer.isTransitioning()",timeout=60000)
 p.evaluate("window.w=otaruViewer;window.f=w.funami;void 0")
 p.add_style_tag(content="#btn-restore-ui{display:none!important}")
 def grab(k):
  p.wait_for_timeout(420)
  p.screenshot(path=str(out/(k+'.jpg')),quality=95)
  assert p.evaluate("w.cameraSafe()")
 def click(s):p.locator(s).evaluate("b=>b.click()")

 p.evaluate("document.body.classList.add('ui-hidden')")


 print(p.evaluate("w.waterfront.bridges"))
 print(p.locator('#sp-music-player').text_content()[:130])
 assert "CATHY" in p.locator('#sp-music-player').text_content().upper()
 for k,d in [('asakusa_classic','blue'),('asakusa_classic','day'),('canal_chuo','night'),('canal_cruise','blue'),('promenade_walk','blue'),('warehouse_icicles','night'),('snow_light_path','night'),('jr_facade','day'),('jr_facade','night'),('jr_blocks','blue')]:
  p.evaluate("([k,d])=>{w.setPreset(k,true);w.mood(d)}",[k,d])
  grab("v75_"+k+"_"+d)
  print(k,d,p.evaluate('w.camera.position.toArray()'))
 p.evaluate("w.setPreset('asakusa_classic',true);w.state.blue=false;w.state.festival=false;w.state.glow=0;w.state.reflect=0")
 grab('v75_lights_off')
 p.goto('http://localhost:8765/otaru?from=shanghai&preset=jr_facade&detail=clock&lang=zh&tod=day&motion=1',wait_until='domcontentloaded')
 p.wait_for_function("otaruViewer.ready&&!otaruViewer.isTransitioning()",timeout=60000)
 p.evaluate("window.w=otaruViewer;document.body.classList.add('ui-hidden')")
 p.add_style_tag(content="#btn-restore-ui{display:none!important}")
 grab('v75_clock')
 assert not errs,errs
 b.close()
