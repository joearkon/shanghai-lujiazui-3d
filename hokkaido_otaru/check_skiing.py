"""Run from the project root with the local server on port 8765."""
from pathlib import Path
from playwright.sync_api import sync_playwright
out=Path('qa_otaru/colour');out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',args=['--use-angle=d3d11'])
    pg=b.new_page(viewport={'width':1440,'height':900})
    errors=[]
    pg.on('console',lambda m: errors.append(m.text) if m.type=='error' else None)
    pg.on('pageerror',lambda e: errors.append(str(e)))
    def snap(name):
        pg.wait_for_timeout(350)
        pg.screenshot(path=str(out/(name+'.jpg')),quality=95)
    pg.goto('http://localhost:8765/otaru?from=tokyo&preset=otaru_ropeway&scene=ski&tod=day&lang=zh',wait_until='domcontentloaded')
    pg.wait_for_function('window.otaruViewer?.ready && !otaruViewer.isTransitioning()',timeout=60000)
    pg.evaluate('window.w=otaruViewer;window.r=w.ride;window.s=r.skiers')
    assert pg.evaluate('r.view==="ski" && w.cameraSafe()')
    snap('hud')
    pg.click('#ride-pause')
    a=pg.evaluate('s.riders[0].pivot.position.toArray()')
    pg.wait_for_timeout(250)
    assert pg.evaluate('s.riders[0].pivot.position.toArray()')==a
    pg.evaluate('document.body.classList.add("ui-hidden")')
    for n,d in enumerate([85,92,100,113]):
        pg.evaluate('d=>{r.seek(d);w.setPreset("otaru_ropeway",true)}',d)
        snap('ski'+str(n))
    diag=pg.evaluate("""() => {
      let mismatch=0,near=Infinity,offTarget=0,low=Infinity,high=-Infinity;
      for(let t=0;t<=320;t+=.5){
        s.update(t,true);
        offTarget=Math.max(offTarget,Math.min(...s.riders.filter(r=>r.s>95&&r.s<450).map(
          r=>s.pose[1].distanceTo(r.pivot.position))));
        s.riders.forEach((r,i)=>{
          const p=r.pivot.position;
          near=Math.min(near,p.distanceTo(s.riders[(i+1)%8].pivot.position));
          mismatch=Math.max(mismatch,Math.abs(p.y-s.height(p.x,p.z)));
          low=Math.min(low,r.lean);high=Math.max(high,r.lean);
        });
      }
      return {near,mismatch,low,high,offTarget};
    }""")
    print(diag,flush=True)
    assert diag['offTarget']<.8 and diag['mismatch']<.02 and diag['near']>40 and diag['low']<-.27 and diag['high']>.27
    pg.evaluate('document.querySelector("[data-ride=vista]").click();if(!r.paused)document.getElementById("ride-pause").click();r.seek(96);w.setPreset("otaru_ropeway",true)')
    snap('vista')
    for name in ['slope','lift']:
        pg.evaluate('n=>{document.querySelector("[data-ride="+n+"]").click();w.setPreset("otaru_ropeway",true)}',name)
        snap(name)
    pg.evaluate('r.startExchange(true,12);if(!r.paused)document.getElementById("ride-pause").click();w.setPreset("otaru_ropeway",true)')
    snap('deck')
    pg.evaluate('w.mood("blue")');snap('deck_blue')
    print('errors',errors);assert not errors
    b.close()
