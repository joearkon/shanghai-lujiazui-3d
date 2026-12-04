import os,sys,json,math,concurrent.futures,requests
from io import BytesIO
from PIL import Image,ImageDraw
from pathlib import Path
sys.path.insert(0,os.path.abspath("hokkaido_otaru"))
from geography import tilexy,unproject
cache=Path("qa_otaru/funami/gsi");cache.mkdir(parents=True,exist_ok=True)
C=1/math.sqrt(1.121801)
def coord(u,v):
 return tuple(256*q for q in tilexy(*unproject(-970+C*(u+.349*v),63+C*(.349*u-v)),18))
a,b=coord(-245,-476);x0=int(a/256); y0=int(coord(722,-476)[1]/256)
a,b=coord(722,712);x1=int(a/256);y1=int(coord(-245,712)[1]/256)
def fetch(pair):
 x,y=pair;f=cache/f'{x}_{y}.jpg'
 if not f.exists():
  r=requests.get(f'https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/18/{x}/{y}.jpg',timeout=18);r.raise_for_status();f.write_bytes(r.content)
 return Image.open(f),((x-x0)*256,(y-y0)*256)
img=Image.new("RGB",((x1-x0+1)*256,(y1-y0+1)*256))
with concurrent.futures.ThreadPoolExecutor(4) as pool:
 for tile,xy in pool.map(fetch,[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]):img.paste(tile,xy)
def px(u,v):
 x,y=coord(u,v);return (x-x0*256,y-y0*256)
a,b=px(-245,-476);c,d=px(-244,-476);e,f=px(-245,-475)
im=img.transform((1934,2376),Image.Transform.AFFINE,((c-a)/2,(e-a)/2,a,(d-b)/2,(f-b)/2,b),Image.Resampling.BICUBIC)
im.save(cache/'corridor.jpg',quality=96)
