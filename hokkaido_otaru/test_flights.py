"""Exercise actual boarding-pass selectors and navigation for all six directed city pairs."""
import unittest,itertools
from urllib.parse import urlsplit,parse_qs
from playwright.sync_api import sync_playwright
ROUTES={'shanghai':'/','tokyo':'/tokyo','otaru':'/otaru'}
class FlightTests(unittest.TestCase):
    def test_every_live_city_can_fly_to_every_other_city(self):
        with sync_playwright() as p:
            b=p.chromium.launch(channel='chrome',headless=True,args=['--use-angle=d3d11','--enable-webgl'])
            pg=b.new_page(viewport={'width':1440,'height':900})
            for origin,dest in itertools.permutations(ROUTES,2):
                pg.goto('http://localhost:8765'+ROUTES[origin]+'?from='+dest+'&lang=en&tod=night',wait_until='domcontentloaded')
                pg.locator('.hud-top .sp-dock').wait_for(state='visible',timeout=60000)
                self.assertEqual(pg.locator('.sp-dest-tab').count(),2)
                pg.hover('#sp-capsule-btn');pg.click(f'.sp-dest-tab[data-destination="{dest}"]')
                self.assertIn({'shanghai':'Shanghai','tokyo':'Tokyo','otaru':'Otaru'}[dest],pg.locator('#sp-pass-cta').inner_text())
                pg.click('#sp-pass-cta');pg.locator('#skyline-warp.active').wait_for(timeout=10000)
                pg.wait_for_url('**'+ROUTES[dest]+'?**',wait_until='domcontentloaded',timeout=60000)
                u=urlsplit(pg.url);q=parse_qs(u.query)
                self.assertEqual(u.path,ROUTES[dest]);self.assertEqual(q['from'],[origin]);self.assertEqual(q['lang'],['en']);self.assertEqual(q['tod'],['night'])
                print('FLIGHT',origin,'->',dest,'OK',flush=True)
            b.close()
if __name__=='__main__':unittest.main()
