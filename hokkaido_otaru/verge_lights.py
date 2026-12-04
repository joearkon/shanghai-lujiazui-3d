"""Scenic fixtures registered to the model's road edges, not surveyed lamp positions."""
import math
from shapely.geometry import Point,Polygon,LineString,box
from shapely.strtree import STRtree

def place(data,houses,banks):
    area=box(-3260,1240,-1212,3288)
    border=area.buffer(15)
    roads=[];obstacles=[]
    for road in data["roads"]:
        q=LineString([(x,-z) for x,z,h in road['p']])
        if not border.intersects(q):continue
        w=road['w']
        obstacles.append(q.buffer(.5*w+.34))
        if w>=4 and min(p[2] for p in road['p'])<220:
            roads.append((w,road['id'],q))
    for b in data['buildings']:
        p=Polygon([(x,-y) for x,y in b['p']])
        if border.intersects(p):obstacles.append(p.buffer(.96))
    for x,z,a,w,l,*_ in houses:
        c,s=math.cos(a),math.sin(a)
        obstacles.append(Polygon([(x+u*c+v*s,z-u*s+v*c)
            for u,v in [(-w/2,-l/2),(-w/2,l/2),(w/2,l/2),(w/2,-l/2)]]).buffer(.95))
    avoid=STRtree(obstacles)
    verges=STRtree([LineString(q) for q in banks])
    lamps=[];audit=[]
    for w,ident,line in sorted(roads,key=lambda item:-item[0]):
        major=w>=8
        gap=30 if major else 65
        t=ident%gap+4
        side=1 if ident%2 else -1
        while t<line.length:
            placed=False
            for off in [0,-3,3,-6,6]:
                d=t+off
                if not 1<d<line.length-1:continue
                a,b,mid=[line.interpolate(d+j) for j in [-1,1,0]]
                angle=math.atan2(b.y-a.y,b.x-a.x)
                for k in (side,-side):
                    dx,dz=-math.sin(angle)*k,math.cos(angle)*k
                    r=w*.52+.63
                    x,z=round(mid.x-dx*r,2),round(mid.y-dz*r,2)
                    P=Point(x,z)
                    if not area.contains(P) or math.hypot(x+2164,z-2140)<89:continue
                    if len(avoid.query(P,predicate="intersects")):continue
                    # Snowbank breaks include driveways and front door paths.
                    if math.hypot(x+2164,z-2193)<333 and not len(verges.query(P,predicate="dwithin",distance=.24)):continue
                    if any((x-u)**2+(z-v)**2<22**2 for u,v,*_ in lamps):continue
                    if abs(line.distance(P)-r)>.11:continue
                    lamps.append([x,z,round(dx,4),round(dz,4),int(major)])
                    if ident==151608244:audit.append((x,z,round(line.distance(P)-w/2,3)))
                    side=-k
                    placed=True
                    break
                if placed:break
            t+=gap+2.37*math.sin(ident+t*.32)
    print(len(lamps),"verge posts; station approach (x, z, edge offset m)",audit)
    assert len(audit)>=7
    return lamps
