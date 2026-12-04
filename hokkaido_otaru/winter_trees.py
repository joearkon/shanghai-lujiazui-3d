"""Branch topology shared by the Blender model and the distant winter atlas."""
from pathlib import Path
import math, random
H=Path(__file__).resolve().parent
W=H.parent/'web_viewer'
def skeleton(seed):
    r=random.Random(seed); limbs=[]
    def grow(p,az,tilt,length,width,order):
        steps=[10,5,3,2,1,1][order]; pts=[p]; ts=[]
        for i in range(steps):
            az+=r.uniform(-.35,.35)
            tilt=max(.03,tilt+r.uniform(-.18,.13)-(.10 if order==1 else 0))
            ts.append((az,tilt))
            v=[math.sin(tilt)*math.cos(az),math.sin(tilt)*math.sin(az),math.cos(tilt)]
            p=tuple(c+a*length/steps for c,a in zip(p,v))
            pts.append(p)
        radii=[width*(1-.91*(i/steps)**1.18)+.006 for i in range(steps+1)]
        limbs.append((pts,radii,order))
        for j in range([13,5,3,3,2,0][order]):
            f=(.26+.63*(j+r.random())/13) if order==0 else (.28+.61*(j+r.random())/[1,5,3,3,2][order])
            k=int(f*steps);frac=f*steps-k
            anchor=tuple(a+(b-a)*frac for a,b in zip(pts[k],pts[k+1]))
            yaw,pitch=ts[k]
            if order==0:
                yaw=2.398*j+r.uniform(-.7,.7)
                pitch=r.uniform(.86,1.39)-.37*f
                if j==0 or j==3:pitch=.54
                n=length*(.62*(1-f)**.56+.07)*r.uniform(.84,1.18)
            else:
                yaw+=(-1 if j%2 else 1)*r.uniform(.45,1.22)
                pitch=max(.2,pitch+r.uniform(-.43,.40))
                n=length*(1-f*.44)*r.uniform(.42,.84)
            grow(anchor,yaw,pitch,n,width*(.57-.28*f),order+1)
    grow((0,0,-1),0,.065,13.7,.255,0)
    return limbs
def atlas():
    from PIL import Image,ImageDraw
    import numpy as np
    from scipy.ndimage import distance_transform_edt
    # Orthographic projection at 3x resolution. Colour bleed into alpha-zero texels
    # prevents dark fringes when WebGL generates the smaller mip levels.
    for seed in [31,87]:
        scale=100;im=Image.new('RGBA',(1600,1700));draw=ImageDraw.Draw(im)
        limbs=skeleton(seed)
        def xy(p):return (int(800+p[0]*scale),int(1600-p[2]*scale))
        for pts,rad,level in sorted(limbs,key=lambda l:-sum(p[1] for p in l[0])/len(l[0])):
            for j,(a,b) in enumerate(zip(pts,pts[1:])):
                h=((b[0]-a[0])**2+(b[1]-a[1])**2)**.5/math.dist(a,b)
                w=max(2,round(scale*(rad[j]+rad[j+1])))
                color=[(80,69,67),(98,84,79),(114,100,90),(130,119,111),(162,152,148),(180,175,171)][level]
                x,y=xy(a);u,v=xy(b)
                draw.line((x,y,u,v),color+(255,),w)
                if .30<h or level>2:
                    s=max(1,round(w*.51*h+2.6*h))
                    off=int(w*.33)
                    draw.line((x,y-off,u,v-off),(226,231,238,255),s)
                elif w>=8:draw.line((x-w//4,y,u-w//4,v),(158,149,138,255),w//5)
        arr=np.asarray(im.resize((512,544),Image.Resampling.LANCZOS)).copy()
        empty=arr[:,:,3]<5;dist,coords=distance_transform_edt(empty,return_indices=True)
        arr[empty,:3]=arr[tuple(coords[:,empty])][:,:3]
        arr[dist>4,:3]=[168,160,158]
        Image.fromarray(arr).save(W/f'tex/tengu_twigs_{seed}.png',optimize=True)
def blender():
    import bpy,bmesh
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system='METRIC'
    m=bpy.data.materials.new('Snow resting on bark');m.use_nodes=True
    color=m.node_tree.nodes.new('ShaderNodeVertexColor');color.layer_name='Winter'
    bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.82
    m.node_tree.links.new(color.outputs['Color'],bs.inputs['Base Color'])
    for seed in [31,87]:
        verts=[];colors=[];faces=[];rng=random.Random(seed)
        for pts,rad,level in skeleton(seed):
            if level>=5:continue
            n=8 if level==0 else 5 if level<3 else 3
            if level==3:pts=[pts[0],pts[-1]];rad=[rad[0],rad[-1]]
            axis=Vector(pts[-1])-Vector(pts[0]);axis.normalize()
            top=Vector((0,0,1)) if level else Vector((.5,.87,0))
            side=axis.cross(top).normalized();top=side.cross(axis).normalized()
            base=len(verts)
            for t,(p,r) in enumerate(zip(pts,rad)):
                frost=max(0,top.z-.07)*rng.uniform(.78,1.18)
                for k in range(n):
                    ang=k*math.tau/n;c=math.cos(ang);s=math.sin(ang)
                    snowy=(c>.04 and frost>.12 and level>0)
                    rime=frost*(.044+r*.30) if snowy else 0
                    v=Vector(p)+side*(r+.43*rime)*s+top*(r+rime)*c
                    verts.append(tuple(v))
                    brown=(.15,.104,.075) if level<2 else (.32,.27,.23) if level<3 else (.56,.51,.49)
                    tint=(.89,.93,1) if snowy else brown
                    jitter=rng.uniform(.76,1.08)
                    colors.append((*[min(1,x*jitter) for x in tint],1))
                if t:
                    for k in range(n):
                        a=base+n*t+k;b=base+n*t+(k+1)%n
                        faces.append((a-n,b-n,b,a))
            faces.append(tuple(reversed(range(base,base+n))))
            faces.append(tuple(range(len(verts)-n,len(verts))))
        me=bpy.data.meshes.new('Winter branches');me.from_pydata(verts,[],faces);me.update()
        layer=me.color_attributes.new(name='Winter',type='BYTE_COLOR',domain='POINT')
        for v,col in zip(layer.data,colors):v.color=col
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        uv=bm.loops.layers.uv.new('Bark metres')
        for f in bm.faces:
            ax=max(range(3),key=lambda i:abs(f.normal[i]))
            for l in f.loops:l[uv].uv=(l.vert.co[(ax+1)%3],l.vert.co[(ax+2)%3])
        assert all(e.is_manifold for e in bm.edges)
        bm.to_mesh(me);bm.free()
        for f in me.polygons:f.use_smooth=True
        ob=bpy.data.objects.new('Rime_'+str(seed),me);me.materials.append(m)
        bpy.context.collection.objects.link(ob);ob.location.x=16 if seed==87 else 0
    bpy.ops.wm.save_as_mainfile(filepath=str(H/'winter_branches.blend'))
    for ob in bpy.context.scene.objects:ob.location.x=0
    bpy.ops.export_scene.gltf(filepath=str(W/'otaru_branches.glb'),export_texcoords=False,
        export_draco_mesh_compression_enable=True,export_draco_position_quantization=14)
if __name__=='__main__':
    import sys
    if 'bpy' in sys.modules:blender()
    else:atlas()
