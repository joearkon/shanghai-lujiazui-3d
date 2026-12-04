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
 p.goto('http://localhost:8765/otaru?from=shanghai&preset=jr_board&lang=zh&tod=night&motion=1&scene=bus',wait_until='domcontentloaded')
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
   const tr=f.local;
   if(tr.doors.length!==4)throw Error('doors');
   for(let k=0;k<=5680;k++){
     const {time,actors:[a,b],open}=tr.exchange(k*.05);
     if(open>0&&(time<56||time>76))throw Error('doors');
     for(const g of [a,b])if(Math.abs(g.x+1.33)<.42&&(open<.99||Math.abs(g.z)>.02))throw Error('door clearance');
     if(Math.hypot(a.x-b.x,a.z-b.z)<.84)throw Error('crowding');
   }
   // Test the actual car transforms, including the wrap to the next trip.
   tr.update(4);
   const stop=tr.cars.map(c=>c.position.clone());
   for(let u=0;u<=284;u+=.5){
     tr.update(u-52);
     const {time,open}=tr.exchange(u);
     if(tr.doors.some(([m,s])=>Math.abs(m.position.z-s*1.18*open)>1e-5))throw Error('door travel');
     for(let i=0;i<2;i++){
       if(open>0&&stop[i].distanceTo(tr.cars[i].position)>.001)throw Error('moving with doors open');
       if(time<=56||time>=76){
         const j=2*i+Number(time>=76);
         if(tr.visitors[j].distanceTo(tr.cars[i].position)>7.3||tr.visitors[j^1].distanceTo(stop[i])>10)throw Error('passenger attachment');
       }
     }
   }
   const fn=f.update;window.at=60;
   f.update=(t,c)=>fn(at-52,c);
 }""")
 grab('jr_exit')
 p.evaluate("at=75");grab('jr_shut')
 p.evaluate("at=68.6");grab('jr_enter')
 p.evaluate("w.mood('day');at=60.4");grab('jr_board')
 for key in ['jr_cab','jr_retro','jr_snow_station','jr_facade','jr_arrive','jr_yard','jr_train']:
  p.evaluate("k=>{w.setPreset(k,true);at=k==='jr_arrive'?39:61}",key)
  grab(key+'_day')
 for key in ['jr_cab','jr_retro','jr_facade']:
  p.evaluate("k=>{w.setPreset(k,true);w.mood('night')}",key)
  grab(key+'_night')
 p.evaluate("document.body.classList.remove('ui-hidden')")
 click('[data-local=jr_board]')
 p.wait_for_function("!w.isTransitioning()")
 click('#jr-seek')
 assert p.evaluate('Math.abs(f.local.time-51.5)<.01')
 grab('jr_ui')
 assert not errs,errs
 b.close()
