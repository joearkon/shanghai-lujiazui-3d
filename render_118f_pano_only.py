"""Fast 25-second rebuild + 4K 360-deg 118F Observation Deck Panorama re-render with dark velvety Huangpu River."""
import json
import os
import sys
import bpy

sys.path.insert(0, r"D:\AI\gemini\shanghai_lujiazui_3towers")
import build_master_scene as BMS
import render_extra_angles_and_export as RAE

with open(BMS.OSM_JSON, "r", encoding="utf-8") as f:
    osm = json.load(f)

scene = BMS.reset_scene()
BMS.setup_cycles_optix(scene, samples=72)
BMS.setup_world_and_lights(scene)
BMS.setup_compositor_53(scene)

three = BMS.build_all_three_towers(osm["landmarks"])
BMS.build_all_city_and_landmarks(osm, three["mats"]["beacon"])
BMS.build_dynamic_cloud_sea()
cams = BMS.build_cameras(osm["landmarks"])
cam_top, cam_cloud, cam_118f = RAE.add_extra_cameras(osm["landmarks"])
RAE.ensure_clean_uvs_for_export()
bpy.ops.wm.save_as_mainfile(filepath=BMS.BLEND_OUT)

# Hide Shanghai Tower shell so 118F observation deck gets unobstructed 360 view!
sh_root = bpy.data.objects.get("Hero_ShanghaiTower_Root")
hidden = []
if sh_root:
    for obj in bpy.data.objects:
        if obj.parent == sh_root:
            obj.hide_render = True
            hidden.append(obj)

scene.camera = cam_118f
scene.render.resolution_x = 4096
scene.render.resolution_y = 2048
scene.cycles.samples = 72
scene.view_settings.exposure = -0.30
scene.frame_set(185)
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 94
pano_out = os.path.join(RAE.WEB_DIR, "pano_118f_shanghai_tower.jpg")
scene.render.filepath = pano_out
print(f"Rendering upgraded 4K 118F Panorama -> {pano_out} ...")
bpy.ops.render.render(write_still=True)

for obj in hidden:
    obj.hide_render = False
print("DONE! 4K 118F Panorama updated:", pano_out)
