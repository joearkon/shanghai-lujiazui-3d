"""Photographic Blender look-dev: winter sun/sky, powder PBR, real canal water and warm practicals."""
import bpy,bmesh,json,math,sys,random
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
HERE=Path(__file__).resolve().parent;WEB=HERE.parent/'web_viewer';OUT=HERE/'renders';OUT.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(HERE/'otaru_master.blend'))
s=bpy.context.scene;s.render.engine='BLENDER_EEVEE';s.render.resolution_x=1600;s.render.resolution_y=1000;s.render.resolution_percentage=100
try:s.eevee.use_raytracing=True
except AttributeError:pass
s.view_settings.view_transform='AgX';s.render.image_settings.file_format='PNG'
world=bpy.data.worlds.new('ENV_OtaruWinterSky');s.world=world
nt=world.node_tree;nt.nodes.clear();bg=nt.nodes.new('ShaderNodeBackground');out=nt.nodes.new('ShaderNodeOutputWorld');nt.links.new(bg.outputs[0],out.inputs['Surface'])
tex=nt.nodes.new('ShaderNodeTexSky');tex.sky_type='MULTIPLE_SCATTERING';tex.sun_disc=False;tex.sun_elevation=math.radians(8);tex.sun_rotation=math.radians(225);tex.altitude=30;nt.links.new(tex.outputs['Color'],bg.inputs['Color']);bg.inputs['Strength'].default_value=.055
ld=bpy.data.lights.new('ENV_WinterSun','SUN');ld.energy=1.6;ld.color=(1,.81,.67);ld.angle=math.radians(2);sun=bpy.data.objects.new('ENV_WinterSun',ld);s.collection.objects.link(sun);sun.rotation_euler=(math.radians(75),0,math.radians(225))
data=json.loads((HERE/'map_compiled.json').read_text(encoding='utf8'))
# Dedicated winter water with physical roughness and a tiny animated-style ripple normal.
wm=bpy.data.materials.new('M_OtaruCanalWater');p=next(n for n in wm.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(.008,.025,.04,1);p.inputs['Roughness'].default_value=.13;p.inputs['Metallic'].default_value=.05;p.inputs['IOR'].default_value=1.333
noise=wm.node_tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=2.8;noise.inputs['Detail'].default_value=2;bump=wm.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.16;bump.inputs['Distance'].default_value=.035;wm.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);wm.node_tree.links.new(bump.outputs['Normal'],p.inputs['Normal'])
vs=[Vector((x,y,-.7)) for x,y in data['canal'][:-1]];fs=[]
for tri in tessellate_polygon([vs]):fs.append([i if isinstance(i,int) else vs.index(i) for i in tri])
me=bpy.data.meshes.new('SM_RenderCanalWater');me.from_pydata(vs,[],fs);me.materials.append(wm);ob=bpy.data.objects.new('SM_RenderCanalWater',me);s.collection.objects.link(ob)
# Shared model rendered into atlas; combined forest cards avoid thousands of draw calls.
placements=json.loads((WEB/'otaru_trees.json').read_text());fv=[];ff=[];fuv=[]
for x,z,my,scale,a in placements:
    y=-my
    for angle in [a,a+math.pi/2]:
        dx,dy=math.cos(angle)*3.4*scale,math.sin(angle)*3.4*scale;start=len(fv);fv.extend([(x-dx,y-dy,z),(x+dx,y+dy,z),(x+dx,y+dy,z+10*scale),(x-dx,y-dy,z+10*scale)]);ff.append((start,start+1,start+2,start+3));fuv.extend([(0,0),(1,0),(1,1),(0,1)])
fm=bpy.data.materials.new('M_RenderSnowForest');fm.surface_render_method='DITHERED';p=next(n for n in fm.node_tree.nodes if n.type=='BSDF_PRINCIPLED');tn=fm.node_tree.nodes.new('ShaderNodeTexImage');tn.image=bpy.data.images.load(str(WEB/'tex/snow_pine_lod.png'));fm.node_tree.links.new(tn.outputs['Color'],p.inputs['Base Color']);fm.node_tree.links.new(tn.outputs['Alpha'],p.inputs['Alpha']);p.inputs['Roughness'].default_value=.95
mesh=bpy.data.meshes.new('SM_RenderForest');mesh.from_pydata(fv,[],ff);uv=mesh.uv_layers.new()
for po in mesh.polygons:
    for li in po.loop_indices:uv.data[li].uv=fuv[mesh.loops[li].vertex_index]
ob=bpy.data.objects.new('SM_RenderForest',mesh);s.collection.objects.link(ob);mesh.materials.append(fm)
# A small set of real warm practicals, never a giant orange floodlight.
lamps=json.loads((WEB/'otaru_lamps.json').read_text())
for i,(x,z,my) in enumerate(lamps[:28:3]):
    l=bpy.data.lights.new('LD_GasLamp_'+str(i),'POINT');l.energy=45;l.color=(1,.43,.12);l.shadow_soft_size=.18;o=bpy.data.objects.new(l.name,l);s.collection.objects.link(o);o.location=(x,-my,z+3.7)
cd=bpy.data.cameras.new('CAM_AsakusaWinter');cam=bpy.data.objects.new('CAM_AsakusaWinter',cd);s.collection.objects.link(cam);s.camera=cam;cd.lens=40;cd.clip_start=.2;cd.clip_end=20000;cam.location=(143,-54,12);cam.rotation_euler=(Vector((36,230,4))-cam.location).to_track_quat('-Z','Y').to_euler()
cd.dof.use_dof=True;cd.dof.focus_distance=150;cd.dof.aperture_fstop=8
# A frozen photographic exposure of powder drifting through the foreground.
rng=random.Random(351);basis=cam.rotation_euler.to_matrix();right=basis@Vector((1,0,0));up=basis@Vector((0,1,0));forward=basis@Vector((0,0,-1));pv=[];pf=[]
for i in range(950):
    d=rng.uniform(8,95);p=cam.location+forward*d+right*rng.uniform(-.5,.5)*d+up*rng.uniform(-.35,.35)*d;r=rng.uniform(.022,.055);start=len(pv)
    pv.extend([tuple(p+right*r),tuple(p+up*r),tuple(p-right*r),tuple(p-up*r)]);pf.append((start,start+1,start+2,start+3))
pm=bpy.data.materials.new('M_PowderSnowflakes');p=next(n for n in pm.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(.83,.91,1,1);p.inputs['Roughness'].default_value=.95;p.inputs['Emission Color'].default_value=(.7,.82,1,1);p.inputs['Emission Strength'].default_value=.025
me=bpy.data.meshes.new('SM_PhotographicPowder');me.from_pydata(pv,[],pf);me.materials.append(pm);o=bpy.data.objects.new('SM_PhotographicPowder',me);s.collection.objects.link(o)
s.render.filepath=str(OUT/'otaru_winter_day.png');bpy.ops.render.render(write_still=True)
# Blue hour is separately exposed; emission reads warm against cold sky and snow.
nt.links.remove(next(l for l in nt.links if l.to_node==bg and l.to_socket==bg.inputs['Color']));bg.inputs['Color'].default_value=(.10,.19,.36,1);bg.inputs['Strength'].default_value=.32;ld.energy=.25;ld.color=(.50,.67,1)
s.view_settings.exposure=.5;s.render.filepath=str(OUT/'otaru_winter_blue.png');bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'otaru_winter_lookdev.blend'))
print('WINTER_RENDERS',OUT)
