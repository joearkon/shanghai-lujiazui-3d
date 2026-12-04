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
 p.goto('http://localhost:8765/otaru?from=shanghai&preset=jr_visitors&lang=zh&tod=night&motion=1&scene=trains',wait_until='domcontentloaded')
 p.wait_for_function("otaruViewer.ready&&!otaruViewer.isTransitioning()",timeout=60000)
 p.evaluate("window.w=otaruViewer;window.f=w.funami;void 0")
 p.add_style_tag(content="#btn-restore-ui{display:none!important}")
 def grab(k):
  p.wait_for_timeout(420)
  p.screenshot(path=str(out/(k+'.jpg')),quality=95)
  assert p.evaluate("w.cameraSafe()")
 def click(s):p.locator(s).evaluate("b=>b.click()")

 p.evaluate("document.body.classList.add('ui-hidden')")

 p.evaluate("""()=>{const fn=f.guests.update;const upd=f.update; f.update=(t,c)=>upd(0,c);f.update(0,w.camera);window.at=4; f.guests.update=()=>fn(at);}""")
 p.evaluate("""()=>{w.setPreset('jr_busdoor',true);if(w.state.preset!=='jr_buses'||document.querySelector('[data-local="jr_busdoor"]')) throw Error('duplicate stop');}""")
 for k,t,d,name in [('jr_board',60.7,'day','family'),('jr_board',60,'night','family_night'),('jr_board',68.5,'night','commuter'),('jr_blocks',0,'day','street_out'),('jr_blocks',0,'night','street_night'),('jr_buses',6,'night','coach_trip'),('jr_yard',59,'day','yard_day'),('jr_yard',59,'night','yard_night'),('jr_train',0,'day','rail_near')]:
  p.evaluate("([k,t,d])=>{w.setPreset(k,true);w.mood(d);f.plaza.terminalBus.seek(t);f.local.seek(t);f.electric.seek(1)}",[k,t,d])
  grab(name)
 print(p.evaluate("""()=>{
   const L=f.local, B=f.plaza.terminalBus;
   let count=0;
   for(let cycle=0;cycle<2;cycle++)for(let i=0;i<=210;i++){
      const t=55+i*.1;L.seek(cycle*142+t);
      if(L.axles.length!==3||!L.child||Math.min(...L.visitors.map(a=>a.distanceTo(L.child)))>.61)throw Error('missing passenger');
      const actors=[...L.visitors,L.child];
      for(const a of L.axles)for(const car of L.cars){
        const p=car.position.clone().set(...a).sub(car.position).applyQuaternion(car.quaternion.clone().invert());
        if(Math.abs(p.x+1.39)<.24&&Math.abs(p.z)<9.5&&(L.open<.97||Math.abs(Math.abs(p.z)-7.03)>.37))throw Error('train luggage '+t);
      }
      if(actors.some((a,j)=>actors.slice(j+1).some(b=>b.distanceTo(a)<.385)))throw Error('riders '+t);
      count++;
   }
   for(let i=0;i<440;i++){
     B.seek(i*.1);f.plaza.update(0,w.camera);
     const axle=B.axles[0];if(!axle)throw Error('bus luggage missing');
     const [x,y,z]=axle;
     if(Math.abs(x-314.065)<.24&&(B.open<.97||Math.min(Math.abs(z-182.02),Math.abs(z-186.83))>.407))throw Error('bus luggage '+i);
     count++;
   }
   return count;
 }"""))
 for name in ['workshops','throat']:
  p.goto('http://localhost:8765/otaru?from=shanghai&preset=jr_yard&motion=1&lang=zh&tod=night&detail='+name,wait_until='domcontentloaded')
  p.wait_for_function("otaruViewer.ready&&!otaruViewer.isTransitioning()",timeout=60000)
  p.add_style_tag(content="#btn-restore-ui{display:none!important}")
  p.evaluate("window.w=otaruViewer;document.body.classList.add('ui-hidden')")
  grab(name+'_night')
  p.evaluate("w.mood('day')")
  grab(name+'_day')
 assert not errs,errs
 b.close()
