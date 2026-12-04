"""Local ski relief and continuous ploughed roads. All widths in metres."""
from pathlib import Path
import json,math,random
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from shapely.geometry import LineString,box
H=Path(__file__).resolve().parent
W=H.parent/'web_viewer'
data=json.loads((H/'map_compiled.json').read_text('utf8'))
land=json.loads((W/'otaru_slopes.json').read_text())
# Oversampled, round joins. R=ploughed width, G=compacted tire paths, B=piste.
bbox=box(-2760,-3000,-1800,-1800)
size=(3840,4800)
road,wheels,piste=[Image.new('L',size) for i in range(3)]
def band(im,obj,v):
    if obj.is_empty:return
    if obj.geom_type!='Polygon':
        for sub in obj.geoms:band(im,sub,v)
        return
    def uv(points):return [((x+2760)*4,(-y-1800)*4) for x,y in points]
    d=ImageDraw.Draw(im);d.polygon(uv(obj.exterior.coords),v)
    for ring in obj.interiors:d.polygon(uv(ring.coords),0)
for item in data['roads']:
    ln=LineString([p[:2] for p in item['p']]);w=item['w']
    if not ln.intersects(bbox):continue
    band(road,ln.buffer(w*.52),245 if w>3 else 136)
    if w>3:
        for offset in ([-2.14,-.71,.71,2.14] if w>=6 else [-.75,.75]):
            track=ln.parallel_offset(abs(offset),'left' if offset>=0 else 'right')
            band(wheels,track.buffer(.26),222)
for points in land['pistes']:
    band(piste,LineString([(x,-z) for x,z in points]).buffer(19),255)
Image.merge('RGB',[im.filter(ImageFilter.GaussianBlur(s)).resize((1920,2400),Image.Resampling.LANCZOS) for im,s in [(road,1.3),(wheels,.6),(piste,14)]]).save(W/'tex/tengu_lanes.png')
# Individual turns with drift, stops, different radii and crossed lines. 
# Heights include compacted snow and the raised spray just outside each cut.
height=np.full((4096,1024),128,dtype=np.float32)
s=np.arange(4096)[:,None]*682/4096.
idx=np.arange(4096)[:,None]
rnd=random.Random(25)
for i in range(18):
    phase=rnd.random()*7
    x=rnd.uniform(-21,21)+rnd.uniform(1.2,6)*np.sin(s*rnd.uniform(.016,.043)+phase)
    x+=rnd.uniform(2,6.3)*np.sin(s*rnd.uniform(.078,.245)+1.9*np.cos(s*.042+phase)+phase)
    strength=rnd.uniform(.56,1.0)*np.clip(.78+.65*np.sin(s*.033+phase),.16,1)
    width=.116 if i%4 else .24
    for delta in ([-.185,.185] if i%4 else [0]):
        pos=(x+delta+40)*12.8
        at=np.clip(np.floor(pos).astype(int)+np.arange(-10,11),0,1023)
        dist=(at-pos)/12.8/np.sqrt(1+np.gradient(x[:,0],682/4096)[:,None]**2)
        trough=np.exp(-(dist/width)**2)
        lip=np.exp(-((np.abs(dist)-width*1.7)/.091)**2)
        height[idx,at]+=strength*(lip*37-99*trough)
Image.fromarray(np.clip(height,0,255).astype('uint8')).save(W/'tex/tengu_carves.png')
