"""Local WebGL street and bridge review."""
from pathlib import Path
from playwright.sync_api import sync_playwright
out=Path("qa_otaru/funami");out.mkdir(exist_ok=True, parents=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',args=['--use-angle=d3d11'])
    p=b.new_page(viewport={'width':1440,'height':900})
    errs=[]
    def error(e):print(str(e)[:450],flush=True);errs.append(str(e))
    p.on('pageerror',error);p.on('console',lambda m:error(m.text) if m.type=='error' else None)
    p.goto('http://localhost:8765/otaru?from=shanghai&preset=funami_harbor&lang=zh&tod=day&motion=1&clean=1',wait_until='domcontentloaded')
    p.wait_for_function("otaruViewer.ready&&!otaruViewer.isTransitioning()",timeout=60000)
    p.evaluate("""()=>{
      window.w=otaruViewer;window.f=w.funami;window.real=f.update;
      window.set=(k,t=5,day='day')=>{f.update=()=>real(t);w.setPreset(k,true);w.mood(day);};
      document.body.classList.add('ui-hidden');
    }""")
    p.add_style_tag(content="#btn-restore-ui{display:none!important}")
    print('vegetation',p.evaluate('f.flora'))
    assert p.evaluate("f.flora.closest>=.96&&f.flora.bare>=3")
    assert p.evaluate('''()=>{
      for(let t=0;t<96;t+=.25){
        real(t);
        if(t<22||t>=74)for(const car of f.cars)if(car.position.x>343&&car.position.x<371)return false;
        if(t>=16&&t<81&&f.sides.some(c=>Math.abs(c.position.z)<14))return false;
        const gap=f.local.cars[0].position.distanceTo(f.local.cars[1].position);
        if(!(gap>19.9&&gap<20.3))return false;
        const x=[0,1,3].map(i=>f.cars[i].position.x).sort((a,b)=>a-b);
        if(x[1]-x[0]<6||x[2]-x[1]<6)return false;
      }
      return true;
    }''')
    print("Frame times (median / p95 ms)", p.evaluate('''async()=>{
      const dt=[];let prev;
      for(let i=0;i<70;i++){
        const now=await new Promise(requestAnimationFrame);if(i>=10)dt.push(now-prev);
        prev=now;
      }
      dt.sort((a,b)=>a-b);return [dt[30],dt[57]];
    }'''))
    print("browsing", p.evaluate('f.visits.length'))
    def grab(name):
        p.wait_for_timeout(300);p.screenshot(path=str(out/(name+'.jpg')),quality=94)
        assert p.evaluate("w.cameraSafe()")
    assert p.locator('#camera-select option').count()==5
    assert p.evaluate("f.root.children.filter(o=>o.name==='Upland winter copse').reduce((sum,o)=>sum+o.count,0)>20000")
    for k in ['jr_snow_station','jr_yard','jr_depot','jr_train','jr_blocks','jr_facade','jr_arrive','funami_backstreet','funami_ridge','funami_baywide','funami_taxi']:
        p.evaluate(f"set('{k}',3)");grab(k)
        assert p.locator('#camera-select').input_value()==('jr_snow_station' if k.startswith('jr_') else 'funami_harbor')
        assert p.locator('#local-shots [aria-pressed=true]').get_attribute('data-local')==k
    for t in (6,9,12,28):
        p.evaluate(f"set('jr_arrive',{t})");grab(f'local{t}')
        print(t,p.evaluate("f.local.cars[0].position.toArray()"))
    p.evaluate("set('jr_train',34)");grab("both")
    p.evaluate("set('funami_taxi',30)");grab('taxi30')
    p.evaluate("set('funami_harbor',4)");grab('bay')
    p.evaluate("set('funami_harbor',22)");grab('post')
    p.evaluate("set('funami_sign',6)");grab('sign')
    for t in (5,29):
        p.evaluate(f"set('funami_shops',{t})");grab(f'shops{t}')
    p.evaluate("set('funami_rail',13)");grab('rail')
    p.evaluate("set('telephoto_taxi_street',3)");grab('up')
    p.evaluate("set('funami_ridge');w.camera.position.copy(f.world(161,85,15));w.controls.target.copy(f.world(103,58,0));w.camera.fov=39;w.camera.updateProjectionMatrix()");grab('upper_turn')
    p.evaluate("set('harbor_lights',6,'night')");grab('vista_night')
    for k in ['funami_sign','funami_shops','funami_backstreet','funami_ridge']:
        p.evaluate(f"set('{k}',4,'night')");grab(k+'_night')
    p.evaluate("set('funami_backstreet');w.camera.position.copy(f.world(347,67,91));w.controls.target.copy(f.world(357,22,0));w.camera.fov=27;w.camera.updateProjectionMatrix()");grab('paint')
    p.evaluate("set('jr_facade',6,'blue')");grab('jr_blue')
    p.evaluate("set('funami_baywide',6,'night')");grab('harbor_night')
    p.evaluate("set('funami_harbor',6,'blue')");grab('blue')
    p.evaluate("set('funami_harbor',5);document.body.classList.remove('clean-ui','ui-hidden')");grab('hud')
    p.click('.hud-top [data-splang=en]');grab('hud_en')
    assert p.locator('[data-local=funami_ridge]').inner_text()=='Ridge'
    p.select_option('#camera-select','jr_snow_station');p.locator('[data-local=jr_yard]').click()
    p.wait_for_function('!w.isTransitioning()')
    assert p.locator('#camera-select').input_value()=='jr_snow_station'
    assert p.locator('#local-shots button').count()==7
    p.click('.hud-top [data-splang=zh]')
    p.evaluate("document.body.classList.add('clean-ui')")
    for k in ['jr_depot','funami_ridge','funami_backstreet','jr_facade','funami_taxi']:
        p.evaluate(f"set('{k}')")
        p.mouse.move(720,450)
        for label,d in [('out',2900),('in',-2900)]:
            for _ in range(12):p.mouse.wheel(0,d)
            grab(k+'_'+label)
    p.evaluate("set('funami_harbor',5)")
    p.set_viewport_size({'width':670,'height':1040})
    p.evaluate("document.body.classList.add('ui-hidden')");grab('portrait')
    assert not errs
    print('ERRORS 0')
    b.close()
