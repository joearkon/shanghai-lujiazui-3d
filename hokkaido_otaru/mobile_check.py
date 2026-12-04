from pathlib import Path
from playwright.sync_api import sync_playwright
OUT=Path(r'D:\AI\gemini\shanghai_lujiazui_3towers\qa_otaru')
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',headless=True,args=['--use-angle=d3d11'])
    pg=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
    pg.goto('http://localhost:8765/otaru?from=tokyo&lang=zh&tod=day');pg.wait_for_function('otaruViewer.ready && !otaruViewer.isTransitioning()')
    boxes=pg.evaluate('''()=>{const d=document.querySelector('.sp-dock').getBoundingClientRect(),a=document.querySelector('.top-actions').getBoundingClientRect();return {dock:{left:d.left,right:d.right},actions:{left:a.left,right:a.right}}}''')
    print('MOBILE_TOPBAR',boxes,flush=True);assert boxes['dock']['right']<=boxes['actions']['left']+1
    pg.screenshot(path=str(OUT/'mobile_zh.png'));pg.click('#btn-console');pg.screenshot(path=str(OUT/'mobile_console.png'));assert not errors;print('MOBILE_ERRORS',errors)
    b.close()
