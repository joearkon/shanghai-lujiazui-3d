"""Photographic regression at the same ropeway distances, in metres."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
out=Path('qa_otaru/foot');out.mkdir(parents=True,exist_ok=True)
before='before' in sys.argv
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',args=['--use-angle=d3d11'])
    pg=b.new_page(viewport={'width':1600,'height':1000})
    errors=[]
    pg.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
    pg.on('pageerror',lambda e:errors.append(str(e)))
    pg.goto('http://localhost:8765/otaru?from=shanghai&preset=otaru_ropeway&scene=arrival&still=1&tod=day&lang=zh',wait_until='domcontentloaded')
    pg.wait_for_function('window.otaruViewer?.ready && !otaruViewer.isTransitioning()',timeout=60000)
    pg.evaluate('window.w=otaruViewer;window.r=w.ride')
    print('arrival',pg.evaluate('[r.view,r.sample.d]'))
    if before:pg.click('#ride-pause')
    else:
        assert pg.evaluate('Math.abs(r.sample.d-715)<.1')
        pg.click('#ride-pause')
        pg.wait_for_function('r.sample.d>715.25')
        pg.click('#ride-pause')
    pg.evaluate('document.body.classList.add("ui-hidden")')
    def shot(label,dist=None):
        if dist: pg.evaluate('d=>{r.seek(d);w.setPreset("otaru_ropeway",true)}',dist)
        pg.wait_for_timeout(320)
        assert pg.evaluate('w.cameraSafe()')
        pg.screenshot(path=str(out/(('old_' if before else '')+label+'.jpg')),quality=96)
    for d in (575,625,663,689,715):shot('in'+str(d),d)
    pg.evaluate('document.querySelector("[data-ride=vista]").click();if(!r.paused)document.getElementById("ride-pause").click()')
    shot('vista',96)
    pg.evaluate('document.querySelector("[data-ride=village]").click();w.setPreset("otaru_ropeway",true)')
    shot('village')
    stats=pg.evaluate('w.scene.getObjectByName("Mogami sashes").userData')
    print('details',stats)
    if not before: assert stats['detailed']==264 and stats['windows']>4000 and stats['verges']>100
    print('errors',errors);assert not errors
    b.close()
