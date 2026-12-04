import json
import numpy as np
from shapely import STRtree, points
from shapely.geometry import LineString,Polygon
d=json.load(open('web_viewer/otaru_funami.json'))
w=np.array(d['wood'])
for label,objs,offset in [('rail',[LineString(p) for _,p in d['rail']],2),('station neighborhood',[Polygon(p) for _,_,p in d['plots']],.9),('outer ring',[Polygon(p) for _,p in d['distant']],.5)]:
 hits=STRtree(objs).query(points(w[:,:2]),predicate='dwithin',distance=w[:,2]*.435+offset)[0]
 print(label,len(hits),'crown overlaps')
 assert not len(hits)
