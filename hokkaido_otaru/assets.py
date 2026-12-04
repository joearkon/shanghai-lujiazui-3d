import random,math,urllib.request,tarfile,io
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
ROOT=Path(r'D:\AI\gemini\shanghai_lujiazui_3towers');WEB=ROOT/'web_viewer'
def texture():
    rng=random.Random(155);im=Image.new('RGBA',(256,256));d=ImageDraw.Draw(im)
    # Individual needle clusters with an irregular snow mantle, no green matte.
    for k in range(75):
        y=18+k*2.85;span=105*(1-y/290);x=128+rng.uniform(-8,8)
        for side in [-1,1]:
            ex=x+side*span;ey=y+rng.uniform(8,24)
            d.line((x,y,ex,ey),fill=(46,65,55,255),width=2)
            for j in range(16):
                t=j/16;px=x+(ex-x)*t;py=y+(ey-y)*t
                c=rng.choice([(52,77,65,255),(73,94,79,255),(38,63,53,255)])
                d.line((px,py,px+side*rng.uniform(3,9),py+rng.uniform(4,11)),fill=c,width=1)
            if k%3==0:
                for j in range(14):
                    t=j/15;px=x+(ex-x)*t;py=y+(ey-y)*t-2
                    r=rng.uniform(2,5);d.ellipse((px-r,py-r*.5,px+r,py+r*.5),fill=rng.choice([(217,230,240,255),(238,245,250,255),(172,196,217,255)]))
    # Four-pixel RGB color dilation preserves cutout alpha and avoids mip halos.
    alpha=im.getchannel('A');rgb=im.convert('RGB')
    for _ in range(4):
        expanded=rgb.filter(ImageFilter.MaxFilter(3));rgb=Image.composite(rgb,expanded,alpha)
    rgb.putalpha(alpha);(WEB/'tex').mkdir(exist_ok=True);rgb.save(WEB/'tex/snow_pine_alpha.png',optimize=True)
    print('pine texture',(WEB/'tex/snow_pine_alpha.png').stat().st_size,flush=True)
def vendor():
    out=WEB/'vendor/three';out.mkdir(parents=True,exist_ok=True)
    if (out/'build/three.module.js').exists() and (out/'LICENSE').exists():return
    with urllib.request.urlopen('https://registry.npmjs.org/three/-/three-0.169.0.tgz',timeout=40) as r:raw=r.read()
    with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as tf:
        for member in tf.getmembers():
            rel=member.name.removeprefix('package/')
            if not member.isfile() or not (rel=='LICENSE' or rel.startswith('build/') or rel.startswith('examples/jsm/')):continue
            if '..' in Path(rel).parts:raise ValueError('Unsafe package path')
            p=out/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(tf.extractfile(member).read())
    print('Three r169 vendored for local preview',flush=True)
if __name__=='__main__':texture();vendor()
