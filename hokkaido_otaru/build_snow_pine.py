"""Standalone snow-laden Yezo spruce: curved alpha boughs, radial crown normals, tapered wood."""
import bpy,bmesh,math,random,sys
from pathlib import Path
from mathutils import Vector
HERE=Path(__file__).resolve().parent;WEB=HERE.parent/'web_viewer';rng=random.Random(291)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system='METRIC'
col=bpy.data.collections.new('ASSET_SnowPine');bpy.context.scene.collection.children.link(col)
def material(n,c):
    m=bpy.data.materials.new(n);p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.94;return m
bark=material('OT_PineBark',(.16,.13,.11));fol=material('OT_SnowPineBough',(.4,.55,.5));fol.surface_render_method='DITHERED';fol.use_backface_culling=False
image=bpy.data.images.load(str(WEB/'tex/snow_pine_alpha.png'));image.pack();tex=fol.node_tree.nodes.new('ShaderNodeTexImage');tex.image=image;p=next(n for n in fol.node_tree.nodes if n.type=='BSDF_PRINCIPLED');fol.node_tree.links.new(tex.outputs['Color'],p.inputs['Base Color']);fol.node_tree.links.new(tex.outputs['Alpha'],p.inputs['Alpha'])
verts=[];faces=[]
def branch(a,b,r1,r2,n=5):
    a,b=Vector(a),Vector(b);d=(b-a).normalized();s=d.cross(Vector((0,1,0))).normalized();q=d.cross(s);start=len(verts)
    for pos,r in [(a,r1),(b,r2)]:
        for j in range(n):verts.append(tuple(pos+(s*math.cos(j*math.tau/n)+q*math.sin(j*math.tau/n))*r))
    for j in range(n):k=(j+1)%n;faces.append((start+j,start+k,start+n+k,start+n+j))
    faces.append(tuple(start+i for i in reversed(range(n))));faces.append(tuple(start+n+i for i in range(n)))
branch((0,0,0),(0,0,9.4),.23,.015,8)
for tier in range(9):
    z=1.4+tier*.8;rad=2.7*(1-tier/10)
    for j in range(7):
        a=j*math.tau/7+tier*.59;end=(math.cos(a)*rad,math.sin(a)*rad,z-.4);branch((0,0,z),end,.055*(1-tier/12),.008)
me=bpy.data.meshes.new('SM_PineWood');me.from_pydata(verts,[],faces);me.materials.append(bark);me.update();wood_uv=me.uv_layers.new()
for poly in me.polygons:
    tangent=Vector((-poly.normal.y,poly.normal.x,0))
    if tangent.length>0:tangent.normalize()
    for li in poly.loop_indices:
        v=me.vertices[me.loops[li].vertex_index].co;wood_uv.data[li].uv=(v.x,v.y) if abs(poly.normal.z)>.6 else (v.dot(tangent),v.z)
ob=bpy.data.objects.new('SM_PineWood',me);col.objects.link(ob)
vs=[];fs=[];uvs=[]
for tier in range(10):
    z=1.5+tier*.75;rad=2.9*(1-tier/11)
    for j in range(16):
        a=j*math.tau/16+tier*.67+rng.uniform(-.1,.1);direction=Vector((math.cos(a),math.sin(a),-rng.uniform(.19,.38)));side=Vector((-math.sin(a),math.cos(a),rng.uniform(-.22,.22)));origin=Vector((math.cos(a)*rad*.27,math.sin(a)*rad*.27,z+j*.027));length=rad*.85;width=rad*.9
        # Two adjacent middle-crown boughs need a physical air gap under their snow.
        if tier==4 and j==10:origin.z+=.045
        # Curved 2x1 bough with sagging tip and raised snowy midrib.
        start=len(vs)
        for t in [0,.5,1]:
            for s in [-.5,.5]:
                v=origin+direction*(t*length)+side*(s*width*(1-.6*t));v.z+=.18*math.sin(t*math.pi)-.22*t*t;vs.append(tuple(v));uvs.append((s+.5,t))
        fs.extend([(start,start+1,start+3,start+2),(start+2,start+3,start+5,start+4)])
mesh=bpy.data.meshes.new('SM_PineAlphaBoughs');mesh.from_pydata(vs,[],fs);mesh.materials.append(fol);uv=mesh.uv_layers.new()
for poly in mesh.polygons:
    poly.use_smooth=True
    for li in poly.loop_indices:uv.data[li].uv=uvs[mesh.loops[li].vertex_index]
normals=[]
for v in mesh.vertices:normals.append(tuple((v.co-Vector((0,0,4.7))).normalized()))
mesh.normals_split_custom_set_from_vertices(normals)
ob=bpy.data.objects.new('SM_PineAlphaBoughs',mesh);col.objects.link(ob)
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'snow_pine_master.blend'))
bpy.ops.export_scene.gltf(filepath=str(WEB/'snow_pine_hero.glb'),export_format='GLB',export_draco_mesh_compression_enable=True,export_draco_mesh_compression_level=6,export_draco_position_quantization=14,export_draco_normal_quantization=9,export_draco_texcoord_quantization=10,export_normals=True)
print('PINE_BYTES',(WEB/'snow_pine_hero.glb').stat().st_size)
