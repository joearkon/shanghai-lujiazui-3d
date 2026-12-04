"""Sample roof interiors on GSI seamlessphoto z18; image colour is a guide, not a material label."""
import numpy as np
from shapely.geometry import Polygon
from shapely import contains_xy
from PIL import Image
from pathlib import Path
import json
im=np.asarray(Image.open('qa_otaru/funami/gsi/corridor.jpg'))
p=Path("web_viewer/otaru_funami.json")
d=json.loads(p.read_text("utf8"))
tones={}
for key,_,ring in d["plots"]:
 core=Polygon(ring).buffer(-1.1)
 if core.is_empty:continue
 a,b,x,y=core.bounds
 if a<=-245 or b<=-476 or x>=721 or y>=711:continue
 i,j=np.meshgrid(np.arange(int(a*2),int(x*2)),np.arange(int(b*2),int(y*2)))
 mask=contains_xy(core,i/2,j/2)
 if mask.sum()<23:continue
 r,g,b=np.median(im[j[mask]+952,i[mask]+490],axis=0)
 tones[str(key)]="red" if r-g>13 else "blue" if b-r>17 else "green" if g-r>11 else "light" if r>161 else "dark"
d["tones"]=tones
for f,v in [(p,d),(Path('hokkaido_otaru/funami_roofs.json'),tones)]:f.write_text(json.dumps(v,separators=(',',':')),'utf8')
print("roof colour samples",len(tones),"service zones",len(d["deck"]))
