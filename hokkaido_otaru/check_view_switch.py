"""Check motion during real camera transitions, without forcing an instant reframe."""
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome', args=['--use-angle=d3d11'])
    page = browser.new_page(viewport={'width': 900, 'height': 640})
    errors = []
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
    page.goto('http://localhost:8765/otaru?from=shanghai&preset=otaru_ropeway&tod=day&motion=1&lang=zh')
    page.wait_for_function('window.otaruViewer?.ready && !otaruViewer.isTransitioning()',timeout=65000)
    page.wait_for_function('otaruViewer.ride.sample.elapsed>44.1')
    print(page.evaluate("""async()=>{
      const w=otaruViewer,r=w.ride,$=id=>document.getElementById('ride-'+id);
      const click=id=>document.querySelector('[data-ride="'+id+'"]').click();
      const frame=()=>new Promise(ok=>requestAnimationFrame(ok));
      const views=['top','top','top','base','base','base','1','0','vista','bus','slope','village','village','lift','ski'];
      const check=(cond,msg)=>{if(!cond)throw Error(msg)};
      for(const speed of [1,10]){
        if(speed===10)$('rate').click();
        for(const id of views){
          const start=r.sample.elapsed,car=r.cars[0].position.clone(),bus=r.bus.diag.t;
          click(id);
          check(r.sample.elapsed===start&&!r.paused&&$('rate').textContent===speed+'×','reset '+id);
          await frame();await frame();
          check(r.sample.elapsed>start&&r.bus.diag.t!==bus&&car.distanceTo(r.cars[0].position)>0,'frozen '+id);
        }
      }
      $('pause').click();
      const fixed=r.sample.elapsed;
      for(const id of views){click(id);await frame();check(r.paused&&r.sample.elapsed===fixed,'unpaused '+id);}
      click('tour');r.seekTour(35);click('1');click('tour');
      check(r.paused&&+$('range').value===35,'reel restart');
      $('platform').click();check(r.paused&&$('rate').textContent==='10×','dock reset');
      $('pause').click();click('base');
      const t=r.sample.elapsed;
      await frame();await frame();
      check(!r.paused&&r.sample.elapsed>t,'resume failed');
      return 'Camera transitions OK at 1×, 10× and manual pause. Tour and dock OK.';
    }"""))
    assert not errors, errors
    browser.close()
