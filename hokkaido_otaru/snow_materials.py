"""Tileable, unlit PBR maps: powder grain and old Sapporo soft-stone masonry."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
WEB=Path(r'D:\AI\gemini\shanghai_lujiazui_3towers\web_viewer');OUT=WEB/'tex';OUT.mkdir(exist_ok=True)
rng=np.random.default_rng(774)
n=256;y,x=np.mgrid[:n,:n]
grain=rng.random((n,n))
coarse=np.array(Image.fromarray((rng.random((32,32))*255).astype('uint8')).resize((n,n),Image.Resampling.BICUBIC))/255
height=coarse*.55+grain*.04
dy,dx=np.gradient(height);norm=np.stack([-dx*1.4,-dy*1.4,np.ones((n,n))],-1);norm/=np.linalg.norm(norm,axis=2,keepdims=True)
Image.fromarray(((norm*.5+.5)*255).astype('uint8')).save(OUT/'otaru_snow_normal.png',optimize=True)
Image.fromarray((205+coarse*35).astype('uint8')).save(OUT/'otaru_snow_rough.png',optimize=True)
row=y//32;xx=(x+(row%2)*32)%64;mortar=(y%32<2)|(xx<2)
stone=115+coarse*28+grain*5;stone[mortar]=71
rgb=np.stack([stone*1.04,stone*1.015,stone*.94],-1)
Image.fromarray(np.clip(rgb,0,255).astype('uint8')).save(OUT/'otaru_stone_albedo.png',optimize=True)
h=np.where(mortar,.1,.55+coarse*.08);dy,dx=np.gradient(h);norm=np.stack([-dx*2,-dy*2,np.ones((n,n))],-1);norm/=np.linalg.norm(norm,axis=2,keepdims=True)
Image.fromarray(((norm*.5+.5)*255).astype('uint8')).save(OUT/'otaru_stone_normal.png',optimize=True)
print('Baked snow and stone PBR image maps.')
