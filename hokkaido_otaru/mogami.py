"""Rebuild station-side house parts, access gaps and ploughed verges from cached OSM."""
from prepare_map import HERE,WEB,geometry,write
import json, math
from shapely.ops import unary_union,nearest_points
from shapely.geometry import Polygon,LineString,Point,box
BASE=Point(-2164,2193)
def load(p):return json.loads(p.read_text('utf8'))
def coords(seq):return [[round(x,2),round(z,2)] for x,z in seq]
def rectangles(p):
    # Prefer one box on nearly rectangular plots. Approximate a recess or side
    # wing by the two aligned rectangles with the least excess footprint.
    best=[p.envelope];area=best[0].area
    if p.area>.94*area:return best
    for u,v in p.exterior.coords:
        for mask in [box(-500,-500,u+.04,500),box(-500,-500,500,v+.04),
                     box(-500,-500,u-.04,500),box(-500,-500,500,v-.04)]:
            parts=[p.intersection(mask).envelope,p.difference(mask).envelope]
            if any(q.is_empty or q.area<6 or min(q.bounds[2]-q.bounds[0],q.bounds[3]-q.bounds[1])<1.4 for q in parts):continue
            score=sum(q.area for q in parts)
            if score<area:best=parts;area=score
    return sorted(best,key=lambda q:-q.area) if area<p.envelope.area*.966 else [p.envelope]
def lines(obj):
    if obj.geom_type=='LineString':yield obj
    elif hasattr(obj,'geoms'):
        for sub in obj.geoms:yield from lines(sub)
def main():
    houses=load(WEB/'otaru_slopes.json')['houses']
    raw=load(HERE/'osm_otaru.json')['elements']
    local={}
    for e in raw:
        if e['type']!='way' or 'building' not in e.get('tags',{}) or len(e.get('geometry',[]))<4:continue
        points=[(x,-y) for x,y in geometry(e)]
        if math.dist(points[0],BASE.coords[0])>590:continue
        poly=Polygon(points).buffer(0)
        if poly.is_empty:continue
        key=(round(poly.centroid.x,3),round(poly.centroid.y,3))
        local[key]=(e,poly)
    roads=[];paths=[]
    for item in load(HERE/'map_compiled.json')['roads']:
        ln=LineString([(p[0],-p[1]) for p in item['p']])
        if ln.distance(BASE)>510:continue
        w=item['w']
        (roads if w>=4 else paths).append(ln.buffer(.52*w+.63,resolution=5))
    roads=unary_union(roads)
    skip=paths+[p.buffer(1.2) for _,p in local.values()]+[BASE.buffer(28)]
    # Leave the west parking aisles open to the loop road, and the
    # northern lot accessible from the approach road.
    for x,z in [(-42,-4),(-39,-20),(-35,-42),(-13,-32)]:
        skip.append(Point(BASE.x+x,BASE.y+z).buffer(3.8))
    sites={};studio=[]
    for i,(x,z,a,w,l,b,t) in enumerate(houses):
        if math.dist((x,z),BASE.coords[0])>=450:continue
        e,p=local[x,z];cs=math.cos(a);sn=math.sin(a)
        u=lambda x0,z0:(cs*(x0-x)-sn*(z0-z),sn*(x0-x)+cs*(z0-z))
        if e['id']==260293583:studio=coords(p.exterior.coords)
        parts=rectangles(Polygon([u(*v) for v in p.exterior.coords]))
        door,road=nearest_points(p,roads)
        du,dv=u(*road.coords[0])
        front=(1 if du>0 else 3) if abs(du)/w>abs(dv)/l else (0 if dv>0 else 2)
        skip.append(LineString([door,road]).buffer(2.1))
        sites[i]=[e['id'],front,e['tags'].get('building:levels'),[[round(k,2) for k in q.bounds] for q in parts]]
    assert len(studio)>10 and len(sites)>200
    edges=roads.boundary.intersection(BASE.buffer(340)).difference(unary_union(skip))
    banks=[coords(q.simplify(.32).coords) for q in lines(edges) if q.length>4]
    from verge_lights import place
    lights=place(load(HERE/'map_compiled.json'),houses,banks)
    write(WEB/'otaru_mogami.json',dict(sites=sites,banks=banks,studio=studio,lights=lights))
    print(len(sites),'footprints;',sum(len(s[3])>1 for s in sites.values()),'split;',len(banks),'verges')
    print('studio',studio)
if __name__=='__main__':main()
