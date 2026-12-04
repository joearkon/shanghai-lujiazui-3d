"""Standards-based OSM map API fallback when Overpass is unavailable; retain source IDs."""
import json, urllib.request, time, concurrent.futures, xml.etree.ElementTree as ET
from pathlib import Path
HERE=Path(__file__).resolve().parent; DATA=HERE/'data'; DATA.mkdir(exist_ok=True)
# 3x3 town sheets plus the real Tengu mountain / cableway corridor.
boxes=[(140.97+i*.02,43.175+j*.017,140.99+i*.02,43.192+j*.017) for i in range(3) for j in range(3)]
boxes += [(140.94,43.16,140.96,43.18),(140.96,43.16,140.98,43.18),(140.94,43.18,140.96,43.20)]
def load(item):
    i,box=item; p=DATA/f'osm_map_{i}.xml'
    for retry in range(3):
        try:
            if not p.exists():
                u='https://www.openstreetmap.org/api/0.6/map?bbox='+','.join(f'{v:.6f}' for v in box)
                with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Skyline3D Otaru local map visualization/1.0'}),timeout=55) as r:p.write_bytes(r.read())
            root=ET.fromstring(p.read_bytes());print('OSM map sheet',i,len(root),flush=True);return root
        except Exception as e:
            print('sheet retry',i,str(e),flush=True)
            if retry==2:raise
            time.sleep(2)
if __name__=='__main__':
    roots=[]
    with concurrent.futures.ThreadPoolExecutor(3) as ex:roots=list(ex.map(load,enumerate(boxes)))
    nodes={};ways={}
    for root in roots:
        for e in root.findall('node'):nodes[int(e.attrib['id'])]=e
        for e in root.findall('way'):ways[int(e.attrib['id'])]=e
    els=[]
    for ident,e in nodes.items():
        tags={t.attrib['k']:t.attrib['v'] for t in e.findall('tag')}
        if tags:els.append({'type':'node','id':ident,'lat':float(e.attrib['lat']),'lon':float(e.attrib['lon']),'tags':tags})
    for ident,e in ways.items():
        refs=[int(n.attrib['ref']) for n in e.findall('nd')]
        if any(r not in nodes for r in refs):continue
        els.append({'type':'way','id':ident,'tags':{t.attrib['k']:t.attrib['v'] for t in e.findall('tag')},'nodes':refs,'geometry':[{'lat':float(nodes[r].attrib['lat']),'lon':float(nodes[r].attrib['lon'])} for r in refs]})
    out=HERE/'osm_otaru.json'
    out.write_text(json.dumps({'source':'OpenStreetMap map API (Overpass fallback)','copyright':'OpenStreetMap contributors, ODbL','elements':els},ensure_ascii=False,separators=(',',':')),encoding='utf8')
    print('REAL OSM',len(els),'elements;',sum('building' in e.get('tags',{}) for e in els),'buildings',flush=True)
