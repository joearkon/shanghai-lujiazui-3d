import json,unittest
from pathlib import Path
class MapBoundsTests(unittest.TestCase):
    def test_full_osm_ways_are_clipped_to_the_modeled_region(self):
        root=Path(r'D:\AI\gemini\shanghai_lujiazui_3towers\hokkaido_otaru')
        data=json.loads((root/'map_compiled.json').read_text(encoding='utf8'))
        for feature in data['roads']+ [{'p':p,'id':'rail'} for p in data['rail']]:
            for x,y,_ in feature['p']:
                self.assertTrue(-6600.01<=x<=5400.01 and -6600.01<=y<=5400.01,f'OSM way {feature["id"]} extends outside the terrain: {x},{y}')
if __name__=='__main__':unittest.main()
