import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
base=Path('qa_otaru')/('winter_'+sys.argv[1]);base.mkdir(exist_ok=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',args=['--use-angle=d3d11'])
    p=b.new_page(viewport={'width':1440,'height':900})
    errors=[]
    def err(e):print(str(e)[:1200],flush=True);errors.append(str(e))
    p.on('pageerror',err);p.on('console',lambda m: err(m.text) if m.type=='error' else None)
    p.goto('http://localhost:8765/otaru?from=tokyo&preset=otaru_ropeway&tod=day&lang=zh',wait_until='domcontentloaded')
    p.wait_for_function('window.otaruViewer?.ready && !otaruViewer.isTransitioning()',timeout=70000)
    p.evaluate('window.w=otaruViewer; window.r=w.ride; document.getElementById("ride-pause").click();document.body.classList.add("ui-hidden")')
    print(p.evaluate("""()=>{let rows=[];w.scene.traverse(x=>{if(x.material?.name?.match(/Road|Terrain|Sidewalk/))rows.push([x.name,x.material.name,x.castShadow,x.material.onBeforeCompile.toString().slice(0,64)])});return rows}"""))
    def snap(n):
        p.wait_for_timeout(550);p.screenshot(path=str(base/(n+'.jpg')),quality=95)
    for d in [95,230,490,620]:
        p.evaluate('d=>{r.seek(d);w.setPreset("otaru_ropeway",true);}',d)
        snap('car'+str(d))
    for name,cam,focus in [
        ('town',[-2158,236,2210],[-2176,197,2119]),
        ('woods',[-2295,357,2606],[-2382,342,2585]),
        ('snow',[-2326,417,2690],[-2293,327,2548])
    ]:
        p.evaluate('([pos,look])=>{w.camera.position.set(...pos);w.controls.target.set(...look);w.camera.fov=45;w.camera.updateProjectionMatrix()}',[cam,focus])
        snap(name)
    print('errors',errors)
    assert not errors
    b.close()
