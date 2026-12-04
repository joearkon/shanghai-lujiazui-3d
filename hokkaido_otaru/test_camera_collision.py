import unittest,json
from pathlib import Path
from shapely.geometry import Point,Polygon
from playwright.sync_api import sync_playwright
ROOT=Path(r'D:\AI\gemini\shanghai_lujiazui_3towers')
class CameraCollisionTests(unittest.TestCase):
    def test_wheel_never_places_camera_inside_a_real_building(self):
        buildings=json.loads((ROOT/'hokkaido_otaru/map_compiled.json').read_text(encoding='utf8'))['buildings']
        polys=[(Polygon(b['p']),b['z'],b['z']+b['h']+3) for b in buildings]
        with sync_playwright() as p:
            browser=p.chromium.launch(channel='chrome',headless=True,args=['--use-gl=angle','--use-angle=swiftshader'])
            pg=browser.new_page(viewport={'width':1440,'height':900});pg.goto('http://localhost:8765/otaru?from=tokyo');pg.wait_for_function('otaruViewer.ready')
            pg.mouse.move(720,450)
            for delta,count in [(2400,8),(-2400,10)]:
                for _ in range(count):pg.mouse.wheel(0,delta)
                pg.wait_for_timeout(1300)
                x,z,y=pg.evaluate('otaruViewer.camera.position.toArray()');q=Point(x,-y)
                print('WHEEL CAMERA',x,z,y,flush=True)
                hits=[(a,b) for poly,a,b in polys if poly.contains(q) and a<z<b]
                self.assertEqual(hits,[],f'Camera is inside a real building at {(x,z,y)}')
            browser.close()
if __name__=='__main__':unittest.main()
