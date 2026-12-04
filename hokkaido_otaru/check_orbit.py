"""Exercise district camera clamps after simultaneous zoom, pan and rotation."""
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',args=['--use-angle=d3d11'])
    page=b.new_page(viewport={'width':1120,'height':720})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://localhost:8765/otaru?from=shanghai&preset=funami_harbor&motion=1&tod=day',wait_until='domcontentloaded')
    page.wait_for_function('otaruViewer.ready&&!otaruViewer.isTransitioning()',timeout=60000)
    checked=page.evaluate("""async()=>{
      const w=otaruViewer,{camera,controls}=w;
      let n=0;
      for(const area of ['funami_harbor','jr_snow_station','asakusa_classic']){
        w.setPreset(area,true);
        for(const k of [...document.querySelectorAll('[data-local]')].map(b=>b.dataset.local)){
          for(let i=0;i<8;i++)for(const far of [false,true]){
            w.setPreset(k,true);
            controls.target.x+=230*Math.cos(i*.785);
            controls.target.z+=230*Math.sin(i*.785);
            const radius=far?1350:3;
            camera.position.copy(controls.target);
            camera.position.x+=radius*Math.sin(i*.785);
            camera.position.z+=radius*Math.cos(i*.785);
            camera.position.y-=4;
            await new Promise(requestAnimationFrame);
            if(!w.cameraSafe())throw Error(k+' '+i+' '+camera.position.toArray());
            n++;
          }
        }
      }
      return n;
    }""")
    print('Safe positions', checked)
    assert checked>=240 and not errors, errors
    b.close()
