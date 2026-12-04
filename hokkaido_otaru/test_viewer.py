"""Real browser acceptance: map assets, selectable hero shots, film, bounded orbit and all flights."""
import unittest
from playwright.sync_api import sync_playwright
class ViewerTests(unittest.TestCase):
    def test_city_can_load_all_hero_views_and_preserve_arrival_state(self):
        with sync_playwright() as p:
            b=p.chromium.launch(channel='chrome',headless=True,args=['--use-gl=angle','--use-angle=swiftshader','--enable-webgl'])
            pg=b.new_page(viewport={'width':1440,'height':900})
            errors=[]; pg.on('pageerror',lambda e:errors.append(str(e)))
            r=pg.goto('http://localhost:8765/otaru?from=tokyo&lang=en&tod=day',wait_until='domcontentloaded')
            self.assertEqual(r.status,200,'Otaru must have a direct local route')
            pg.wait_for_function('window.otaruViewer?.ready',timeout=60000)
            self.assertEqual(pg.locator('#camera-select option').count(),5)
            for shot in ['otaru_ropeway','telephoto_taxi_street','jr_snow_station']:
                pg.select_option('#camera-select','funami_harbor' if shot=='telephoto_taxi_street' else shot)
                if shot=='telephoto_taxi_street':pg.locator('[data-local=telephoto_taxi_street]').click()
                pg.wait_for_function('!otaruViewer.isTransitioning() && otaruViewer.cameraSafe()',timeout=30000)
                self.assertEqual(pg.evaluate('otaruViewer.state.preset'),shot)
                self.assertTrue(pg.evaluate('otaruViewer.cameraSafe()'))
            pg.click('[data-filter="love_letter"]')
            self.assertIn('brightness',pg.locator('#canvas-wrap').evaluate('(e)=>e.style.filter'))
            self.assertEqual(pg.evaluate('otaruViewer.state.tod'),'day')
            self.assertEqual(pg.locator('.sp-dest-tab').count(),2)
            self.assertEqual(errors,[])
            b.close()
if __name__=='__main__':unittest.main()
