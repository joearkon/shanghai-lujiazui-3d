"""Run with Blender -b tengu_master.blend --python-exit-code 1 --python ... .
Check the generated window strips against walls, links and roof slabs in metres.
"""
import bpy
from mathutils import Vector

def islands(name):
    obj=bpy.data.objects["Summit_"+name]
    data=obj.data
    links=[[] for v in data.vertices]
    for edge in data.edges:
        a,b=edge.vertices
        links[a].append(b)
        links[b].append(a)
    seen=set()
    for i in range(len(links)):
        if i in seen: continue
        group=[i]
        seen.add(i)
        for j in group:
            for k in links[j]:
                if k not in seen:
                    group.append(k)
                    seen.add(k)
        axes=list(zip(*(data.vertices[j].co[:] for j in group)))
        lo=Vector(list(map(min,axes)))
        hi=Vector(list(map(max,axes)))
        yield lo,hi,hi-lo

mass=[(name,lo,hi) for name in ['Tile','Basalt','Joint','Fascia','Powder']
      for lo,hi,span in islands(name) if min(span.x,span.y)>1.35 and span.z>.09]
tested=0
for l,r,size in islands('Glaze'):
    if size.z<1: continue
    tested+=1
    for name,lo,hi in mass:
        depth=min(min(b,d)-max(a,c) for a,b,c,d in zip(l,r,lo,hi))
        assert depth<.025, (l,r,name,lo,hi,depth)
assert tested>=15
print("Checked",tested,"window strips against",len(mass),"solid volumes.")
