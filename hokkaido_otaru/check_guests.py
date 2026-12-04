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
 p.goto('http://localhost:8765/otaru?from=shanghai&preset=jr_visitors&lang=zh&tod=night&motion=1&detail=lamps',wait_until='domcontentloaded')
 p.wait_for_function("otaruViewer.ready&&!otaruViewer.isTransitioning()",timeout=60000)
 p.evaluate("window.w=otaruViewer;window.f=w.funami;void 0")
 p.add_style_tag(content="#btn-restore-ui{display:none!important}")
 def grab(k):
  p.wait_for_timeout(420)
  p.screenshot(path=str(out/(k+'.jpg')),quality=95)
  assert p.evaluate("w.cameraSafe()")
 def click(s):p.locator(s).evaluate("b=>b.click()")

 p.evaluate("document.body.classList.add('ui-hidden')")

 p.evaluate("""()=>{const fn=f.guests.update;const upd=f.update; f.update=(t,c)=>upd(0,c);window.at=4; f.guests.update=()=>fn(at);}""")
 for key,tag in [('jr_visitors','guests'),('jr_buses','shelter'),('jr_busdoor','busdoor'),('jr_train','snow_721'),('jr_cab','snow_h100')]:
  for d in ['day','night']:
   p.evaluate("([k,d])=>{w.setPreset(k,true);w.mood(d);f.plaza.terminalBus.seek(4.6);f.electric.seek(1);f.local.seek(59)}",[key,d])
   grab(tag+'_'+d)
 p.evaluate("""()=>{const B=f.plaza.terminalBus;for(let i=0;i<440;i++){
    B.seek(i/10);B.update(0,{draw(){}},null);
    const [a,b]=B.riders;if(Math.hypot(a.x-b.x,a.z-b.z)<.49)throw Error('rider collision '+i);
    if([a,b].some(p=>Math.abs(p.x-1.29)<.26)&&B.open<.97)throw Error('door collision '+i);
 }w.setPreset('jr_busdoor',true);B.seek(9.1)}""")
 grab('bus_board')
 p.evaluate("""()=>{if(f.guests.people.length!==3)throw 'count';for(let i=0;i<142;i++)f.electric.seek(i);f.electric.seek(58);if(f.electric.travel<90)throw 'train parked';f.electric.seek(0);
 window.look=(k,p,t)=>{w.setPreset(k,true);w.camera.position.copy(f.world(...p));w.controls.target.copy(f.world(...t));w.controls.update()}
 look('jr_blocks',[318,86,128],[347,21,296])}""")
 grab('route5_night')
 p.evaluate("w.setPreset('jr_yard',true);w.controls.minDistance=5;w.camera.position.copy(f.world(237,40,132));w.controls.target.copy(f.world(250,28,156));w.controls.update()")
 grab('passage')
 p.evaluate("w.mood('day')")
 grab('passage_day')
 p.evaluate("""()=>{let L=f.local;const h=L.stairWalker.y;L.update(8);const up=L.stairWalker.y;L.update(23.68);if(up<=h||up-L.stairWalker.y<1.1)throw 'stair motion';L.update(0);}""")
 p.evaluate('f.electric.seek(43)')
 grab('departure')
 assert not errs,errs
 b.close()
