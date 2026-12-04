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
 p.goto('http://localhost:8765/otaru?from=shanghai&preset=funami_shops&detail=market&lang=zh&tod=night&motion=1&scene=bus',wait_until='domcontentloaded')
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
   const fn=f.update;window.at=1.92;f.update=(t,c)=>fn(at,c);
   const pose=f.shop.pose;
   for(let i=0;i<660;i++){
     const {open,actors:[a,b]}=pose(i*.05);
     if(Math.hypot(a.x-b.x,a.z-b.z)<.72)throw Error('crowding');
     for(const q of [a,b])if(Math.abs(q.z-1.88)<.275&&Math.abs(q.x)+.254>1.13*open)throw Error('door clearance '+i);
   }
   if(pose(20).open||pose(20).actors.some(a=>a.z>1.25))throw Error('entry');
 }""")
 grab('photo_shop')
 for name,t in [('reverse',7),('enter',15.7),('shut',20.5)]:
  p.evaluate('t=>window.at=t',t);grab('shop_'+name)
 p.evaluate("w.mood('day');at=2.4")
 grab('shop_photo_day')
 p.evaluate("w.setPreset('funami_seven',true);at=7.8")
 grab('suit_day')
 p.evaluate("w.mood('night');at=28.3")
 grab('suit_night')
 p.evaluate("w.setPreset('jr_facade',true)")
 grab('jr_lamps')
 p.evaluate("w.mood('day')")
 grab('jr_clock')
 assert not errs,errs
 b.close()
