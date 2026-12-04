"""The detailed district must replace legacy geometry even without fragment discard."""
import unittest
from playwright.sync_api import sync_playwright

class DistrictReplacementTests(unittest.TestCase):
    def test_legacy_roof_road_and_tracks_are_absent_until_leaving_the_district(self):
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True, args=["--use-angle=d3d11"])
            page = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
            page.goto("http://localhost:8765/otaru?from=tokyo&preset=funami_seven&focus=all", wait_until="domcontentloaded")
            page.wait_for_function("otaruViewer.ready&&!otaruViewer.isTransitioning()", timeout=120000)
            result = page.evaluate("""async () => {
                const T = await import('three'), v = otaruViewer;
                const legacy = []; v.scene.traverse(o => {if(o.isMesh && o.name.startsWith('SM_OT_'))legacy.push(o)});
                const hits = () => [[334,-75],[350,-30],[249,200]].map(([u,z]) => {
                    const p = v.funami.world(u,100,z);
                    return new T.Raycaster(p,new T.Vector3(0,-1,0),0,200).intersectObjects(legacy,false).map(h => h.object.name);
                });
                const active = hits();
                v.setPreset('harbor_aerial',true);
                const city = hits();
                v.setPreset('funami_seven',true);
                return {active,city,returned:hits()};
            }""")
            browser.close()
        self.assertEqual(result["active"], [[],[],[]], "Legacy store roof, road and tracks must not overlap the detailed district")
        self.assertTrue(all(result["city"]), "City overview must retain the original scene")
        self.assertEqual(result["returned"], [[],[],[]])

if __name__ == "__main__": unittest.main()
