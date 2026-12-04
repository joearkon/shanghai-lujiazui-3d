from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(r'D:\AI\gemini\shanghai_lujiazui_3towers');OUT=ROOT/'qa_otaru';OUT.mkdir(exist_ok=True)
shots=[('harbor_aerial','day'),('asakusa_classic','blue'),('otaru_ropeway','sunset'),('telephoto_taxi_street','day'),('jr_snow_station','day')]
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',headless=True,args=['--use-angle=d3d11','--enable-webgl'])
    pg=b.new_page(viewport={'width':1600,'height':1000});errors=[]
    pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('console',lambda m:errors.append(m.text) if m.type=='error' else None);pg.on('response',lambda r:errors.append(f'HTTP {r.status}: {r.url}') if r.status>=400 else None)
    pg.goto('http://localhost:8765/otaru?from=tokyo&lang=zh&tod=day');pg.wait_for_function('otaruViewer.ready',timeout=60000)
    print('COUNTS',pg.evaluate('otaruViewer.getStats()'),flush=True)
    for preset,tod in shots:
        pg.evaluate('([s,t])=>{otaruViewer.mood(t);otaruViewer.setPreset(s,true);document.body.classList.add("ui-hidden");}',[preset,tod]);pg.wait_for_timeout(800);pg.screenshot(path=str(OUT/f'hero_{preset}.png'))
        print('SHOT',preset,'SAFE',pg.evaluate('otaruViewer.cameraSafe()'),flush=True)
    # Other curated camera presets, every atmosphere and every film filter.
    for shot in ['promenade_walk','snow_light_path','warehouse_icicles','topdown']:
        pg.evaluate('(s)=>otaruViewer.setPreset(s,true)',shot);pg.wait_for_timeout(500);pg.screenshot(path=str(OUT/f'hero_{shot}.png'))
    pg.evaluate('document.body.classList.remove("ui-hidden")')
    for mood in ['day','sunset','blue','night']:
        pg.click(f'[data-tod="{mood}"]');assert pg.evaluate('otaruViewer.state.tod')==mood
    for film in ['none','love_letter','amber_film','powder_soft','arctic_blue']:
        pg.click(f'[data-filter="{film}"]');assert pg.evaluate('otaruViewer.state.filter')==film
    pg.click('#btn-festival');assert not pg.evaluate('otaruViewer.state.festival');pg.click('#btn-festival')
    pg.click('#btn-blue');assert not pg.evaluate('otaruViewer.state.blue');pg.click('#btn-blue')
    print('ERRORS',errors,flush=True);assert not errors
    b.close()
