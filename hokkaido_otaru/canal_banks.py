"""Rebuild the canal and Sakaimachi neighbourhood from the city's compiled OSM and GSI data."""
from pathlib import Path
import json, math
from shapely.geometry import LineString,Polygon,Point
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely.affinity import affine_transform
from shapely.geometry import box
root=Path(__file__).resolve().parents[1]
a=json.loads((root/'hokkaido_otaru/map_compiled.json').read_text('utf8'))
canal=LineString([(x,z) for x,_,z in json.loads((root/'web_viewer/otaru_canal_path.json').read_text())])
river=LineString([canal.interpolate(i) for i in range(0,660,2)])
street=next(r for r in a['roads'] if r['id']==205065353)
pts=[[x,-z,h] for x,z,h in street['p']]
walk=LineString([p[:2] for p in pts])
region=unary_union([river.buffer(234,cap_style=2),Point(103,69).buffer(166),walk.buffer(94)]).difference(canal.buffer(30).difference(river.buffer(35,cap_style=2)))
region=region.intersection(box(-417,-758,564,862))
print(region.geom_type, region.bounds,walk.length)
features=[(91,32,2.38,24,15),(-101,-204,-2.70,19,8),(375,450,1.99,24,18),(398,517,1.904,24,7),(417.2,579,1.703,24,17),(-47.6,-197.1,2.011,24,32)]
lots=[affine_transform(box(-w,-d,w,2.7), [math.cos(r),math.sin(r),-math.sin(r),math.cos(r),x,z]) for x,z,r,w,d in features]
# Preserve the manually built frontage, towpath and warehouse corridor.
excluded=unary_union([*lots,river.buffer(34,cap_style=2),walk.buffer(5.1)])
def rnd(p):return [[round(v,2) for v in q] for q in p]
def ring(p):return rnd(list(p.exterior.coords)[:-1])
def polys(p):
 if p.geom_type=='Polygon':yield p
 elif hasattr(p,'geoms'):
  for q in p.geoms:yield from polys(q)
roads=[];lines=[]
for r in a['roads']:
 if len(r['p'])<2:continue
 ln=LineString([(x,-z) for x,z,h in r['p']])
 if not ln.intersects(region):continue
 if r['w']>=4:lines.append(ln)
 roads.append([r['w'],rnd(ln.simplify(.18).coords),r['id']])
buildings=[];covered=[]
for b in a['buildings']:
 poly=Polygon([(x,-z) for x,z in b['p']]).buffer(0)
 if not poly.intersects(region):continue
 rem=poly.intersection(region).difference(excluded)
 for pp in polys(rem):
  if pp.area<27 or pp.buffer(-1.63).is_empty:continue
  coords=ring(pp.simplify(.24))
  nearest=walk if pp.distance(walk)<19 else min(lines,key=lambda q:q.distance(pp.centroid))
  spot=nearest.interpolate(nearest.project(pp.centroid))
  buildings.append([b['id'],coords,round(b['h'],2),b['name'],b['roof'],rnd(spot.coords)[0]])
  covered.append(pp)
# Fill gaps on the shopping street only where the inventory leaves room.
avoid=unary_union([excluded,*covered,*[l.buffer(2.7) for l in lines]])
for i in range(9,int(walk.length)-6,10):
 q=walk.interpolate(i);b=walk.interpolate(i+3);dist=q.distance(b);dx,dz=(b.x-q.x)/dist,(b.y-q.y)/dist
 for sign in [-1,1]:
  pp=affine_transform(box(-4.55,6.93,4.55,15.1),[dx,dz*sign,dz,-dx*sign,q.x,q.y])
  if not pp.intersects(avoid):
   buildings.append([-i*2+(sign==1),ring(pp),[5.8,7.2,6.24][i%3],'',True,rnd(q.coords)[0]])
   covered.append(pp)
lamps=[];parking=[];occupied=unary_union([*covered,excluded])
for j,(width,path,key) in enumerate(roads):
 if width<4.3:continue
 ln=LineString(path)
 for i in range(13,int(ln.length)-6,28):
  p=ln.interpolate(i);b=ln.interpolate(i+1);d=p.distance(b)
  if d<.04 or not region.contains(p) or river.distance(p)<44:continue
  dx,dz=(b.x-p.x)/d,(b.y-p.y)/d
  for side in [1,-1]:
   l=(width*.5+.41)*side;q=Point(p.x+dz*l,p.y-dx*l)
   if q.distance(occupied)>.36 and all(q.distance(Point(m[:2]))>13 for m in lamps):
    lamps.append([round(q.x,2),round(q.y,2),round(-dz*side,3),round(dx*side,3)])
   if key!=205065353 and q.distance(occupied)>5.63 and (i+j)%4==0:
    parking.append([round(q.x+dx*3.83,2),round(q.y+dz*3.83,2),dx,dz])
out=dict(buildings=buildings,roads=roads,street=pts,lamps=lamps,parking=parking,region=[ring(p) for p in polys(region)])
# Small paved or planted forecourts in gaps between building outlines.
# Test the full rectangle so steps, rails and trees stay off roads and doorways.
occupied=unary_union([occupied,*(LineString(points).buffer(width*.5+1) for width,points,_ in roads),
                      *(Point(item[:2]).buffer(3.15) for item in parking),
                      *(Point(item[:2]).buffer(1) for item in lamps)])
from shapely.prepared import prep
blocked=prep(occupied)
courts=[]
for _,coords,_,_,_,_ in buildings:
 poly=Polygon(coords)
 for (x,z),(a,b) in zip(coords,coords[1:]+coords[:1]):
  length=math.hypot(a-x,b-z)
  if length<6:continue
  dx,dz=(a-x)/length,(b-z)/length
  midx,midz=(x+a)/2,(z+b)/2
  if poly.contains(Point(midx-dz*.2,midz+dx*.2)):dx,dz=-dx,-dz
  X,Z=midx-5.5*dz,midz+5.5*dx
  test=affine_transform(box(-3.5,-2.65,3.5,2.65),[dx,-dz,dz,dx,X,Z])
  if not region.contains(test) or blocked.intersects(test):continue
  if any(math.hypot(u-X,v-Z)<10 for u,v,_ in courts):continue
  courts.append((round(X,2),round(Z,2),round(math.atan2(-dz,dx),4)))
# Small off-street parking bays across the promenade.
bays=[]
reserved=[Point(x,z).buffer(4.8) for x,z,_ in courts]
for i in range(16,648,17):
 q=river.interpolate(i);b=river.interpolate(i+1)
 distance=q.distance(b)
 dx,dz=(b.x-q.x)/distance,(b.y-q.y)/distance
 for depth in (42,49,56):
  X,Z=q.x+depth*dz,q.y-depth*dx
  pad=affine_transform(box(-6,-3.08,6,3.08),[dx,-dz,dz,dx,X,Z])
  if blocked.intersects(pad) or any(t.intersects(pad) for t in reserved):continue
  bays.append([X,Z,dx,dz])
  reserved.append(pad)
  break
out['bays']=bays
print('parking courts',len(bays))
out['courts']=courts
print('forecourt candidates',len(courts))
print(len(buildings),len(roads),len(lamps),len(parking))
(root/'web_viewer/otaru_banks.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf8')
