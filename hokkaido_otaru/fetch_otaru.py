"""Cache real OSM geometry and GSI 10m elevation tiles for a continuous mountain-to-port city."""
import json, math, time, io, concurrent.futures, urllib.request, urllib.parse, urllib.error
from pathlib import Path
import numpy as np
from PIL import Image
from geography import *
HERE=Path(__file__).resolve().parent
DATA=HERE/'data'; DATA.mkdir(exist_ok=True)
HEADERS={'User-Agent':'Skyline-Otaru-Local-Geographic-Visualization/1.0 (OpenStreetMap research)'}
def get(url,timeout=55):
    with urllib.request.urlopen(urllib.request.Request(url,headers=HEADERS),timeout=timeout) as r:return r.read()
def osm():
    out=HERE/'osm_otaru.json'
    if out.exists():
        print('OSM cache',flush=True);return
    bbox='43.153,140.939,43.226,141.058'
    core='43.178,140.973,43.220,141.031'
    query=f'''[out:json][timeout:100];(way[building]({core});way[highway]({bbox});way[natural=coastline]({bbox});way[natural=water]({bbox});way[waterway]({bbox});way[railway]({bbox});way[aerialway]({bbox});way[landuse=forest]({bbox});way[natural=wood]({bbox});node[natural=peak]({bbox});node[railway=station]({bbox}););out geom;'''
    for base in ['https://overpass.kumi.systems/api/interpreter','https://overpass.private.coffee/api/interpreter','https://overpass-api.de/api/interpreter','https://overpass.osm.ch/api/interpreter']:
        try:
            print('OSM fetch',base,flush=True)
            raw=get(base+'?'+urllib.parse.urlencode({'data':query}),115)
            data=json.loads(raw)
            if not data.get('elements'):raise ValueError('Empty OSM response')
            out.write_bytes(raw);print('OSM elements',len(data['elements']),flush=True);return
        except Exception as e:print('OSM endpoint',str(e),flush=True)
    raise RuntimeError('No real OSM response. Refusing to fabricate buildings.')
def dem():
    # 12km terrain skirt is outside camera bounds; central town keeps real meter scale.
    x0,y0,step,n=-6600,-6600,60,201
    tiles={}
    corners=[tilexy(*unproject(x,y)) for x in [x0,x0+step*(n-1)] for y in [y0,y0+step*(n-1)]]
    coords=[(x,y) for x in range(int(min(a[0] for a in corners)),int(max(a[0] for a in corners))+1) for y in range(int(min(a[1] for a in corners)),int(max(a[1] for a in corners))+1)]
    def load(c):
        x,y=c; p=DATA/f'dem_13_{x}_{y}.png'
        for attempt in range(3):
            try:
                if not p.exists():p.write_bytes(get(f'https://cyberjapandata.gsi.go.jp/xyz/dem_png/13/{x}/{y}.png',12))
                return c,decode_dem(np.array(Image.open(p).convert('RGB')))
            except urllib.error.HTTPError as e:
                if e.code==404:
                    print('GSI tile has no land coverage',c,flush=True)
                    return c,np.full((256,256),np.nan)
                if attempt==2:raise
            except Exception:
                if attempt==2:raise
                time.sleep(1)
    with concurrent.futures.ThreadPoolExecutor(6) as ex:
        for c,a in ex.map(load,coords):tiles[c]=a
    values=[];valid=[]
    for j in range(n):
        row=[];mask=[]
        for i in range(n):
            tx,ty=tilexy(*unproject(x0+i*step,y0+j*step))
            v=tiles[int(tx),int(ty)][min(255,int(ty%1*256)),min(255,int(tx%1*256))]
            mask.append(bool(np.isfinite(v)));row.append(round(max(0,float(v)),2) if np.isfinite(v) else 0)
        values.append(row);valid.append(mask)
    obj={'origin':[LAT0,LON0],'x0':x0,'y0':y0,'step':step,'values':values,'land':valid,'source':'GSI DEM10B; https://maps.gsi.go.jp/development/ichiran.html','vertical_scale':1.0}
    (HERE/'terrain_grid.json').write_text(json.dumps(obj,separators=(',',':')),encoding='utf8')
    print('DEM',len(coords),'tiles; height range',np.min(values),np.max(values),flush=True)
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(2) as ex:
        jobs=[ex.submit(osm),ex.submit(dem)]
        for job in jobs:job.result()
