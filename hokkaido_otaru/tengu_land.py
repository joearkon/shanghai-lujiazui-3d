"""Otaru winter ground cover, from cached OSM ways and GSI DEM. R=forest G=road B=contact shade."""
from prepare_map import *
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import map_coordinates, gaussian_filter
import random
N=2048
def uv(p):return ((p[0]+4800)/2,(-704-p[1])/2)
compiled=json.loads((HERE/'map_compiled.json').read_text('utf8'))
raw=json.loads((HERE/'osm_otaru.json').read_text('utf8'))['elements']
ways=[e for e in raw if e['type']=='way' and len(e.get('geometry',[]))>=2]
hf=HeightField(json.loads((HERE/'terrain_grid.json').read_text()))
j,i=np.mgrid[0:N,0:N]
X,Y=i*2-4800,-704-2*j
height=map_coordinates(hf.values,[(Y-hf.y0)/60,(X-hf.x0)/60],order=1)
rng=np.random.default_rng(81)
v=gaussian_filter(rng.random((N,N)),21)
v=(v-v.mean())/v.std()
cover=Image.fromarray((np.clip((height-95+v*26)/70,0,1)*255).astype('uint8'))
road=Image.new('L',(N,N));ao=road.copy()
c,r,a=map(ImageDraw.Draw,[cover,road,ao])
for t in compiled['roads']:
    points=list(map(uv,t['p']));w=max(1,round(t['w']/2))
    r.line(points,255,width=w,joint='curve');c.line(points,0,width=w+11,joint='curve')
known={b['id'] for b in compiled['buildings']}
extra=[];lifts=[];pistes=[];steep=[]
anchors=compiled['manifest']['ropeway']
for e in ways:
    tags=e.get('tags',{})
    if not any(k in tags for k in ['aerialway','piste:type','building']):continue
    p=geometry(e);q=list(map(uv,p))
    if 'building' in tags and len(p)>=4:
        if not (-4200<p[0][0]<-600 and -4100<p[0][1]<-580):continue
        if min(math.dist(p[0],s[:2]) for s in anchors)<55:continue
        if e['id']==636165513:
            steep.append(dict(id=e['id'],outline=[[x,-y] for x,y in p[:-1]]))
        elif e['id'] not in known:
            shape=Polygon(p).buffer(0)
            if not 15<shape.area<2400:continue
            rect=list(shape.minimum_rotated_rectangle.exterior.coords)
            x,y=shape.centroid.coords[0]
            dx,dy=rect[1][0]-rect[0][0],rect[1][1]-rect[0][1]
            levels=tags.get('building:levels','2')
            h=int(levels)*3 if levels.isdigit() else 6
            z=[hf.at(*pt) for pt in rect[:4]]
            extra.append([round(n,3) for n in [x,-y,math.atan2(dy,dx),math.hypot(dx,dy),math.dist(rect[1],rect[2]),min(z)-3,max(z)+max(3,min(h,42))]])
        c.polygon(q,0);c.line(q,0,12);a.polygon(q,245);a.line(q,200,4)
    if 'piste:type' in tags or 'aerialway' in tags:
        w=22 if 'piste:type' in tags else 12
        if tags.get('aerialway')=='cable_car':
            # GSI seamless orthophotos show a treed strip under the upper cable,
            # with the snow field just west of it, opening out near the base.
            def ease(x,lo,hi):
                t=max(0,min(1,(x-lo)/(hi-lo)));return t*t*(3-2*t)
            for j in range(682):
                side=-31*ease(j,35,140)*(1-ease(j,485,615))
                center=(-2401.56+.34784*j+.93756*side,-2832.72+.93756*j-.34784*side)
                u0,v0=uv(center);r0=14.5+1.6*math.sin(j*.066)
                c.ellipse((u0-r0,v0-r0,u0+r0,v0+r0),0)
            w=10
        c.line(q,0,w,joint='curve')
        if tags.get('aerialway')=='chair_lift':lifts.append([[round(x,2),round(-y,2)] for x,y in p])
        if tags.get('piste:type')=='downhill':pistes.append([[round(x,2),round(-y,2)] for x,y in p])
for s in anchors:
    u,v=uv(s)
    c.ellipse((u-31,v-31,u+31,v+31),0);a.ellipse((u-9,v-8,u+9,v+8),175)
cover=cover.filter(ImageFilter.GaussianBlur(2.2))
Image.merge('RGB',(cover,road,ao.filter(ImageFilter.GaussianBlur(1.9)))).save(WEB/'tex/tengu_ground.png')
write(WEB/'otaru_slopes.json',dict(houses=extra,lifts=lifts,pistes=pistes,steep=steep))
# Winter birch canopy: tapered trunks, unequal branches, frosted upper edges.
im=Image.new('RGBA',(512,640));draw=ImageDraw.Draw(im)
rnd=random.Random(15)
def limb(x,y,l,heading,d):
    xx=x+math.sin(heading)*l;yy=y-math.cos(heading)*l
    w=max(1,int(l*.074))
    draw.line((x,y,xx,yy),(61,56,65,255),w)
    if w>=3:draw.line((x-1,y-1,xx-1,yy-1),(184,182,182,255),max(1,w//3))
    if not d:return
    for step in (0,-1,1):
        f=1 if step==0 else rnd.uniform(.48,.95)
        limb(x+(xx-x)*f,y+(yy-y)*f,l*rnd.uniform(.58,.79)*(1 if step==0 else .84),heading*.93+step*rnd.uniform(.38,.84)+rnd.uniform(-.17,.17),d-1)
for x,h in [(231,-.07),(262,.11),(280,.21)]:
    limb(x,640,rnd.uniform(149,181),h,7)
im=im.crop(im.getbbox());im.save(WEB/'tex/tengu_birch.png')
# Irregular enamel orange peel / rolled zinc / pane haze, single repeatable roughness field.
n=rng.random((256,256));s=gaussian_filter(n,5,mode='wrap')
Image.fromarray(np.clip(185+44*(n-.5)+(s-.5)*870,80,255).astype('uint8')).save(WEB/'tex/tengu_finish.png')
print(len(extra),'OSM infill houses',len(pistes),'piste segments',len(lifts),'lift lines')
