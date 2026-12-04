"""Compile real map features into terrain-conforming meter geometry and documented camera anchors."""
import json, math, random
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize, triangulate, linemerge
from geography import *
HERE=Path(__file__).resolve().parent; WEB=HERE.parent/'web_viewer'
def write(p,o):p.write_text(json.dumps(o,ensure_ascii=False,separators=(',',':')),encoding='utf8')
def geometry(e):return [project(g['lat'],g['lon']) for g in e.get('geometry',[])]
def main():
    els=json.loads((HERE/'osm_otaru.json').read_text(encoding='utf8'))['elements']
    grid=json.loads((HERE/'terrain_grid.json').read_text()); hf=HeightField(grid)
    ways=[e for e in els if e['type']=='way' and len(e.get('geometry',[]))>1]
    canal=next(e for e in ways if e['id']==205065355)
    path=geometry(canal)
    if path[0][1]>path[-1][1]:path.reverse()
    cp=next(e for e in ways if e.get('tags',{}).get('water')=='canal' and '小樽' in e.get('tags',{}).get('name',''))
    water=Polygon(geometry(cp)).buffer(0)
    center=LineString(path)
    coasts=[LineString(geometry(e)) for e in ways if e.get('tags',{}).get('natural')=='coastline']
    # OSM coast is oriented with land to the left. Close the real harbor coast
    # against the DEM tile boundary; DEM valid coverage classifies each polygon.
    extent=box(-6600,-6600,5400,5400)
    coastlines=unary_union(coasts+[extent.boundary])
    polys=list(polygonize(coastlines))
    landparts=[]
    for poly in polys:
        q=poly.representative_point()
        if hf.at(q.x,q.y)>0.1:landparts.append(poly)
    # Map API coast segments may end inside the outer sheet. The raster DEM
    # still controls terrain visibility; ocean stays at a separate fixed datum.
    merged=linemerge(unary_union(coasts))
    coast=max(list(merged.geoms) if merged.geom_type=='MultiLineString' else [merged],key=lambda l:l.length)
    coast=coast.intersection(extent)
    if coast.geom_type=='MultiLineString':coast=max(coast.geoms,key=lambda l:l.length)
    outline=list(coast.coords)
    if outline[0][1]>outline[-1][1]:outline.reverse()
    coastland=Polygon(outline+[(outline[-1][0],5400),(-6600,5400),(-6600,-6600),(5400,-6600)]).buffer(0).intersection(extent)
    terrain_v=[];terrain_f=[];vmap={}
    def graded(x,y,z):
        for i,(cx,cy,floor) in enumerate([(-2401.559,-2832.720,481),(-2164.351,-2193.369,210)]):
            u=((x-cx)*.34784+(y-cy)*.93756)*(1-2*i)
            v=(x-cx)*.93756-(y-cy)*.34784
            dist=max(abs(u+11)-16,abs(v)-21,0)
            t=min(dist/35,1)
            weight=1-t*t*(3-2*t)
            bench=floor-(8 if i else 10)-.82-min(max(v-14,0)*.18,1.8)
            if not i:bench-=max(u,0)*.57
            z+=weight*(bench-z)
        return z
    def vert(x,y):
        key=(round(x,3),round(y,3))
        if key not in vmap:
            z=graded(x,y,max(.15,hf.at(x,y)))
            # Snow promenade is a surveyed engineered coastal apron; blend the
            # 10m DEM bank pixel into an explicit canal retaining-wall datum.
            d=center.distance(Point(x,y))
            blend=max(0,min(1,(d-18)/26))
            if -70<y<1150 and -240<x<220:z=2.0+(z-2.0)*blend
            # The railway platform is an engineered level apron, not a hillside.
            if -740<x<-690 and -90<y<90:z=26.4544
            vmap[key]=len(terrain_v);terrain_v.append([round(x,3),round(y,3),round(z,3)])
        return vmap[key]
    n=len(grid['values']);step=grid['step'];x0=grid['x0'];y0=grid['y0']
    for j in range(n-1):
        for i in range(n-1):
            x,y=x0+i*step,y0+j*step
            # Refine the canal banks and central road grid, keeping one continuous mesh.
            fine=6 if -260<x<240 and -120<y<1200 else 1
            if min(math.hypot(x+2432,y+2863),math.hypot(x+2194,y+2223))<116:fine=12
            for sy in range(fine):
                for sx in range(fine):
                    xx,yy=x+sx*step/fine,y+sy*step/fine;s=step/fine
                    mx,my=xx+s/2,yy+s/2
                    cell=box(xx,yy,xx+s,yy+s)
                    if not coastland.intersects(cell):continue
                    if not coastland.covers(cell):cell=cell.intersection(coastland)
                    if water.intersects(cell):cell=cell.difference(water)
                    if cell.is_empty:continue
                    parts=list(cell.geoms) if cell.geom_type in ['MultiPolygon','GeometryCollection'] else [cell]
                    for poly in parts:
                        if poly.geom_type!='Polygon' or poly.area<.001:continue
                        pts=list(poly.exterior.coords)[:-1]
                        if len(pts)==4:
                            ids=[vert(*p) for p in pts];terrain_f.extend([[ids[0],ids[1],ids[2]],[ids[0],ids[2],ids[3]]])
                        else:
                            for t in triangulate(poly):
                                if poly.covers(t.representative_point()):terrain_f.append([vert(*p) for p in list(t.exterior.coords)[:3]])
    print('terrain',len(terrain_v),'verts',len(terrain_f),'triangles',flush=True)
    buildings=[]
    candidates=[]
    for e in ways:
        t=e.get('tags',{});p=geometry(e)
        if not t.get('building') or len(p)<4:continue
        poly=Polygon(p).buffer(0)
        if poly.is_empty or poly.geom_type!='Polygon' or poly.area<12:continue
        q=poly.centroid; d=math.hypot(q.x,q.y)
        candidates.append((d,e,poly))
    candidates.sort(key=lambda a:a[0])
    selected=candidates[:4300]+[v for k,v in enumerate(candidates[4300:]) if k%14==0]
    for d,e,poly in selected:
        p=list(poly.simplify(.45,preserve_topology=True).exterior.coords)[:-1]; t=e['tags'];q=poly.centroid
        if water.intersects(poly) or center.distance(q)<65:continue
        if min(math.hypot(q.x+2402,q.y+2833),math.hypot(q.x+2164,q.y+2193))<48:continue
        if math.hypot(q.x+714,q.y)<90:continue
        try:height=float(str(t.get('height',0)).replace('m',''))
        except:height=0
        if height<=0:
            try:height=float(t.get('building:levels',2))*3.1
            except:height=6.2
        height=max(3,min(55,height))
        zs=[hf.at(x,y) for x,y in p]
        # Foundations reach terrain at every corner instead of floating on slopes.
        buildings.append({'id':e['id'],'p':p,'roof_rect':list(poly.minimum_rotated_rectangle.exterior.coords)[:4],'z':max(zs),'bottom':min(zs)-.5,'h':height,'roof':height<15,'name':t.get('name','')})
    roads=[];rail=[];forests=[];rope=None;funami=None
    for e in ways:
        t=e.get('tags',{});p=geometry(e)
        if t.get('aerialway')=='cable_car':rope=p
        if t.get('landuse')=='forest' or t.get('natural')=='wood':forests.append(p)
        if t.get('highway') and t.get('tunnel','no')=='no' and not t.get('layer','0').startswith('-'):
            if t['highway'] in ['steps','path','track','cycleway']:continue
            line=LineString(p)
            if line.length<6:continue
            width={'primary':12,'secondary':10,'tertiary':8,'residential':6,'service':4,'footway':2}.get(t['highway'],6)
            pts=[line.interpolate(k*line.length/max(1,math.ceil(line.length/14))) for k in range(max(1,math.ceil(line.length/14))+1)]
            out=[]
            for q in pts:
                z=hf.at(q.x,q.y)+.24
                if center.distance(q)<25 and -80<q.y<1150:z=max(z,2.05)
                out.append([round(q.x,2),round(q.y,2),round(z,2)])
            roads.append({'id':e['id'],'p':out,'w':width,'kind':t['highway'],'bridge':t.get('bridge')=='yes','name':t.get('name','')})
            if '船見坂' in t.get('name',''):funami=out
        elif t.get('railway')=='rail':rail.append([[x,y,hf.at(x,y)+.28] for x,y in p])
    # Actual named stations and ropeway endpoints are used as camera anchors.
    stations=[e for e in els if e['type']=='node' and e.get('tags',{}).get('railway')=='station']
    station=next(e for e in stations if e.get('tags',{}).get('name')=='小樽')
    stationxy=project(station['lat'],station['lon'])
    rope3=[[x,y,hf.at(x,y)+20] for x,y in rope]
    if rope3[0][2]<rope3[-1][2]:rope3.reverse()
    lamps=[]
    for i in range(63):
        q=center.interpolate((i+.4)/63*center.length);q2=center.interpolate(min(center.length,(i+.4)/63*center.length+1));dx,dy=q2.x-q.x,q2.y-q.y;l=math.hypot(dx,dy) or 1
        lamps.append([round(q.x-dy/l*17.5,3),2.1,round(-(q.y+dx/l*17.5),3)])
    write(WEB/'otaru_canal_path.json',[[round(x,3),-.7,round(-y,3)] for x,y in path])
    write(WEB/'otaru_lamps.json',lamps)
    # Trees are placed on sampled land, avoiding actual footprints and road corridors.
    rng=random.Random(42);trees=[]
    from shapely.strtree import STRtree
    occupied=STRtree([v[2] for v in candidates]);roadlines=STRtree([LineString([(p[0],p[1]) for p in r['p']]).buffer(r['w']/2+1.5) for r in roads])
    for _ in range(60000):
        x=rng.uniform(-4400,2000);y=rng.uniform(-4500,2100);z=hf.at(x,y)
        if z<12 or (z<95 and rng.random()<.7):continue
        q=Point(x,y)
        if len(occupied.query(q.buffer(3))) or len(roadlines.query(q)):continue
        if center.distance(q)<27:continue
        if -2500<x<-2110 and -2880<y<-2180 and abs(x-(-2166+(y+2199)*.371))<70:continue
        trees.append([round(x,2),round(z,2),round(-y,2),round(rng.uniform(.65,1.35),2),round(rng.random()*6.283,2)])
    # Planned promenade planting is distinct from natural forest scatter.
    for i in range(34):
        q=center.interpolate((i+.3)/34*center.length);q2=center.interpolate(min(center.length,(i+.3)/34*center.length+1));dx,dy=q2.x-q.x,q2.y-q.y;l=math.hypot(dx,dy) or 1
        trees.append([q.x-dy/l*28,2.1,-(q.y+dx/l*28),.9,i])
    write(WEB/'otaru_trees.json',trees)
    colliders=[{'p':list(Polygon(b['roof_rect'] if b['roof'] else b['p']).buffer(.65,join_style=2).exterior.coords)[:-1],'top':b['z']+b['h']+(3 if b['roof'] else .2)} for b in buildings]
    for i in range(16):
        d=45+i*64;q=center.interpolate(d);q2=center.interpolate(min(center.length,d+.1));dx,dy=q2.x-q.x,q2.y-q.y;ll=math.hypot(dx,dy);tx,ty=dx/ll,dy/ll
        cx,cy=q.x+ty*35,q.y-tx*35;length=51 if i%3==0 else 44
        p=[[cx+tx*u-ty*v,cy+ty*u+tx*v] for u,v in [(-length/2,-8.5),(length/2,-8.5),(length/2,8.5),(-length/2,8.5)]]
        colliders.append({'p':p,'top':2.05+7.7+(i%3)*.7+3.55})
    write(WEB/'otaru_colliders.json',colliders)
    manifest={'origin':[LAT0,LON0],'terrain_source':grid['source'],'osm_source':'OpenStreetMap contributors (ODbL), real IDs retained','buildings':len(buildings),'roads':len(roads),'trees':len(trees),'vertical_scale':1,'station':[*stationxy,hf.at(*stationxy)],'ropeway':rope3,'funami':funami,'bounds':[-6600,-6600,5400,5400],'canal_length_m':round(center.length,2)}
    write(HERE/'map_compiled.json',{'terrain':{'v':terrain_v,'f':terrain_f},'buildings':buildings,'roads':roads,'rail':rail,'canal':list(water.exterior.coords),'path':path,'manifest':manifest})
    write(WEB/'otaru_geography.json',manifest)
    # Compact heightfield for camera/vehicle grounding in the browser.
    write(WEB/'otaru_elevation.json',{'x0':grid['x0'],'y0':grid['y0'],'step':grid['step'],'values':grid['values']})
    print(json.dumps(manifest,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
