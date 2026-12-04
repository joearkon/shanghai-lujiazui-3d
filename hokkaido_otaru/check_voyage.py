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
 for k in ['canal_cruise','promenade_walk','canal_follow','canal_bow']:
  p.evaluate("k=>{w.setPreset(k,true);w.mood('blue')}",k)
  grab('v76_'+k)
  if k=='canal_follow':
   click('#boat-strip button:first-child')
   for t in [10,110,165,0,42]:
    p.locator('#boat-strip input').evaluate("(el,t)=>{el.value=t;el.oninput()}",t)
    grab('trip76_'+str(t))
 for k in ['denuki','uroko','matcha','snoopy','wagyu']:
  for d in ['day','blue']:
   p.evaluate("([k,d])=>{w.setPreset('place_'+k,true);w.mood(d)}",[k,d])
   grab('place76_'+k+'_'+d)
 p.evaluate("w.setPreset('canal_follow',true);document.body.classList.remove('ui-hidden')")
 grab("v76_ui")
 p.evaluate("document.body.classList.add('ui-hidden');w.setPreset('asakusa_classic',true)")
 grab('v76_asakusa')
 p.evaluate("w.setPreset('canal_follow',true)")
 # Boat corners remain inside the banks and clear of floating candle lines over a complete circuit.
 print(p.evaluate("""()=>{
   const {sample}=w.waterfront.trip;
   let nearest=1e4;
   for(let i=0;i<=1024;i++){
     const {v,theta,d,n,id}=sample(i*.25),a=Math.cos(theta),b=Math.sin(theta);
     // Conservative local lateral footprint, including the padding at bends.
     if(Math.abs(n)+(id===1?6.51:1.78)+.22>9.88)throw Error('quay clearance');

     for(const [x,,z] of w.waterfront.floats){
       let u=(x-v.x)*a-(z-v.z)*b,n=(x-v.x)*b+(z-v.z)*a;
       nearest=Math.min(nearest,Math.hypot(Math.max(0,Math.abs(n)-1.68),Math.max(0,Math.abs(u)-6.24)));
     }
   }
   if(nearest<.23)throw Error('buoy clearance '+nearest);
   return {buoyClearance:nearest}
 }"""))
 assert p.evaluate("w.waterfront.trip.following(w.state.preset)")
 click('#boat-strip button:first-child')
 first=p.evaluate("w.camera.position.clone().toArray()")
 p.wait_for_timeout(950)
 assert first!=p.evaluate("w.camera.position.toArray()")
 click('#boat-strip button:last-of-type')
 assert p.locator('#boat-strip button:last-of-type').text_content()=='2×'
 assert not errs,errs
 b.close()
