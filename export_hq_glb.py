"""
Fast 5-second WebGL GLB exporter from shanghai_3towers_master.blend:
  - Generates clean world-scale planar UVs on every vertical wall of OSM buildings & landmarks
    (and collapses roof UVs to a dark corner so roofs stay dark!)
  - Exports crisp lightweight geometry-only GLB (materials & lossless 2K PNGs bound in Three.js
    at 16x anisotropic filtering for Cycles-grade sharpness!)
  - Copies lossless 2K PNG facade/LED textures into web_viewer/tex/.
"""
import math
import os
import shutil
import bpy

SCRIPT_DIR = r"D:\AI\gemini\shanghai_lujiazui_3towers"
BLEND_IN   = os.path.join(SCRIPT_DIR, "shanghai_3towers_master.blend")
TEX_SRC    = os.path.join(SCRIPT_DIR, "textures")
WEB_DIR    = os.path.join(SCRIPT_DIR, "web_viewer")
TEX_DST    = os.path.join(WEB_DIR, "tex")
GLB_OUT    = os.path.join(WEB_DIR, "lujiazui_1to1.glb")

os.makedirs(TEX_DST, exist_ok=True)


def assign_world_box_uvs(obj, u_span=105.0, v_span=175.0):
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv_data = me.uv_layers.active.data
    mw = obj.matrix_world
    verts = me.vertices
    for poly in me.polygons:
        # Roof or horizontal face -> collapse to (0.002, 0.002) which is dark spandrel pixel (NO lit windows on roofs!)
        n_world = (mw.to_3x3() @ poly.normal).normalized()
        if abs(n_world.z) > 0.55:
            for li in poly.loop_indices:
                uv_data[li].uv = (0.002, 0.002)
            continue
        # Vertical wall: project along the dominant horizontal axis (X or Y) so ZERO diagonal stretching!
        use_x = abs(n_world.y) >= abs(n_world.x)
        for li in poly.loop_indices:
            co = mw @ verts[me.loops[li].vertex_index].co
            u = (co.x if use_x else co.y) / u_span
            v = co.z / v_span
            uv_data[li].uv = (u, v)


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND_IN)

    # Apply exact world-scale box UVs to ALL OSM buildings & hero facades without dedicated UVs
    uv_targets = {
        "OSM_Highrises_Cool": (110.0, 185.0),
        "OSM_Highrises_Warm": (105.0, 180.0),
        "OSM_Midrises_City":  (95.0,  145.0),
        "OSM_Bund_Heritage":  (85.0,  120.0),
        "Landmark_ifc_north": (95.0,  175.0),
        "Landmark_ifc_south": (95.0,  175.0),
        "Landmark_BOC":       (95.0,  175.0),
        "Aurora_GoldTower":   (90.0,  160.0),
        "Citigroup_Body":     (95.0,  165.0),
        "Landmark_PeaceHotel":(80.0,  110.0),
        "Landmark_CustomsHouse":(80.0,110.0),
        "SH_Podium":          (55.0,  48.0),
        "SWFC_Podium":        (55.0,  48.0),
        "JinMao_Podium":      (55.0,  48.0),
        "Aurora_Podium":      (55.0,  48.0),
        "Citigroup_Podium":   (55.0,  48.0),
        "IFC_Mall_Podium":    (55.0,  48.0),
        "BOC_Podium":         (55.0,  48.0),
    }
    for name, (us, vs) in uv_targets.items():
        obj = bpy.data.objects.get(name)
        if obj and obj.type == "MESH":
            assign_world_box_uvs(obj, us, vs)

    # Assign seamless world-scale planar UVs (85m tile) to Huangpu River Water so WebGL animated wave normal map tiles cleanly!
    w_obj = bpy.data.objects.get("Env_HuangpuRiverWater")
    if w_obj and w_obj.type == "MESH":
        me = w_obj.data
        if not me.uv_layers:
            me.uv_layers.new(name="UVMap")
        uv_data = me.uv_layers.active.data
        mw = w_obj.matrix_world
        for poly in me.polygons:
            for li in poly.loop_indices:
                co = mw @ me.vertices[me.loops[li].vertex_index].co
                uv_data[li].uv = (co.x / 42.0, co.y / 42.0)

    # Select all architectural meshes (skip volumetric clouds, moon halo volume, lights, cameras)
    bpy.ops.object.select_all(action="DESELECT")
    skip_prefixes = ("CloudDeck_", "Light_", "Cam", "Env_Moon")
    for obj in bpy.data.objects:
        if obj.type == "MESH" and not obj.name.startswith(skip_prefixes):
            obj.select_set(True)

    # Export clean geometry-only GLB (materials & crisp lossless 2K PNGs wired in Three.js!)
    bpy.ops.export_scene.gltf(
        filepath=GLB_OUT,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_texcoords=True,
        export_normals=True,
        export_materials="PLACEHOLDER",
        export_yup=True,
        export_animations=False,
    )
    print(f"Exported clean geometry GLB: {GLB_OUT} ({os.path.getsize(GLB_OUT)/(1024*1024):.2f} MB)")

    # Copy crisp lossless 2K PNG textures to web_viewer/tex/
    needed = [
        "facade_sh_core_emissive.png",
        "facade_supertall_emissive.png",
        "facade_supertall_albedo.png",
        "facade_city_osm_emissive.png",
        "led_tower_ilovesh.png",
        "led_sh_tower_crown.png",
        "led_aurora.png",
        "led_citigroup.png",
    ]
    for fn in needed:
        src = os.path.join(TEX_SRC, fn)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(TEX_DST, fn))
            print(f"  Copied {fn}")


if __name__ == "__main__":
    main()
