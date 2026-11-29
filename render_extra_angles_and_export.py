"""
Rebuild the 100% WGS-84 OSM-aligned master scene, render the 2 newly requested iconic angles:
  - still_04_godseye_topdown.png   (Steep 78-deg top-down God's-Eye through clouds over Three-Piece Suite)
  - still_05_cloudsea_bluehour.png (Blue-hour cloud-sea telephoto at Z=385m: SWFC / Jin Mao / Shanghai Tower)
Render a high-res 4K 360-deg Equirectangular Night Panorama from EXACTLY Shanghai Tower 118F
("Top of Shanghai" Observation Deck, Z=546m) for the interactive HTML walkable viewer:
  - web_viewer/pano_118f_shanghai_tower.jpg (4096x2048)
And export the real 1:1 3D Lujiazui architectural models as an optimized WebGL GLB:
  - web_viewer/lujiazui_1to1.glb
"""
import json
import math
import os
import sys
import bpy
import bmesh

SCRIPT_DIR = r"D:\AI\gemini\shanghai_lujiazui_3towers"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import build_master_scene as BMS
from build_three_towers import get_or_create_collection, link_obj

WEB_DIR = os.path.join(SCRIPT_DIR, "web_viewer")
os.makedirs(WEB_DIR, exist_ok=True)


def add_extra_cameras(landmarks):
    cam_col = get_or_create_collection("Cameras")
    sh = landmarks["shanghai_tower"]
    sw = landmarks["swfc"]
    jm = landmarks["jin_mao_tower"]

    # Center of the Three-Piece Suite triangle
    cx = (sh["x"] + sw["x"] + jm["x"]) / 3.0
    cy = (sh["y"] + sw["y"] + jm["y"]) / 3.0

    def make_cam(name, lens_mm, loc, target_loc):
        tgt = bpy.data.objects.new(f"{name}_Target", None)
        tgt.location = target_loc
        link_obj(tgt, cam_col)
        cd = bpy.data.cameras.new(name)
        cd.lens = lens_mm
        cd.clip_start = 2.0
        cd.clip_end = 35000.0
        co = bpy.data.objects.new(name, cd)
        co.location = loc
        link_obj(co, cam_col)
        tr = co.constraints.new(type="TRACK_TO")
        tr.target = tgt
        tr.track_axis = "TRACK_NEGATIVE_Z"
        tr.up_axis = "UP_Y"
        return co

    # Angle 4: God's-Eye Top-Down Steep Aerial through clouds (matches user's Image 0!)
    # Positioned high NE/N looking steeply down (~74 deg) right into Shanghai Tower's open trussed crown,
    # SWFC's recessed 100F skywalk roof, and Jin Mao's 8-pointed nested star pagoda!
    cam_top = make_cam(
        "Cam_GodsEye_TopDown",
        lens_mm=20.0,
        loc=(cx + 125.0, cy + 165.0, 960.0),
        target_loc=(cx - 10.0, cy - 20.0, 310.0),
    )

    # Angle 5: Blue-Hour Cloud-Sea Telephoto at Z=415m (matches user's Image 1 with full 632m crown headroom!)
    cam_cloud = make_cam(
        "Cam_CloudSea_BlueHour",
        lens_mm=38.0,
        loc=(cx + 85.0, cy + 920.0, 420.0),
        target_loc=(cx + 10.0, cy - 10.0, 448.0),
    )

    # 360-deg Equirectangular Panorama Camera placed EXACTLY inside Shanghai Tower 118F Observation Deck (Z=546m)!
    cd_p = bpy.data.cameras.new("Cam_118F_Pano360")
    cd_p.type = "PANO"
    try:
        cd_p.panorama_type = "EQUIRECTANGULAR"
    except Exception:
        pass
    cd_p.clip_start = 1.0
    cd_p.clip_end = 35000.0
    co_p = bpy.data.objects.new("Cam_118F_Pano360", cd_p)
    co_p.location = (sh["x"], sh["y"], 546.0)
    co_p.rotation_euler = (math.radians(90.0), 0.0, 0.0)  # Horizontal 360 panorama!
    link_obj(co_p, cam_col)

    return cam_top, cam_cloud, co_p


def ensure_clean_uvs_for_export():
    """Ensure every mesh object has a valid UVMap so GLB export & QA pass cleanly."""
    for obj in bpy.data.objects:
        if obj.type != "MESH" or obj.data is None:
            continue
        me = obj.data
        if not me.uv_layers:
            uv = me.uv_layers.new(name="UVMap")
            for poly in me.polygons:
                for li in poly.loop_indices:
                    v = me.vertices[me.loops[li].vertex_index].co
                    uv.data[li].uv = ((v.x + v.y) * 0.01, v.z * 0.01)


def export_lujiazui_glb(landmarks):
    """Export our 1:1 Three-Piece Suite + Hero Landmarks + core OSM Lujiazui buildings to lightweight GLB."""
    glb_path = os.path.join(WEB_DIR, "lujiazui_1to1.glb")
    # Deselect everything, select only architectural & water/road/landmark meshes (exclude 3D volumetric cloud cubes & lights!)
    bpy.ops.object.select_all(action="DESELECT")
    skip_prefixes = ("CloudDeck_", "Light_", "Cam")
    selected = 0
    for obj in bpy.data.objects:
        if obj.type == "MESH" and not obj.name.startswith(skip_prefixes):
            obj.select_set(True)
            selected += 1
    print(f"Exporting {selected} 1:1 architectural meshes to {glb_path} ...")
    # Note: Keep materials clean and fast (don't embed huge 78MB HDRIs; only base/emissive materials!)
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
        export_image_format="JPEG",
        export_jpeg_quality=80,
        export_yup=True,
        export_animations=False,
    )
    sz = os.path.getsize(glb_path) if os.path.exists(glb_path) else 0
    print(f"Exported GLB: {glb_path} ({sz / (1024*1024):.2f} MB)")


def main():
    with open(BMS.OSM_JSON, "r", encoding="utf-8") as f:
        osm_data = json.load(f)

    # 1. Build complete 100% WGS-84 OSM-aligned master scene
    scene = BMS.reset_scene()
    BMS.setup_cycles_optix(scene, samples=96)
    BMS.setup_world_and_lights(scene)
    BMS.setup_compositor_53(scene)

    three = BMS.build_all_three_towers(osm_data["landmarks"])
    BMS.build_all_city_and_landmarks(osm_data, three["mats"]["beacon"])
    BMS.build_dynamic_cloud_sea()
    cams = BMS.build_cameras(osm_data["landmarks"])
    cam_top, cam_cloud, cam_118f = add_extra_cameras(osm_data["landmarks"])

    ensure_clean_uvs_for_export()
    scene.camera = cams["aerial_16"]
    scene.frame_set(185)
    bpy.context.view_layer.update()
    BMS.run_quick_qa()

    # Save updated 100% OSM-aligned master .blend!
    bpy.ops.wm.save_as_mainfile(filepath=BMS.BLEND_OUT)
    print(f"Saved 100% OSM-aligned master blend: {BMS.BLEND_OUT}")

    # 2. Export real 1:1 3D Lujiazui GLB for interactive WebGL HTML viewer!
    export_lujiazui_glb(osm_data["landmarks"])

    # 3. Render Angle 4 (God's-Eye Top-Down) + Angle 5 (Blue-Hour Cloud-Sea) + updated still_01 & still_03!
    renders = [
        (os.path.join(BMS.STILL_DIR, "still_04_godseye_topdown.png"),   cam_top,           1920, 1080, 185, 88, "PNG"),
        (os.path.join(BMS.STILL_DIR, "still_05_cloudsea_bluehour.png"), cam_cloud,         1920, 1080, 18,  88, "PNG"),
        (os.path.join(BMS.STILL_DIR, "still_03_drone_closeup_16x9.png"),cams["drone_16"],  1920, 1080, 188, 96, "PNG"),
        (os.path.join(BMS.STILL_DIR, "still_01_aerial_16x9.png"),       cams["aerial_16"], 1920, 1080, 185, 80, "PNG"),
    ]
    # Boost blue-hour cloud density slightly ONLY during frame 18 (still_05) for that dreamy thick cloud sea!
    for out_path, cam, rx, ry, fr, spp, fmt in renders:
        scene.camera = cam
        scene.render.resolution_x = rx
        scene.render.resolution_y = ry
        scene.cycles.samples = spp
        scene.render.image_settings.file_format = fmt
        scene.frame_set(fr)
        if cam == cam_cloud:
            # Blue-hour twilight exposure boost for dreamy misty horizon matching Image 1!
            scene.view_settings.exposure = 0.25
            for cn in ("CloudDeck_LowAdvection", "CloudDeck_HighWisps"):
                if cn in bpy.data.objects:
                    bpy.data.objects[cn].scale = (1.15, 1.15, 1.35)
        else:
            scene.view_settings.exposure = -0.35
            for cn in ("CloudDeck_LowAdvection", "CloudDeck_HighWisps"):
                if cn in bpy.data.objects:
                    bpy.data.objects[cn].scale = (1.0, 1.0, 1.0)
        scene.render.filepath = out_path
        print(f"Rendering {os.path.basename(out_path)} ({rx}x{ry} @ frame {fr}, {spp} spp)...")
        bpy.ops.render.render(write_still=True)

    # 4. Render 4K 360-deg Equirectangular Night Panorama from EXACTLY Shanghai Tower 118F (Z=546m)!
    # Temporarily hide Shanghai Tower's own outer/inner shell so the 118F observation deck gets an unobstructed 360 view!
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
    scene.cycles.samples = 64
    scene.view_settings.exposure = -0.25
    scene.frame_set(185)
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 92
    pano_out = os.path.join(WEB_DIR, "pano_118f_shanghai_tower.jpg")
    scene.render.filepath = pano_out
    print(f"Rendering 4K 360 Equirectangular Panorama from Shanghai Tower 118F (Z=546m) -> {pano_out} ...")
    bpy.ops.render.render(write_still=True)
    for obj in hidden:
        obj.hide_render = False
    print("ALL RENDERS + 118F 360 PANORAMA + 1:1 GLB EXPORT COMPLETE!")


if __name__ == "__main__":
    main()
