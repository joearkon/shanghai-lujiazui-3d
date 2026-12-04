from pathlib import Path
from playwright.sync_api import sync_playwright
out=Path('qa_otaru');out.mkdir(exist_ok=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(channel="chrome",args=['--use-angle=d3d11'])
    pg=b.new_page(viewport={'width':1440,'height':900})
    errors=[]
    def err(s):errors.append(s);print(s,flush=True)
    pg.on('pageerror',lambda e:err(str(e)))
    pg.on('console',lambda e:err(e.text[:900]) if e.type=='error' else None)
    pg.goto('http://localhost:8765/otaru?from=tokyo&preset=otaru_ropeway&tod=day&lang=zh',wait_until='domcontentloaded')
    pg.wait_for_function('window.otaruViewer?.ready && !otaruViewer.isTransitioning()',timeout=65000)
    def snap(name):
        pg.wait_for_timeout(350)
        pg.screenshot(path=str(out/('tengu_'+name+'.jpg')),quality=93)
    pg.evaluate('window.r=otaruViewer.ride;document.getElementById("ride-pause").click()')
    snap('hud')
    pg.evaluate('document.body.classList.add("ui-hidden")')
    snap('red')
    def select(k):pg.evaluate('k=>{document.querySelector("[data-ride=\\""+k+"\\"]").click();otaruViewer.setPreset("otaru_ropeway",true)}',k)
    def seek(d):pg.evaluate('d=>{r.seek(d);otaruViewer.setPreset("otaru_ropeway",true)}',d)
    select('1');snap('blue');seek(367.5);snap('pass')
    select('0');select('top');snap('summit')
    select('top');snap('summit_entry')
    select('base');snap('base');select('base');snap('base_entry')
    select('0');seek(88);pg.evaluate('otaruViewer.mood("blue")');snap('twilight')
    print(pg.evaluate('({length:r.path.getLength(),profile:r.path.getPoints(1000).reduce((h,v)=>Math.min(h,v.y-otaruViewer.terrainAt(v.x,v.z)),100),meshes:r.cars[0].children.length})'))
    pg.evaluate('otaruViewer.mood("day")')
    select('1');seek(0);snap('blue_top');seek(735);snap('blue_base')
    seek(78);snap('blue_high')
    select('0');seek(110)
    result=pg.evaluate("""async ()=>{
        const {run}=await import('/tengu.js?v=7');
        const W=otaruViewer, endpoints=[0,150,300,330,360,510,660,719,720].map(t=>run(t).d);
        let clear=Infinity,pass=Infinity;
        for(let d=0;d<=735;d+=.5){
            let a=r.point(d,0),b=r.point(735-d,1);
            pass=Math.min(pass,a.distanceTo(b));
            for(const p of [a,b])clear=Math.min(clear,p.y-W.terrainAt(p.x,p.z));
        }
        return {endpoints,length:r.path.getLength(),rise:r.point(0,0).y-r.point(735,0).y,clear,pass};
    }""")
    print(result)
    assert abs(result['length']-735)<.01 and result['rise']==271
    assert result['clear']>4 and result['pass']>6
    assert all(abs(v-x)<.001 for v,x in zip(result['endpoints'],[0,367.5,735,735,735,367.5,0,0,0]))
    pg.mouse.move(710,450)
    for name,amount in [('out',2800),('in',-2800)]:
        for i in range(8):pg.mouse.wheel(0,amount)
        pg.wait_for_timeout(650);snap(name)
        assert pg.evaluate('otaruViewer.cameraSafe()')
    seek(100)
    pg.evaluate('document.body.classList.remove("ui-hidden")')
    pg.keyboard.press("h");pg.locator("#btn-restore-ui").click()
    assert pg.locator('#left-panel').is_visible()
    assert pg.locator('#left-panel').bounding_box()['height']<=440
    d=pg.evaluate('r.sample.d')
    pg.click('#ride-rate');pg.click('#ride-pause');pg.wait_for_timeout(900)
    assert abs(pg.evaluate('r.sample.d')-d)>8
    import json
    roads=json.loads(Path('hokkaido_otaru/map_compiled.json').read_text('utf8'))['roads']
    assert not {658987670,658987672}&{road['id'] for road in roads}
    pg.set_viewport_size({'width':390,'height':844})
    pg.goto('http://localhost:8765/otaru?from=tokyo&preset=otaru_ropeway&tod=day&lang=en&car=tengu',wait_until='domcontentloaded')
    pg.wait_for_function('window.otaruViewer?.ready && !otaruViewer.isTransitioning()',timeout=65000)
    assert pg.evaluate('otaruViewer.ride.selected')==1
    snap('mobile')
    assert not errors,errors
    b.close()
