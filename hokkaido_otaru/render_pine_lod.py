import bpy,math
from pathlib import Path
from mathutils import Vector
HERE=Path(__file__).resolve().parent;WEB=HERE.parent/'web_viewer'
bpy.ops.wm.open_mainfile(filepath=str(HERE/'snow_pine_master.blend'))
s=bpy.context.scene;s.render.engine='BLENDER_EEVEE';s.render.resolution_x=256;s.render.resolution_y=384;s.render.resolution_percentage=100;s.render.film_transparent=True
s.world=bpy.data.worlds.new('PineSky');s.world.use_nodes=True;bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs['Color'].default_value=(.45,.64,.85,1);bg.inputs['Strength'].default_value=.7
ld=bpy.data.lights.new('WinterSun','SUN');ld.energy=2;lo=bpy.data.objects.new('WinterSun',ld);s.collection.objects.link(lo);lo.rotation_euler=(math.radians(30),math.radians(-20),math.radians(-25))
cd=bpy.data.cameras.new('PinePortrait');ca=bpy.data.objects.new('PinePortrait',cd);s.collection.objects.link(ca);ca.location=(11,-18,7);ca.rotation_euler=(Vector((0,0,4.7))-ca.location).to_track_quat('-Z','Y').to_euler();cd.type='ORTHO';cd.ortho_scale=10.5;s.camera=ca
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.filepath=str(WEB/'tex/snow_pine_lod.png');bpy.ops.render.render(write_still=True)
