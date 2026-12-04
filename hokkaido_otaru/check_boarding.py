from pathlib import Path
from playwright.sync_api import sync_playwright
out=Path('qa_otaru/winter_after');out.mkdir(exist_ok=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',args=['--use-angle=d3d11'])
    p=b.new_page(viewport={'width':1440,'height':900})
    errs=[]
    def err(e):print(str(e)[:900],flush=True);errs.append(str(e))
    p.on('pageerror',err);p.on('console',lambda m:err(m.text) if m.type=='error' else None)
    p.goto('http://localhost:8765/otaru?from=tokyo&preset=otaru_ropeway&scene=boarding&tod=day&lang=zh',wait_until='domcontentloaded')
    p.wait_for_function('window.otaruViewer?.ready && !otaruViewer.isTransitioning()',timeout=65000)
    p.evaluate('window.w=otaruViewer;window.r=w.ride')
    def snap(n):
        p.wait_for_timeout(400);p.screenshot(path=str(out/(n+'.jpg')),quality=95)
    def exchange(base,t):
        return p.evaluate('([base,t])=>{r.startExchange(base,t);if(!r.paused)document.getElementById("ride-pause").click();w.setPreset("otaru_ropeway",true);return r.exchange.diagnostics}',[base,t])
    exchange(True,12);snap('boarding_ui')
    print('panel',p.locator('#left-panel').bounding_box(),'sashes',p.evaluate('w.scene.getObjectByName("Mogami sashes").userData.windows'))
    p.evaluate('document.body.classList.add("ui-hidden")')
    for i in [0,1]:
        p.evaluate('i=>document.querySelectorAll("#ride .row4 button")[i].click()',i)
        for end in [0,1]:
            for t,phase in [(0,'opening'),(12,'alighting'),(26.95,'alighting'),(41,'boarding'),(59,'closing'),(78,'moving')]:
                diag=exchange(bool(end),t)
                assert diag["step"]==phase,(t,diag)
                if t in (0,59,78):assert diag['open']==0 and diag['aboard']==[4,4],diag
                if t==26.95:assert diag['aboard']==[0,0],diag
                if t in (12,41):
                    assert diag['open']==1 and min(diag['walking'])>0
                    if t==12 or end==1 and i==0:snap(f'car{i}_end{end}_{t}')
            print(i,end,'OK',flush=True)
    for name in ['village','slope','lift','vista']:
        p.evaluate('s=>{document.querySelector("[data-ride="+s+"]").click();w.setPreset("otaru_ropeway",true)}',name)
        snap(name)
    p.evaluate('document.querySelectorAll("#ride .row4 button")[0].click();document.querySelector("[data-ride=vista]").click();r.seek(96);w.setPreset("otaru_ropeway",true);if(!r.paused)document.getElementById("ride-pause").click()')
    snap('red_vista')
    p.evaluate('document.querySelectorAll("#ride .row4 button")[0].click();r.seek(265);w.setPreset("otaru_ropeway",true)')
    snap('passing_tower')
    print(p.evaluate('({tower:w.scene.getObjectByName("Tenguyama trestle").position.toArray(),chairs:w.scene.getObjectByName("Panorama pairs").count})'))
    def matrices():return p.evaluate('["Panorama pairs","Family pairs"].map(n=>Array.from(w.scene.getObjectByName(n).instanceMatrix.array.slice(12,15)))')
    p.evaluate("document.querySelector('[data-ride=lift]').click();if(r.paused)document.getElementById('ride-pause').click()")
    before=matrices();p.wait_for_timeout(800);after=matrices()
    assert before[0]!=after[0] and before[1]==after[1]
    p.evaluate("document.querySelector('[data-ride=base]').click();document.getElementById('ride-platform').click()")
    p.wait_for_timeout(1700)
    assert p.evaluate('r.sample.stop>0 && r.view==="ride"')
    assert not errs,errs
    b.close()
