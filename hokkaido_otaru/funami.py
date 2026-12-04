"""Compile the Funamizaka corridor from local OSM, preserving way IDs.
Profile at road centre from GSI DEM5B z15/29217/12015. At the bridge
use the surveyed banks, since raster pixels read the tracks beneath.
"""
import math,json
from shapely.geometry import Polygon,box,LineString
from shapely.geometry.polygon import orient
from prepare_map import HERE,WEB,geometry,write
C=1/math.sqrt(1+.349**2)
def uv(x,y):return [round(C*(x+970+.349*(y-63)),2), round(C*(.349*(x+970)-(y-63)),2)]
ids=[151606521,151602061,151601049,151600832,151601455,151600904,151601603,38937932,38939724]
roads={};rail=[];lanes=[];gardens=[]
uphill=box(-155,-178,84,178)
area=box(75,-34,808,34).union(box(76,-355,556,615).union(box(300,-422,556,-353))).union(uphill)
existing={b['id'] for b in json.loads((HERE/'map_compiled.json').read_text('utf8'))['buildings']}
distant=[];traces=[];traceWidths=[]
surround=box(-1800,-2450,850,978)
plots=[];footprints=[];lines=[];platforms={}
sheds=[]
for e in json.loads((HERE/'osm_otaru.json').read_text('utf8'))['elements']:
    if e['type']!='way' or not e.get('geometry'):continue
    t=e.get('tags',{})
    pts=[uv(*p) for p in geometry(e)]
    if t.get('railway')=='platform' and 719955615<=e['id']<=719955618:platforms[t['name']]=pts
    if e['id'] in ids:roads[e['id']]=pts
    if len(pts)>1 and ('highway' in t or t.get('railway')=='rail'):
        track=t.get('railway')=='rail'
        lines.append(LineString(pts))
        if not track and t['highway'] not in ('steps','footway','pedestrian','path','platform') and lines[-1].intersects(surround):
            traceWidths.append(14 if t['highway']=='trunk' and t.get('lanes')=='4' else 11 if t['highway'] in ('trunk','primary','secondary') else 3.4 if t['highway']=='service' else 6.6 if t.get('lanes')=='2' else 5.1)
            traces.append([[round(x,1),round(z,1)] for x,z in lines[-1].simplify(.31).coords])
        line=LineString(pts).intersection(box(76,-356,557,616).union(box(300,-423,557,-353)).union(uphill))
        if not line.is_empty and e['id'] not in ids:
            for comp in (list(line.geoms) if hasattr(line,'geoms') else [line]):
                if comp.geom_type!='LineString':continue
                route=[[round(x,2),round(y,2)] for x,y in comp.simplify(.12).coords]
                if track: rail.append([e['id'],route])
                elif t['highway'] not in ('steps','footway','pedestrian','path','platform'):
                    lanes.append([e['id'],14 if e['id'] in (260689571,1126694116,1126694113,151608385,257877183) else 11 if t['highway'] in ('trunk','primary','secondary') else 3.4 if t['highway']=='service' else 6.6 if t.get('lanes')=='2' else 5.1,route])
    if t.get('building') and len(pts)>3:
        p=Polygon(pts)
        footprints.append(p.buffer(0))
        if p.area<13 or not p.is_valid:continue
        if p.intersects(area):
            p=orient(p.simplify(.28),sign=-1)
            plots.append([e['id'],int(float(t.get('building:levels','0'))),list(p.exterior.coords)[:-1]])
        elif e['id'] not in existing and surround.contains(p) and p.area>24:
            x,z=p.centroid.coords[0]
            # Exclude the central canal's landmark replacements and Tengu.
            if x<550 and math.hypot(-970+C*(x+.349*z),63+C*(.349*x-z))>978:
                pts=[[round(x),round(y)] for x,y in orient(p.simplify(.75),sign=-1).exterior.coords[:-1]]
                if Polygon(pts).is_valid:
                    distant.append([e['id'],pts])
        if e['id'] in [439098722,439098721,439098719]:
            sheds.append([e['id'],list(p.minimum_rotated_rectangle.exterior.coords)[:4]])
profile=[[70,51],[83,48.69],[96,47.22],[115,43.98],[131,41.49],[135,41.09],[164,35.87],[174,35.23],[196,32.79],[218,30.68],[236.5,30.43],[265.6,29.43],[286,26.27],[300,24.48],[330,19.47],[346,17.26],[359,16.96],[380,16.32],[422,15.4],[480,12.8],[552,11.1],[650,8.7],[723,6.1],[804,4.1]]
# Plant only in unoccupied courtyards. Positions are scenery, not surveyed trees.
from shapely.ops import unary_union
from shapely.geometry import Point
mask=unary_union([Polygon(q).buffer(1.35) for _,_,q in plots]+[LineString(q).buffer(w/2+2) for _,w,q in lanes]+[LineString(q).buffer(3) for _,q in rail])
import random
rng=random.Random(810)
for u in range(90,393,9):
    for v in range(-138,112,8):
        if abs(v)<11 or 214<u<267 or rng.random()>.38:continue
        a=Point(u+rng.uniform(-3,3),v+rng.uniform(-2,2))
        if not (328<a.x<352 and -60<a.y< -14) and a.distance(mask)>.3:gardens.append([round(a.x,1),round(a.y,1),round(min(a.distance(mask)+1,3),2)])
# Deterministic inferred winter woodland. Keep the full crown outside mapped
# buildings, transport ways and water. No surveyed tree IDs are implied.
from shapely import STRtree, points
from geography import HeightField
hf=HeightField(json.loads((HERE/'terrain_grid.json').read_text('utf8')))
def altitude(u,v):return hf.at(-970+C*(u+.349*v),63+C*(.349*u-v))
wood=[];rx=random.Random(221)
for u in range(-2000,782,10):
    for v in range(-2840,1370,10):
        a,b=round(u+rx.uniform(-5,5)),round(v+rx.uniform(-5,5))
        if -4<a<806 and abs(b)<12:continue
        if 186<a<302 and -235<b<609:continue
        if 285<a<329 and 138<b<184 or 326<a<353 and -63<b< -12:continue
        h=altitude(a,b)
        cluster=math.sin(a/72+2*math.sin(b/113))+math.sin(b/94)+math.sin((a+b)/34)*.48
        density=max(.27 if h>52 else .10,min(.91,(h-33)/49+cluster*.24))
        if h>38 and rx.random()<density:wood.append([a,b,rx.randrange(8,15)])
        elif -480<a<445 and -560<b<650 and rx.random()<.42:wood.append([a,b,rx.randrange(3,8)])
# Keep the open snow pockets: short birch underbrush in irregular groups.
shrub=random.Random(931)
for u in range(-550,70,7):
    for v in range(-475,465,7):
        density=.366+.21*math.sin(u*.078+v*.044)+.18*math.cos(v*.065)
        if altitude(u,v)<47 or shrub.random()>density:continue
        for k in range(shrub.randint(1,4)):
            x,y=u+shrub.randrange(-4,5),v+shrub.randrange(-4,5)
            wood.append([x,y,shrub.randint(2,5)])
for obstacles,extra in [(footprints,1.7),(lines,4.8)]:
    mask=STRtree(obstacles)
    hit=set(mask.query(points([[a,b] for a,b,h in wood]),predicate="dwithin",distance=[extra+h*.45 for a,b,h in wood])[0])
    wood=[p for i,p in enumerate(wood) if i not in hit]
# Extremes of parallel alignments at each cross-section define the bench.
railshape=unary_union([LineString(p) for _,p in rail])
bench=[]
for v in range(-355,616,5):
    q=railshape.intersection(LineString([(76,v),(433,v)]))
    if not q.is_empty:bench.append([v,round(q.bounds[0]-4.4,2),round(q.bounds[2]+4.4,2)])
print('distant plots',len(distant),'winter canopy',len(wood),'streets',len(traces))

# Model inferred street furniture only in unoccupied setbacks, aligned to
# mapped lanes. Check the complete rectangle rather than just its center.
from shapely.affinity import rotate,translate
from shapely.ops import nearest_points
yardrng=random.Random(373)
obstacles=STRtree(
    [Polygon(p).buffer(.48) for _,_,p in plots]+
    [LineString(p).buffer(w*.5+.19) for _,w,p in lanes]+
    [railshape.buffer(5.2),box(193,77,282,376),box(285,142,327,178),box(332,-59,349,-18),box(75,-11,432,11)]+
    [Point(x,y).buffer(r*.77) for x,y,r in gardens]+
    [Point(x,y).buffer(h*.436) for x,y,h in wood if -170<x<567 and -375<y<528])
occupied=[];lots=[]
# Shovelled entrances from the closest free street to each house front.
paths=[]
neighbours=STRtree([Polygon(p).buffer(-.12) for _,_,p in plots])
for i,(key,n,ring) in enumerate(plots):
    shape=Polygon(ring)
    if not box(-150,-355,540,510).contains(shape) or abs(shape.centroid.y)<9:continue
    routes=[]
    for a,b in zip(ring,ring[1:]+ring[:1]):
        if math.dist(a,b)<3:continue
        pt=Point((a[0]+b[0])*.5,(a[1]+b[1])*.5)
        for _,w,q in lanes:
            l=LineString(q)
            if w*.5+.72<pt.distance(l)<w*.5+10:
                target=nearest_points(pt,l)[1]
                line=LineString([pt,target])
                if len(neighbours.query(line,predicate='intersects')) or line.distance(railshape)<5:continue
                routes.append((line.length,line))
    if routes:
        line=min(routes,key=lambda a:a[0])[1]
        paths.append([[round(x,2),round(y,2)] for x,y in line.coords])
        occupied.append(line.buffer(.71))
occupiedPaths=STRtree(occupied)
occupied=[]
dimensions={'car':(4.64,2.21),'tank':(1.58,.94),'store':(2.53,1.66),'fence':(3.98,.53),'bin':(1.27,.77)}
for key,w,q in lanes:
    route=LineString(q)
    for j in range(3,int(route.length)-2,6):
        a=route.interpolate(j-1);b=route.interpolate(j+1)
        ang=math.atan2(b.y-a.y,b.x-a.x)
        p=route.interpolate(j)
        if not -149<p.x<548 or not -355<p.y<510 or abs(p.y)<12:continue
        for side in [-1,1]:
            if yardrng.random()<.23:continue
            # Mix cars with fixed structures rather than rows of identical props.
            name=yardrng.choice(['car','car','tank','store','fence','fence','bin'])
            L,H=dimensions[name]
            off=side*(w*.5+.49+H*.5+yardrng.random()*.42)
            x=p.x-off*math.sin(ang);y=p.y+off*math.cos(ang)
            shape=translate(rotate(box(-L/2,-H/2,L/2,H/2),ang,use_radians=True),x,y)
            if len(obstacles.query(shape,predicate='intersects')) or len(occupiedPaths.query(shape,predicate='intersects')):continue
            if any(prev.intersects(shape) for prev in occupied):continue
            occupied.append(shape.buffer(.28))
            lots.append([name,round(x,2),round(y,2),round(ang+(math.pi if side>0 else 0),4)])
for y in [-52,-49,-37,-28,-25]:
    shape=box(338,y-1.2,343,y+1.2)
    if not len(neighbours.query(shape,predicate='intersects')):
        lots.append(['car',340.5,y,0])
# Interior service positions stay within each mapped roof and away from existing centre vents.
deck={}
for ident,_,ring in plots:
    if ident==259328241:continue
    poly=Polygon(ring)
    if poly.area<74:continue
    bounds=list(poly.minimum_rotated_rectangle.exterior.coords)
    a,b=max(zip(bounds,bounds[1:]),key=lambda ab:math.dist(*ab))
    dx,dy=b[0]-a[0],b[1]-a[1]
    sites=[]
    for t in [-.293,.283]:
        x=poly.centroid.x+dx*t;y=poly.centroid.y+dy*t
        if not poly.contains(Point(x,y)):continue
        r=poly.boundary.distance(Point(x,y))
        if r>1.47 and abs(t)*math.hypot(dx,dy)>3.45:
            sites.append([round(x,2),round(y,2),round(min(r,abs(t)*math.hypot(dx,dy)-2),2)])
    if sites:deck[ident]=[round(math.atan2(dy,dx),3),sites]
print('lots',len(lots),'entry walks',len(paths))
towers=[[e['id'],e['z'],e['h'],[uv(*p) for p in e['p']]] for e in json.loads((HERE/'map_compiled.json').read_text('utf8'))['buildings'] if e['id'] in (224350281,561966169)]

# Light runs follow mapped arterial streets. These are scenic, not surveyed lamps.
lamps=[]
for road in json.loads((HERE/'map_compiled.json').read_text('utf8'))['roads']:
    major=road['w']>=8
    gap=18 if major else 71
    distance=(road['id']%gap)+2
    for a,b in zip(road['p'],road['p'][1:]):
        L=math.hypot(b[0]-a[0],b[1]-a[1])
        while L>0 and distance<=L:
            x,y,h=[i+(j-i)*distance/L for i,j in zip(a,b)]
            if h<220:
                lamps.append([round(x),round(h+6),-round(y),int(major)])
            distance+=gap
        distance-=L
assert len(roads)==len(ids) and len(sheds)==3
write(WEB/'otaru_funami.json',dict(traceWidths=traceWidths,deck=deck,lamps=lamps,lots=lots,paths=paths,towers=towers,distant=distant,traces=traces,wood=wood,bench=bench,platforms=platforms,tones=json.loads((HERE/"funami_roofs.json").read_text()),profile=profile,streets=roads,plots=plots,sheds=sheds,rail=rail,lanes=lanes,gardens=gardens))
print('buildings',len(plots),'rail segments',len(rail),'side streets',len(lanes),'garden placements',len(gardens))
