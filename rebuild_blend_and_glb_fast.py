import json
import sys
import bpy

sys.path.insert(0, r"D:\AI\gemini\shanghai_lujiazui_3towers")
import build_master_scene as BMS
import render_extra_angles_and_export as RAE
import export_hq_glb as EQ

with open(BMS.OSM_JSON, "r", encoding="utf-8") as f:
    osm = json.load(f)

scene = BMS.reset_scene()
BMS.setup_cycles_optix(scene, samples=96)
BMS.setup_world_and_lights(scene)
BMS.setup_compositor_53(scene)

three = BMS.build_all_three_towers(osm["landmarks"])
BMS.build_all_city_and_landmarks(osm, three["mats"]["beacon"])
BMS.build_dynamic_cloud_sea()
cams = BMS.build_cameras(osm["landmarks"])
RAE.add_extra_cameras(osm["landmarks"])
RAE.ensure_clean_uvs_for_export()

scene.camera = cams["aerial_16"]
scene.frame_set(185)
bpy.context.view_layer.update()
BMS.run_quick_qa()
bpy.ops.wm.save_as_mainfile(filepath=BMS.BLEND_OUT)
EQ.main()
print("FAST REBUILD + HQ GLB EXPORT (WITH GROUNDED PODIUMS) COMPLETE!")
