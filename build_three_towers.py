"""
1:1 Hero Architectural Geometry & Animated Night-Show Shaders for the Shanghai "Three-Piece Suite":
  1. Shanghai Tower (上海中心大厦, 632.0m) - Gensler 120-deg twisted rounded-triangle double-skin glass,
     continuous spiral V-notch groove, 9 structural zones + 8 recessed sky-lobby/MEP belt rings,
     inner cylindrical glowing office core, slanted crown with panoramic LED media ring & 5F glass podium.
  2. Shanghai World Financial Center (上海环球金融中心 / SWFC, 492.0m) - KPF tapered square-to-chisel prism,
     true hollow trapezoidal sky-portal ('bottle opener') + 100F skywalk bridge, diagonal cyan/ice-blue
     contour LED strips, upper triangular face horizontal LED ribs & glowing office curtain walls.
  3. Jin Mao Tower (金茂大厦, 420.5m) - SOM 16-tier Chinese pagoda setback geometry (number-8 proportion),
     notched cross-octagonal plan, vertical stainless-steel mullion ribs, warm-gold tier-shoulder uplights,
     tiered illuminated pagoda crown & pinnacle spire.

All three towers feature synchronized bottom-to-top animated 'I ♥ SH' light-show shader drivers
plus aviation obstruction red beacons (per blender-core & capybala-bpy architectural rules).
"""
import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix

TEX_DIR = r"D:\AI\gemini\shanghai_lujiazui_3towers\textures"


# ---------------------------------------------------------------------------
# Helpers: Collection, Mesh creation, Animated Driver Value Node
# ---------------------------------------------------------------------------
def get_or_create_collection(name, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_obj(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def make_mesh_obj(name, bm, col, mat=None, smooth=False):
    mesh = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    if smooth and len(mesh.polygons) > 0:
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj, col)
    if mat is not None:
        if isinstance(mat, (list, tuple)):
            for m in mat:
                obj.data.materials.append(m)
        else:
            obj.data.materials.append(mat)
    return obj


def add_frame_driver(node_value, expr):
    """Attach a frame-based expression driver to a ShaderNodeValue output."""
    drv = node_value.outputs[0].driver_add("default_value").driver
    drv.type = "SCRIPTED"
    drv.expression = expr
    return drv


def add_red_beacon(col, name, loc, radius=1.2, mat=None):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=radius)
    obj = make_mesh_obj(name, bm, col, mat=mat, smooth=True)
    obj.location = loc
    return obj


def load_tex(filename, colorspace="sRGB"):
    path = os.path.join(TEX_DIR, filename)
    if not os.path.exists(path):
        return None
    img = bpy.data.images.load(path, check_existing=True)
    try:
        img.colorspace_settings.name = colorspace
    except Exception:
        pass
    return img


def wire_pbr_facade_atlas(nt, bsdf, uv_socket, prefix, tile_u=1.0, tile_v=1.0, bump_strength=0.18):
    """Wire a 4-map 2K interior-office + glass curtain-wall PBR atlas (Albedo/Roughness/Bump/Emissive)."""
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (tile_u, tile_v, 1.0)
    nt.links.new(uv_socket, mp.inputs["Vector"])

    n_alb = nt.nodes.new("ShaderNodeTexImage")
    n_alb.image = load_tex(f"{prefix}_albedo.png", "sRGB")
    nt.links.new(mp.outputs["Vector"], n_alb.inputs["Vector"])
    nt.links.new(n_alb.outputs["Color"], bsdf.inputs["Base Color"])

    n_rgh = nt.nodes.new("ShaderNodeTexImage")
    n_rgh.image = load_tex(f"{prefix}_roughness.png", "Non-Color")
    nt.links.new(mp.outputs["Vector"], n_rgh.inputs["Vector"])
    nt.links.new(n_rgh.outputs["Color"], bsdf.inputs["Roughness"])

    n_bmp = nt.nodes.new("ShaderNodeTexImage")
    n_bmp.image = load_tex(f"{prefix}_bump.png", "Non-Color")
    nt.links.new(mp.outputs["Vector"], n_bmp.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.15
    nt.links.new(n_bmp.outputs["Color"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    n_em = nt.nodes.new("ShaderNodeTexImage")
    n_em.image = load_tex(f"{prefix}_emissive.png", "sRGB")
    nt.links.new(mp.outputs["Vector"], n_em.inputs["Vector"])
    return n_em.outputs["Color"]


# ---------------------------------------------------------------------------
# Shared PBR & Animated Night-Show Materials (Blender 5.3 Principled BSDF + 2K Interior Atlases)
# ---------------------------------------------------------------------------
def build_tower_materials():
    mats = {}

    def new_mat(name):
        if name in bpy.data.materials:
            bpy.data.materials.remove(bpy.data.materials[name])
        m = bpy.data.materials.new(name)
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        out.location = (680, 0)
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.location = (340, 0)
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return m, nt, bsdf, out

    # 1. Red flashing aviation obstruction beacon
    m, nt, bsdf, _ = new_mat("Mat_AviationBeacon")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.03, 0.015, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.04, 0.015, 1.0)
    val_pulse = nt.nodes.new("ShaderNodeValue")
    add_frame_driver(val_pulse, "24.0 if ((frame % 24) < 12) else 3.0")
    nt.links.new(val_pulse.outputs[0], bsdf.inputs["Emission Strength"])
    mats["beacon"] = m

    # 2. Dark anodized structural aluminum mullions & dark MEP belt louvers (PBR Rule 2: dark painted/anodized aluminum is coated dielectric!)
    m, nt, bsdf, _ = new_mat("Mat_DarkMullion")
    bsdf.inputs["Base Color"].default_value = (0.040, 0.048, 0.064, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.30
    bsdf.inputs["Coat Weight"].default_value = 0.45
    bsdf.inputs["Coat Roughness"].default_value = 0.16
    mats["dark_mullion"] = m

    # 3. Sculpted Platinum-Silver Brushed Stainless Steel (Jin Mao dense vertical ribs — pure Metallic=1.0, minimal emission so HDRI + base uplights sculpt true 3D shadows!)
    m, nt, bsdf, _ = new_mat("Mat_BrushedSteel")
    bsdf.inputs["Base Color"].default_value = (0.62, 0.66, 0.72, 1.0)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Coat Weight"].default_value = 0.20
    bsdf.inputs["Coat Roughness"].default_value = 0.14
    # Subtle anisotropic-like vertical brushed roughness breakup (0.18..0.28)
    tc_st = nt.nodes.new("ShaderNodeTexCoord")
    mp_st = nt.nodes.new("ShaderNodeMapping")
    mp_st.inputs["Scale"].default_value = (1.2, 1.2, 0.08)
    nt.links.new(tc_st.outputs["Object"], mp_st.inputs["Vector"])
    n_st = nt.nodes.new("ShaderNodeTexNoise")
    n_st.inputs["Scale"].default_value = 6.0; n_st.inputs["Detail"].default_value = 4.0
    nt.links.new(mp_st.outputs["Vector"], n_st.inputs["Vector"])
    rmp_st = nt.nodes.new("ShaderNodeMapRange")
    rmp_st.inputs["From Min"].default_value = 0.25; rmp_st.inputs["From Max"].default_value = 0.75
    rmp_st.inputs["To Min"].default_value = 0.17; rmp_st.inputs["To Max"].default_value = 0.29
    rmp_st.clamp = True
    nt.links.new(n_st.outputs["Fac"], rmp_st.inputs["Value"])
    nt.links.new(rmp_st.outputs["Result"], bsdf.inputs["Roughness"])
    # Ultra-subtle cool-platinum ambient graze (0.06 -> zero chalky washout, 100% real HDRI & uplight shading!)
    bsdf.inputs["Emission Color"].default_value = (0.76, 0.86, 1.0, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.06
    mats["steel"] = m

    # 4. Shanghai Tower Outer Double-Skin Glass (Strict PBR dielectric: Metallic=0.0, IOR=1.52, Coat=0.90!)
    m, nt, bsdf, out = new_mat("Mat_SH_OuterGlass")
    bsdf.inputs["Base Color"].default_value = (0.018, 0.048, 0.088, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["IOR"].default_value = 1.52
    bsdf.inputs["Specular IOR Level"].default_value = 0.65
    bsdf.inputs["Coat Weight"].default_value = 0.90
    bsdf.inputs["Coat Roughness"].default_value = 0.025
    bsdf.inputs["Alpha"].default_value = 0.36  # Transparent outer skin revealing detailed 2K lit interior core & sky-lobbies!

    tex_uv = nt.nodes.new("ShaderNodeTexCoord")
    sep_obj = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tex_uv.outputs["Generated"], sep_obj.inputs["Vector"])

    # Per-pane glass pillowing normal bump + subtle roughness breakup (0.04..0.11) so 4K Shanghai Bund HDRI shimmers like real laminated glass!
    mp_gb = nt.nodes.new("ShaderNodeMapping")
    mp_gb.inputs["Scale"].default_value = (4.2, 2.6, 1.0)
    nt.links.new(tex_uv.outputs["UV"], mp_gb.inputs["Vector"])
    n_gb = nt.nodes.new("ShaderNodeTexImage")
    n_gb.image = load_tex("facade_supertall_bump.png", "Non-Color")
    nt.links.new(mp_gb.outputs["Vector"], n_gb.inputs["Vector"])
    n_gr = nt.nodes.new("ShaderNodeTexImage")
    n_gr.image = load_tex("facade_supertall_roughness.png", "Non-Color")
    nt.links.new(mp_gb.outputs["Vector"], n_gr.inputs["Vector"])
    rmp_gr = nt.nodes.new("ShaderNodeMapRange")
    rmp_gr.inputs["From Min"].default_value = 0.0; rmp_gr.inputs["From Max"].default_value = 1.0
    rmp_gr.inputs["To Min"].default_value = 0.035; rmp_gr.inputs["To Max"].default_value = 0.115
    rmp_gr.clamp = True
    nt.links.new(n_gr.outputs["Color"], rmp_gr.inputs["Value"])
    nt.links.new(rmp_gr.outputs["Result"], bsdf.inputs["Roughness"])
    bump_sh = nt.nodes.new("ShaderNodeBump")
    bump_sh.inputs["Strength"].default_value = 0.20
    bump_sh.inputs["Distance"].default_value = 0.14
    nt.links.new(n_gb.outputs["Color"], bump_sh.inputs["Height"])
    nt.links.new(bump_sh.outputs["Normal"], bsdf.inputs["Normal"])

    # Load refined wide-heart I♥SH media texture (1536x1536, proportional!)
    img_path = os.path.join(TEX_DIR, "led_tower_ilovesh.png")
    img_node = nt.nodes.new("ShaderNodeTexImage")
    if os.path.exists(img_path):
        img_node.image = bpy.data.images.load(img_path, check_existing=True)
        img_node.extension = "CLIP"
    sep_uv = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tex_uv.outputs["UV"], sep_uv.inputs["Vector"])
    # Repeat 3x around perimeter, map V cleanly into [0.24..0.72] (height ~300m vs ~85m face width -> clean readable heart!)
    mul_u = nt.nodes.new("ShaderNodeMath"); mul_u.operation = "MULTIPLY"; mul_u.inputs[1].default_value = 3.0
    nt.links.new(sep_uv.outputs["X"], mul_u.inputs[0])
    mod_u = nt.nodes.new("ShaderNodeMath"); mod_u.operation = "FLOORED_MODULO"; mod_u.inputs[1].default_value = 1.0
    nt.links.new(mul_u.outputs[0], mod_u.inputs[0])
    map_v = nt.nodes.new("ShaderNodeMapRange")
    map_v.inputs["From Min"].default_value = 0.28
    map_v.inputs["From Max"].default_value = 0.72
    map_v.inputs["To Min"].default_value = 0.0
    map_v.inputs["To Max"].default_value = 1.0
    map_v.clamp = False
    nt.links.new(sep_uv.outputs["Y"], map_v.inputs["Value"])
    comb_uv = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(mod_u.outputs[0], comb_uv.inputs["X"])
    nt.links.new(map_v.outputs["Result"], comb_uv.inputs["Y"])
    nt.links.new(comb_uv.outputs["Vector"], img_node.inputs["Vector"])

    # Bottom-to-top animated wave height [0 -> 1.25] across frames 35..145
    wave_h = nt.nodes.new("ShaderNodeValue")
    add_frame_driver(wave_h, "min(1.25, max(0.0, (frame - 35.0) / 110.0))")
    sub_z = nt.nodes.new("ShaderNodeMath"); sub_z.operation = "SUBTRACT"
    nt.links.new(wave_h.outputs[0], sub_z.inputs[0])
    nt.links.new(sep_obj.outputs["Z"], sub_z.inputs[1])

    rev_map = nt.nodes.new("ShaderNodeMapRange")
    rev_map.inputs["From Min"].default_value = -0.02
    rev_map.inputs["From Max"].default_value = 0.12
    rev_map.clamp = True
    nt.links.new(sub_z.outputs[0], rev_map.inputs["Value"])

    abs_d = nt.nodes.new("ShaderNodeMath"); abs_d.operation = "ABSOLUTE"
    nt.links.new(sub_z.outputs[0], abs_d.inputs[0])
    front_band = nt.nodes.new("ShaderNodeMapRange")
    front_band.inputs["From Min"].default_value = 0.0
    front_band.inputs["From Max"].default_value = 0.045
    front_band.inputs["To Min"].default_value = 1.0
    front_band.inputs["To Max"].default_value = 0.0
    front_band.clamp = True
    nt.links.new(abs_d.outputs[0], front_band.inputs["Value"])

    mul_show = nt.nodes.new("ShaderNodeVectorMath"); mul_show.operation = "SCALE"
    nt.links.new(img_node.outputs["Color"], mul_show.inputs[0])
    nt.links.new(rev_map.outputs["Result"], mul_show.inputs["Scale"])

    wave_col = nt.nodes.new("ShaderNodeMix"); wave_col.data_type = "RGBA"
    wave_col.inputs["A"].default_value = (0.0, 0.0, 0.0, 1.0)
    wave_col.inputs["B"].default_value = (1.0, 0.72, 0.28, 1.0)
    nt.links.new(front_band.outputs["Result"], wave_col.inputs["Factor"])

    add_em = nt.nodes.new("ShaderNodeVectorMath"); add_em.operation = "ADD"
    nt.links.new(mul_show.outputs["Vector"], add_em.inputs[0])
    nt.links.new(wave_col.outputs["Result"], add_em.inputs[1])

    nt.links.new(add_em.outputs["Vector"], bsdf.inputs["Emission Color"])
    em_str = nt.nodes.new("ShaderNodeValue")
    # Restrained, realistic architectural media facade luminance (lets HDR glass & interior offices breathe!)
    add_frame_driver(em_str, "1.8 + 0.85 * (0.5 + 0.5 * sin(frame * 0.14)) if frame > 35 else 0.15")
    nt.links.new(em_str.outputs[0], bsdf.inputs["Emission Strength"])
    mats["sh_outer_glass"] = m

    # 5. Shanghai Tower Inner Glowing Core (2K photorealistic 64-floor lit office & sky-lobby interior atlas!)
    m, nt, bsdf, _ = new_mat("Mat_SH_InnerCore")
    bsdf.inputs["Metallic"].default_value = 0.15
    tc = nt.nodes.new("ShaderNodeTexCoord")
    em_core = wire_pbr_facade_atlas(nt, bsdf, tc.outputs["UV"], "facade_sh_core", tile_u=2.0, tile_v=1.8, bump_strength=0.15)
    nt.links.new(em_core, bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 2.1
    mats["sh_inner_core"] = m

    # 6. Shanghai Tower Signature Wide Warm-Gold Glowing Spiral V-Notch Spine (100% iconic match to Ref Photos!)
    m, nt, bsdf, _ = new_mat("Mat_SH_SpiralBeam")
    bsdf.inputs["Base Color"].default_value = (0.85, 0.68, 0.35, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.45
    bsdf.inputs["Roughness"].default_value = 0.20
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    # Fine horizontal architectural louver ribs along the 632m golden spiral spine + smooth upward light pulse!
    rib_mul = nt.nodes.new("ShaderNodeMath"); rib_mul.operation = "MULTIPLY"; rib_mul.inputs[1].default_value = 420.0
    nt.links.new(sep.outputs["Z"], rib_mul.inputs[0])
    rib_sin = nt.nodes.new("ShaderNodeMath"); rib_sin.operation = "SINE"
    nt.links.new(rib_mul.outputs[0], rib_sin.inputs[0])
    rib_rmp = nt.nodes.new("ShaderNodeMapRange")
    rib_rmp.inputs["From Min"].default_value = -0.3
    rib_rmp.inputs["From Max"].default_value = 0.5
    rib_rmp.inputs["To Min"].default_value = 0.35
    rib_rmp.inputs["To Max"].default_value = 1.0
    rib_rmp.clamp = True
    nt.links.new(rib_sin.outputs[0], rib_rmp.inputs["Value"])

    v_shift = nt.nodes.new("ShaderNodeValue")
    add_frame_driver(v_shift, "frame * 0.015")
    sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
    nt.links.new(sep.outputs["Z"], sub.inputs[0])
    nt.links.new(v_shift.outputs[0], sub.inputs[1])
    mul_f = nt.nodes.new("ShaderNodeMath"); mul_f.operation = "MULTIPLY"; mul_f.inputs[1].default_value = 7.5
    nt.links.new(sub.outputs[0], mul_f.inputs[0])
    sin_n = nt.nodes.new("ShaderNodeMath"); sin_n.operation = "SINE"
    nt.links.new(mul_f.outputs[0], sin_n.inputs[0])
    map_c = nt.nodes.new("ShaderNodeMapRange")
    map_c.inputs["From Min"].default_value = -1.0
    map_c.inputs["From Max"].default_value = 1.0
    nt.links.new(sin_n.outputs[0], map_c.inputs["Value"])
    mix_col = nt.nodes.new("ShaderNodeMix"); mix_col.data_type = "RGBA"
    mix_col.inputs["A"].default_value = (1.0, 0.72, 0.28, 1.0)   # Iconic Shanghai Tower warm champagne-gold spine!
    mix_col.inputs["B"].default_value = (1.0, 0.90, 0.62, 1.0)   # Bright warm ivory pulse climbing up
    nt.links.new(map_c.outputs["Result"], mix_col.inputs["Factor"])
    nt.links.new(mix_col.outputs["Result"], bsdf.inputs["Emission Color"])
    str_mul = nt.nodes.new("ShaderNodeMath"); str_mul.operation = "MULTIPLY"; str_mul.inputs[1].default_value = 5.6
    nt.links.new(rib_rmp.outputs["Result"], str_mul.inputs[0])
    nt.links.new(str_mul.outputs[0], bsdf.inputs["Emission Strength"])
    mats["sh_spiral_beam"] = m

    # 7. Shanghai Tower Crown Panoramic LED Screen (deep dark transparent glass + crisp glowing lettering!)
    m, nt, bsdf, _ = new_mat("Mat_SH_CrownLED")
    bsdf.inputs["Base Color"].default_value = (0.015, 0.025, 0.045, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.08
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    drv = mp.inputs["Location"].driver_add("default_value", 0).driver
    drv.type = "SCRIPTED"
    drv.expression = "frame * 0.008"
    img_n = nt.nodes.new("ShaderNodeTexImage")
    crown_path = os.path.join(TEX_DIR, "led_sh_tower_crown.png")
    if os.path.exists(crown_path):
        img_n.image = bpy.data.images.load(crown_path, check_existing=True)
    nt.links.new(mp.outputs["Vector"], img_n.inputs["Vector"])
    nt.links.new(img_n.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 2.2
    mats["sh_crown_led"] = m

    # 8. SWFC Main Curtain Wall Glass (Strict PBR dielectric: Metallic=0.0, IOR=1.52, Coat=0.90!)
    m, nt, bsdf, _ = new_mat("Mat_SWFC_Glass")
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["IOR"].default_value = 1.52
    bsdf.inputs["Specular IOR Level"].default_value = 0.70
    bsdf.inputs["Coat Weight"].default_value = 0.90
    bsdf.inputs["Coat Roughness"].default_value = 0.03
    tc = nt.nodes.new("ShaderNodeTexCoord")
    em_swfc_rooms = wire_pbr_facade_atlas(nt, bsdf, tc.outputs["UV"], "facade_supertall", tile_u=2.6, tile_v=2.0, bump_strength=0.25)

    # Overlay synchronized proportional I♥SH upward wave cleanly over the dark glass & lit rooms!
    sep_g = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep_g.inputs["Vector"])
    sep_uv2 = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep_uv2.inputs["Vector"])
    mod_u2 = nt.nodes.new("ShaderNodeMath"); mod_u2.operation = "FLOORED_MODULO"; mod_u2.inputs[1].default_value = 1.0
    nt.links.new(sep_uv2.outputs["X"], mod_u2.inputs[0])
    map_v2 = nt.nodes.new("ShaderNodeMapRange")
    map_v2.inputs["From Min"].default_value = 0.24
    map_v2.inputs["From Max"].default_value = 0.72
    map_v2.clamp = False
    nt.links.new(sep_uv2.outputs["Y"], map_v2.inputs["Value"])
    comb_uv2 = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(mod_u2.outputs[0], comb_uv2.inputs["X"])
    nt.links.new(map_v2.outputs["Result"], comb_uv2.inputs["Y"])

    img_swfc = nt.nodes.new("ShaderNodeTexImage")
    if os.path.exists(img_path):
        img_swfc.image = bpy.data.images.load(img_path, check_existing=True)
        img_swfc.extension = "CLIP"
    nt.links.new(comb_uv2.outputs["Vector"], img_swfc.inputs["Vector"])

    wh = nt.nodes.new("ShaderNodeValue")
    add_frame_driver(wh, "min(1.25, max(0.0, (frame - 50.0) / 105.0))")
    sub_z = nt.nodes.new("ShaderNodeMath"); sub_z.operation = "SUBTRACT"
    nt.links.new(wh.outputs[0], sub_z.inputs[0])
    nt.links.new(sep_g.outputs["Z"], sub_z.inputs[1])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -0.02
    mr.inputs["From Max"].default_value = 0.12
    mr.clamp = True
    nt.links.new(sub_z.outputs[0], mr.inputs["Value"])

    sc_show = nt.nodes.new("ShaderNodeVectorMath"); sc_show.operation = "SCALE"
    nt.links.new(img_swfc.outputs["Color"], sc_show.inputs[0])
    nt.links.new(mr.outputs["Result"], sc_show.inputs["Scale"])

    # Balance sleek dark sapphire glass (very low sparse interior windows!) + synchronized I♥SH show
    sc_rooms = nt.nodes.new("ShaderNodeVectorMath"); sc_rooms.operation = "SCALE"
    sc_rooms.inputs["Scale"].default_value = 0.42  # Dark sleek mirror-glass body (distinct from busy OSM!)
    nt.links.new(em_swfc_rooms, sc_rooms.inputs[0])
    add_em = nt.nodes.new("ShaderNodeVectorMath"); add_em.operation = "ADD"
    nt.links.new(sc_rooms.outputs["Vector"], add_em.inputs[0])
    nt.links.new(sc_show.outputs["Vector"], add_em.inputs[1])
    nt.links.new(add_em.outputs["Vector"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 1.35
    mats["swfc_glass"] = m

    # 9. SWFC Signature Electric Cobalt-Blue Upper Diagonal Louver Face & Contour Strips (Ref Photo 0 & 1!)
    m, nt, bsdf, _ = new_mat("Mat_SWFC_CyanLED")
    bsdf.inputs["Base Color"].default_value = (0.04, 0.35, 0.95, 1.0)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    v_t = nt.nodes.new("ShaderNodeValue")
    add_frame_driver(v_t, "max(0.0, (frame - 60.0) * 0.022)")
    sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
    nt.links.new(sep.outputs["Z"], sub.inputs[0])
    nt.links.new(v_t.outputs[0], sub.inputs[1])
    ml = nt.nodes.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = 7.5
    nt.links.new(sub.outputs[0], ml.inputs[0])
    sn = nt.nodes.new("ShaderNodeMath"); sn.operation = "SINE"
    nt.links.new(ml.outputs[0], sn.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -1.0
    mr.inputs["From Max"].default_value = 1.0
    nt.links.new(sn.outputs[0], mr.inputs["Value"])
    mix_c = nt.nodes.new("ShaderNodeMix"); mix_c.data_type = "RGBA"
    mix_c.inputs["A"].default_value = (0.03, 0.38, 1.0, 1.0)   # Deep iconic SWFC royal cobalt blue
    mix_c.inputs["B"].default_value = (0.14, 0.78, 1.0, 1.0)   # Radiant electric ice-cyan shimmer
    nt.links.new(mr.outputs["Result"], mix_c.inputs["Factor"])
    nt.links.new(mix_c.outputs["Result"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 2.65
    mats["swfc_cyan_led"] = m

    # 10. Jin Mao Tower Cool Silver-Blue Reflective Pagoda Glass (Strict PBR dielectric: Metallic=0.0, IOR=1.52, Coat=0.85!)
    m, nt, bsdf, _ = new_mat("Mat_JinMao_Glass")
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["IOR"].default_value = 1.52
    bsdf.inputs["Specular IOR Level"].default_value = 0.72
    bsdf.inputs["Coat Weight"].default_value = 0.85
    bsdf.inputs["Coat Roughness"].default_value = 0.035
    tc = nt.nodes.new("ShaderNodeTexCoord")
    em_jm = wire_pbr_facade_atlas(nt, bsdf, tc.outputs["UV"], "facade_supertall", tile_u=2.6, tile_v=1.6, bump_strength=0.22)
    # Cool platinum-white tint on Jin Mao's recessed curtain glass so it contrasts with SWFC blue & Shanghai Tower gold!
    jm_tint = nt.nodes.new("ShaderNodeMix"); jm_tint.data_type = "RGBA"; jm_tint.blend_type = "MULTIPLY"
    jm_tint.inputs["Factor"].default_value = 1.0; jm_tint.inputs["B"].default_value = (0.78, 0.88, 1.0, 1.0)
    nt.links.new(em_jm, jm_tint.inputs["A"])
    nt.links.new(jm_tint.outputs["Result"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 0.95
    mats["jinmao_glass"] = m

    # 11. Jin Mao Signature Cool Platinum-White Pagoda Setback Uplight (exact match to Ref Photo 1!)
    m, nt, bsdf, _ = new_mat("Mat_JinMao_TierLight")
    bsdf.inputs["Base Color"].default_value = (0.75, 0.80, 0.88, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.78
    bsdf.inputs["Roughness"].default_value = 0.22
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    v_f = nt.nodes.new("ShaderNodeValue")
    add_frame_driver(v_f, "frame * 12.0")
    sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
    nt.links.new(sep.outputs["Z"], sub.inputs[0])
    nt.links.new(v_f.outputs[0], sub.inputs[1])
    ml = nt.nodes.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = 0.035
    nt.links.new(sub.outputs[0], ml.inputs[0])
    sn = nt.nodes.new("ShaderNodeMath"); sn.operation = "SINE"
    nt.links.new(ml.outputs[0], sn.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -1.0
    mr.inputs["From Max"].default_value = 1.0
    mr.inputs["To Min"].default_value = 2.0
    mr.inputs["To Max"].default_value = 3.8
    nt.links.new(sn.outputs[0], mr.inputs["Value"])
    bsdf.inputs["Emission Color"].default_value = (0.86, 0.92, 1.0, 1.0)  # Crisp cool platinum-white wash!
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Emission Strength"])
    mats["jinmao_tier_light"] = m

    # 12. Jin Mao Mid-Tower Media Emblem ("I ♥ SH" panel on facade like Photo 1's lit logo!)
    m, nt, bsdf, _ = new_mat("Mat_JinMao_MediaPanel")
    bsdf.inputs["Base Color"].default_value = (0.05, 0.05, 0.08, 1.0)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    img_jm = nt.nodes.new("ShaderNodeTexImage")
    if os.path.exists(img_path):
        img_jm.image = bpy.data.images.load(img_path, check_existing=True)
    nt.links.new(tc.outputs["UV"], img_jm.inputs["Vector"])
    nt.links.new(img_jm.outputs["Color"], bsdf.inputs["Emission Color"])
    v_jm = nt.nodes.new("ShaderNodeValue")
    add_frame_driver(v_jm, "2.8 * min(1.0, max(0.0, (frame - 40.0) / 50.0))")
    nt.links.new(v_jm.outputs[0], bsdf.inputs["Emission Strength"])
    mats["jinmao_media"] = m

    # 13. Sculpted Hero Podium Warm Commercial Curtain Glass (2K BOX-projected interior mall/lobby PBR + golden glow!)
    m, nt, bsdf, _ = new_mat("Mat_PodiumWarm")
    bsdf.inputs["Metallic"].default_value = 0.28
    bsdf.inputs["Specular IOR Level"].default_value = 0.85
    bsdf.inputs["Coat Weight"].default_value = 0.40
    bsdf.inputs["Coat Roughness"].default_value = 0.06
    geo_p = nt.nodes.new("ShaderNodeNewGeometry")
    mp_p = nt.nodes.new("ShaderNodeMapping")
    mp_p.inputs["Scale"].default_value = (1.0 / 55.0, 1.0 / 55.0, 1.0 / 48.0)
    nt.links.new(geo_p.outputs["Position"], mp_p.inputs["Vector"])
    tp_alb = nt.nodes.new("ShaderNodeTexImage"); tp_alb.image = load_tex("facade_sh_core_albedo.png", "sRGB")
    tp_rgh = nt.nodes.new("ShaderNodeTexImage"); tp_rgh.image = load_tex("facade_sh_core_roughness.png", "Non-Color")
    tp_bmp = nt.nodes.new("ShaderNodeTexImage"); tp_bmp.image = load_tex("facade_sh_core_bump.png", "Non-Color")
    tp_em  = nt.nodes.new("ShaderNodeTexImage"); tp_em.image  = load_tex("facade_sh_core_emissive.png", "sRGB")
    for tn in (tp_alb, tp_rgh, tp_bmp, tp_em):
        tn.projection = "BOX"
        tn.projection_blend = 0.04
        nt.links.new(mp_p.outputs["Vector"], tn.inputs["Vector"])
    nt.links.new(tp_alb.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tp_rgh.outputs["Color"], bsdf.inputs["Roughness"])
    bp_p = nt.nodes.new("ShaderNodeBump"); bp_p.inputs["Strength"].default_value = 0.22; bp_p.inputs["Distance"].default_value = 0.12
    nt.links.new(tp_bmp.outputs["Color"], bp_p.inputs["Height"])
    nt.links.new(bp_p.outputs["Normal"], bsdf.inputs["Normal"])
    # Warm golden-amber luxury commercial lobby wash (walls bright, roof terrace subtly lit!)
    sep_np = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo_p.outputs["Normal"], sep_np.inputs["Vector"])
    abs_zp = nt.nodes.new("ShaderNodeMath"); abs_zp.operation = "ABSOLUTE"
    nt.links.new(sep_np.outputs["Z"], abs_zp.inputs[0])
    p_mask = nt.nodes.new("ShaderNodeMapRange")
    p_mask.inputs["From Min"].default_value = 0.45; p_mask.inputs["From Max"].default_value = 0.70
    p_mask.inputs["To Min"].default_value = 1.0; p_mask.inputs["To Max"].default_value = 0.22
    p_mask.clamp = True
    nt.links.new(abs_zp.outputs[0], p_mask.inputs["Value"])
    ptint = nt.nodes.new("ShaderNodeMix"); ptint.data_type = "RGBA"; ptint.blend_type = "MULTIPLY"
    ptint.inputs["Factor"].default_value = 1.0; ptint.inputs["B"].default_value = (1.0, 0.74, 0.34, 1.0)
    nt.links.new(tp_em.outputs["Color"], ptint.inputs["A"])
    pmul = nt.nodes.new("ShaderNodeVectorMath"); pmul.operation = "SCALE"
    nt.links.new(ptint.outputs["Result"], pmul.inputs[0])
    nt.links.new(p_mask.outputs["Result"], pmul.inputs["Scale"])
    nt.links.new(pmul.outputs["Vector"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 1.85
    mats["podium_warm"] = m

    # 14. Matte Dark Architectural Granite Plaza Base (ZERO grazing mirror glare & ZERO yellow emission!)
    m, nt, bsdf, _ = new_mat("Mat_PlazaOutline")
    bsdf.inputs["Base Color"].default_value = (0.014, 0.017, 0.024, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.82
    bsdf.inputs["Specular IOR Level"].default_value = 0.20
    bsdf.inputs["Coat Weight"].default_value = 0.0
    bsdf.inputs["Emission Color"].default_value = (0.0, 0.0, 0.0, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.0
    mats["plaza_outline"] = m

    # 15. Recessed Sky-Lobby Atrium & 97F/100F Portal Gallery Warm Glow
    m, nt, bsdf, _ = new_mat("Mat_SkyLobbyGlow")
    bsdf.inputs["Base Color"].default_value = (0.18, 0.14, 0.09, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.14
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.78, 0.42, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 2.4
    mats["skylobby_glow"] = m

    m, nt, bsdf, _ = new_mat("Mat_PodiumScreen")
    bsdf.inputs["Base Color"].default_value = (0.02, 0.08, 0.20, 1.0)
    bsdf.inputs["Emission Color"].default_value = (0.14, 0.42, 0.78, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 1.4
    mats["podium_screen"] = m

    return mats


# ---------------------------------------------------------------------------
# 1. SHANGHAI TOWER (上海中心大厦, 632.0 m)
# ---------------------------------------------------------------------------
def shanghai_tower_profile(theta, r_scale=1.0, notch_depth=0.14):
    """
    Gensler's iconic cam-like rounded equilateral triangle with continuous V-notch at theta=0.
    Returns (x, y) in local meters for angle theta in [0, 2*pi).
    """
    # Rounded equilateral triangle radius modulation: 3-lobed smooth curve
    r_base = 42.5 * (1.0 + 0.085 * math.cos(3.0 * theta))
    # Sharp architectural V-notch centered at theta=0 (wrapped angle in [-pi, pi])
    d = math.atan2(math.sin(theta), math.cos(theta))
    notch_half_w = 0.17  # ~10 deg half-width
    if abs(d) < notch_half_w:
        t = 1.0 - abs(d) / notch_half_w
        r_base *= (1.0 - notch_depth * (t ** 1.35))
    r = r_base * r_scale
    return r * math.cos(theta), r * math.sin(theta)


def build_shanghai_tower(col, mats, cx, cy, base_rot_deg=-25.0):
    root = bpy.data.objects.new("Hero_ShanghaiTower_Root", None)
    root.location = (cx, cy, 0.0)
    root.rotation_euler = (0.0, 0.0, math.radians(base_rot_deg))
    link_obj(root, col)

    H = 632.0
    CROWN_BASE = 568.0
    N_SEG = 96
    N_Z = 84
    TWIST_RAD = math.radians(120.0)  # Exact 120-degree counter-clockwise twist!

    def taper_at(z):
        t = max(0.0, min(1.0, z / H))
        # Smooth real-world taper: ~1.0 at base -> ~0.55 at crown
        return 1.0 - 0.45 * (t ** 1.08)

    def slant_z_cap(theta):
        """Slanted top rim of Shanghai Tower: low side ~604m, peak 632m."""
        return 618.0 + 14.0 * math.cos(theta - math.radians(35.0))

    # --- A. Outer Twisted Double-Skin Glass Curtain Wall ---
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    rings = []
    for iz in range(N_Z + 1):
        fz = iz / N_Z
        z_nom = fz * H
        twist = TWIST_RAD * fz
        sc = taper_at(z_nom)
        ring = []
        for iseg in range(N_SEG):
            th = 2.0 * math.pi * iseg / N_SEG
            px, py = shanghai_tower_profile(th, r_scale=sc)
            # Rotate by twist
            ct, st = math.cos(twist), math.sin(twist)
            rx = px * ct - py * st
            ry = px * st + py * ct
            # Clamp top Z to slanted crown parapet
            z_cap = slant_z_cap(th + twist)
            zz = min(z_nom, z_cap)
            ring.append(bm.verts.new((rx, ry, zz)))
        rings.append(ring)

    for iz in range(N_Z):
        v0 = iz / N_Z
        v1 = (iz + 1) / N_Z
        for iseg in range(N_SEG):
            jn = (iseg + 1) % N_SEG
            u0 = iseg / N_SEG
            u1 = (iseg + 1) / N_SEG
            f = bm.faces.new((rings[iz][iseg], rings[iz][jn], rings[iz+1][jn], rings[iz+1][iseg]))
            for lp, (u, v) in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                lp[uv_layer].uv = (u, v)

    outer_obj = make_mesh_obj("SH_OuterGlass", bm, col, mat=mats["sh_outer_glass"], smooth=True)
    outer_obj.parent = root

    # --- B. Inner Cylindrical Structural Core (9 glowing office zones!) ---
    bm_core = bmesh.new()
    uv_c = bm_core.loops.layers.uv.new("UVMap")
    core_rings = []
    C_SEG = 64
    C_Z = 60
    for iz in range(C_Z + 1):
        fz = iz / C_Z
        z = fz * 580.0
        r = 32.5 * (1.0 - 0.42 * (fz ** 1.05))
        ring = []
        for iseg in range(C_SEG):
            th = 2.0 * math.pi * iseg / C_SEG
            ring.append(bm_core.verts.new((r * math.cos(th), r * math.sin(th), z)))
        core_rings.append(ring)
    for iz in range(C_Z):
        v0, v1 = iz / C_Z, (iz + 1) / C_Z
        for iseg in range(C_SEG):
            jn = (iseg + 1) % C_SEG
            u0, u1 = iseg / C_SEG, (iseg + 1) / C_SEG
            f = bm_core.faces.new((core_rings[iz][iseg], core_rings[iz][jn], core_rings[iz+1][jn], core_rings[iz+1][iseg]))
            for lp, (u, v) in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                lp[uv_layer if False else uv_c].uv = (u * 2.0, v)
    # Cap top of core
    bm_core.faces.new(core_rings[-1])
    core_obj = make_mesh_obj("SH_InnerCore", bm_core, col, mat=mats["sh_inner_core"], smooth=True)
    core_obj.parent = root

    # --- B2. Interior Architectural Depth: 36 Stepped Office Floor-Slab Rings + 8 Mega-Columns + 9 Sky-Lobby Atrium Decks ---
    bm_slabs = bmesh.new()

    def r_core_at(z):
        fz_c = max(0.0, min(1.0, z / 580.0))
        return 32.5 * (1.0 - 0.42 * (fz_c ** 1.05))

    def r_min_outer_at(z):
        # Minimum outer skin radius across all angles (at cos(3*th) = -1)
        return 42.5 * 0.915 * taper_at(z)

    def add_annular_slab(bm_t, z0, z1, r_in, r_out, segs=24):
        if r_out <= r_in + 0.15:
            return
        ri_b, ri_t, ro_b, ro_t = [], [], [], []
        for i in range(segs):
            th = 2.0 * math.pi * i / segs
            ca, sa = math.cos(th), math.sin(th)
            ri_b.append(bm_t.verts.new((r_in * ca, r_in * sa, z0)))
            ri_t.append(bm_t.verts.new((r_in * ca, r_in * sa, z1)))
            ro_b.append(bm_t.verts.new((r_out * ca, r_out * sa, z0)))
            ro_t.append(bm_t.verts.new((r_out * ca, r_out * sa, z1)))
        for i in range(segs):
            jn = (i + 1) % segs
            # Outer rim (+R), top ring (+Z), bottom soffit (-Z)
            bm_t.faces.new((ro_b[i], ro_b[jn], ro_t[jn], ro_t[i]))
            bm_t.faces.new((ri_t[i], ro_t[i], ro_t[jn], ri_t[jn]))
            bm_t.faces.new((ro_b[i], ri_b[i], ri_b[jn], ro_b[jn]))

    def add_struct_bar(bm_t, p0, p1, w=0.45):
        v0, v1 = Vector(p0), Vector(p1)
        d = v1 - v0
        if d.length < 0.05:
            return
        z_ax = d.normalized()
        up = Vector((0, 0, 1)) if abs(z_ax.z) < 0.95 else Vector((1, 0, 0))
        x_ax = up.cross(z_ax).normalized() * w
        y_ax = z_ax.cross(x_ax).normalized() * w
        c0 = [bm_t.verts.new(v0 + x_ax), bm_t.verts.new(v0 + y_ax), bm_t.verts.new(v0 - x_ax), bm_t.verts.new(v0 - y_ax)]
        c1 = [bm_t.verts.new(v1 + x_ax), bm_t.verts.new(v1 + y_ax), bm_t.verts.new(v1 - x_ax), bm_t.verts.new(v1 - y_ax)]
        for k in range(4):
            kn = (k + 1) % 4
            bm_t.faces.new((c0[k], c0[kn], c1[kn], c1[k]))

    belt_heights = [64, 128, 192, 256, 320, 384, 448, 512, 566]

    # 1) 36 sleek stepped circular interior office floor-slab rings (every ~15m from Z=30m to Z=570m)
    for idx_fl in range(36):
        z_fl = 30.0 + 540.0 * idx_fl / 35.0
        # Nudge cleanly outside any sky-lobby atrium band so zero overlap/z-fighting
        for zb in belt_heights[:-1]:
            if (zb + 4.6) <= z_fl <= (zb + 10.6):
                z_fl = zb + 11.6 if z_fl >= (zb + 7.6) else zb + 3.4
        if 568.5 <= z_fl <= 574.2:
            z_fl = 567.2
        r_in = r_core_at(z_fl) + 0.14
        r_out = min(r_in + 3.8, r_min_outer_at(z_fl + 0.65) - 0.62)
        add_annular_slab(bm_slabs, z_fl, z_fl + 0.65, r_in, r_out, segs=20)

    # 2) 9 distinct two-story Sky-Lobby Atrium structural floor decks + perimeter colonnade struts
    for zb in belt_heights:
        if zb < 560:
            z_lo_0, z_lo_1 = zb + 5.10, zb + 5.95
            z_hi_0, z_hi_1 = zb + 9.25, zb + 10.05
        else:
            # Zone 9 top sky-lobby atrium below Crown LED (Z=574m)
            z_lo_0, z_lo_1 = 569.40, 570.15
            z_hi_0, z_hi_1 = 573.05, 573.80
        r_in_sl = r_core_at(z_lo_1) + 0.14
        r_out_sl = r_min_outer_at(z_hi_1) - 0.55
        add_annular_slab(bm_slabs, z_lo_0, z_lo_1, r_in_sl, r_out_sl, segs=20)
        add_annular_slab(bm_slabs, z_hi_0, z_hi_1, r_in_sl, r_out_sl, segs=20)
        # 8 perimeter atrium colonnade struts connecting lower & upper sky-lobby decks
        r_col = r_out_sl - 0.42
        for ci in range(8):
            th_c = 2.0 * math.pi * ci / 8.0
            cx_c, cy_c = r_col * math.cos(th_c), r_col * math.sin(th_c)
            add_struct_bar(bm_slabs, (cx_c, cy_c, z_lo_1), (cx_c, cy_c, z_hi_0), w=0.30)

    # 3) 8 vertical structural mega-columns rising along the outer perimeter of the inner core
    mc_zs = [8.0, 64.0, 128.0, 192.0, 256.0, 320.0, 384.0, 448.0, 512.0, 574.0]
    for ci in range(8):
        th_mc = 2.0 * math.pi * ci / 8.0 + math.pi / 8.0
        ca, sa = math.cos(th_mc), math.sin(th_mc)
        for iz in range(len(mc_zs) - 1):
            z0, z1 = mc_zs[iz], mc_zs[iz + 1]
            r0 = r_core_at(z0) + 0.85
            r1 = r_core_at(z1) + 0.85
            add_struct_bar(bm_slabs, (r0 * ca, r0 * sa, z0), (r1 * ca, r1 * sa, z1), w=0.72)

    slabs_obj = make_mesh_obj("SH_InteriorFloorSlabs", bm_slabs, col, mat=mats["dark_mullion"], smooth=False)
    slabs_obj.parent = root

    # --- C. 9 Multi-Slatted Dark MEP Belt Rings + 20m 3D Transom Rings + 3D Twisting Vertical Glass Fin Mullions ---
    bm_belts = bmesh.new()
    for zb in belt_heights:
        h_band = 11.5 if zb < 560 else 14.0
        # 3 stepped architectural louver slats per MEP zone (clean radial clearance -> ZERO z-fighting per blender-asset-qa!)
        for sub_i, (dz0, dz1, rad_m) in enumerate([
            (-h_band * 0.50, -h_band * 0.20, 1.010),
            (-h_band * 0.14,  h_band * 0.14, 1.015),
            ( h_band * 0.20,  h_band * 0.50, 1.010),
        ]):
            z0, z1 = zb + dz0, zb + dz1
            t0, t1 = z0 / H, z1 / H
            tw0, tw1 = TWIST_RAD * t0, TWIST_RAD * t1
            s0, s1 = taper_at(z0), taper_at(z1)
            r_bot, r_top = [], []
            for iseg in range(N_SEG):
                th = 2.0 * math.pi * iseg / N_SEG
                x0, y0 = shanghai_tower_profile(th, r_scale=s0 * rad_m)
                x1, y1 = shanghai_tower_profile(th, r_scale=s1 * rad_m)
                c0, sn0 = math.cos(tw0), math.sin(tw0)
                c1, sn1 = math.cos(tw1), math.sin(tw1)
                r_bot.append(bm_belts.verts.new((x0*c0 - y0*sn0, x0*sn0 + y0*c0, z0)))
                r_top.append(bm_belts.verts.new((x1*c1 - y1*sn1, x1*sn1 + y1*c1, z1)))
            for iseg in range(N_SEG):
                jn = (iseg + 1) % N_SEG
                bm_belts.faces.new((r_bot[iseg], r_bot[jn], r_top[jn], r_top[iseg]))

    # Finer 3D Projecting Twisting Horizontal Transom Rings every 20m (catches crisp daytime grazing sunlight!)
    transom_zs = []
    for z_tr in range(20, 561, 20):
        if any(abs(z_tr - zb) < 7.2 for zb in belt_heights):
            continue
        transom_zs.append(z_tr)
        z0, z1 = float(z_tr), float(z_tr) + 0.52
        tw0, tw1 = TWIST_RAD * (z0 / H), TWIST_RAD * (z1 / H)
        s0_in, s0_out = taper_at(z0) * 1.005, taper_at(z0) * 1.019
        s1_in, s1_out = taper_at(z1) * 1.005, taper_at(z1) * 1.019
        c0, sn0, c1, sn1 = math.cos(tw0), math.sin(tw0), math.cos(tw1), math.sin(tw1)
        tr_seg = 30
        ri_b, ri_t, ro_b, ro_t = [], [], [], []
        for iseg in range(tr_seg):
            th = 2.0 * math.pi * iseg / tr_seg
            xi0, yi0 = shanghai_tower_profile(th, r_scale=s0_in)
            xo0, yo0 = shanghai_tower_profile(th, r_scale=s0_out)
            xi1, yi1 = shanghai_tower_profile(th, r_scale=s1_in)
            xo1, yo1 = shanghai_tower_profile(th, r_scale=s1_out)
            ri_b.append(bm_belts.verts.new((xi0*c0 - yi0*sn0, xi0*sn0 + yi0*c0, z0)))
            ro_b.append(bm_belts.verts.new((xo0*c0 - yo0*sn0, xo0*sn0 + yo0*c0, z0)))
            ri_t.append(bm_belts.verts.new((xi1*c1 - yi1*sn1, xi1*sn1 + yi1*c1, z1)))
            ro_t.append(bm_belts.verts.new((xo1*c1 - yo1*sn1, xo1*sn1 + yo1*c1, z1)))
        for iseg in range(tr_seg):
            jn = (iseg + 1) % tr_seg
            bm_belts.faces.new((ro_b[iseg], ro_b[jn], ro_t[jn], ro_t[iseg]))
            bm_belts.faces.new((ri_t[iseg], ro_t[iseg], ro_t[jn], ri_t[jn]))
            bm_belts.faces.new((ro_b[iseg], ri_b[iseg], ri_b[jn], ro_b[jn]))

    # Intermediate Fine Twisted Horizontal Curtain-Wall Floor Spandrels (every 12m, skipping 20m transom & MEP overlaps)
    for z_sp in range(16, 560, 12):
        if any(abs(z_sp - zb) < 7.5 for zb in belt_heights):
            continue
        if any(abs(z_sp - zt) < 2.2 for zt in transom_zs):
            continue
        z0, z1 = float(z_sp), float(z_sp) + 0.85
        tw0, tw1 = TWIST_RAD * (z0 / H), TWIST_RAD * (z1 / H)
        s0, s1 = taper_at(z0) * 1.007, taper_at(z1) * 1.007
        c0, sn0, c1, sn1 = math.cos(tw0), math.sin(tw0), math.cos(tw1), math.sin(tw1)
        rb, rt = [], []
        for iseg in range(0, N_SEG, 2):
            th = 2.0 * math.pi * iseg / N_SEG
            x0, y0 = shanghai_tower_profile(th, r_scale=s0)
            x1, y1 = shanghai_tower_profile(th, r_scale=s1)
            rb.append(bm_belts.verts.new((x0*c0 - y0*sn0, x0*sn0 + y0*c0, z0)))
            rt.append(bm_belts.verts.new((x1*c1 - y1*sn1, x1*sn1 + y1*c1, z1)))
        nr = len(rb)
        for iseg in range(nr):
            jn = (iseg + 1) % nr
            bm_belts.faces.new((rb[iseg], rb[jn], rt[jn], rt[iseg]))

    # 24 Crisp 3D Projecting Vertical Glass Fin Mullions spiraling up the exterior (outer face + twin side cheeks!)
    for rib_i in range(24):
        th_rib = 2.0 * math.pi * rib_i / 24.0
        dth = 0.0052 if (rib_i % 2 == 0) else 0.0036
        rad_out_m = 1.024 if (rib_i % 2 == 0) else 1.020
        rad_in_m = 1.005
        prev = None
        for iz in range(0, N_Z + 1, 3):
            fz = iz / N_Z
            z_nom = fz * H
            if z_nom > 572.0:
                break
            tw = TWIST_RAD * fz
            sc_in = taper_at(z_nom) * rad_in_m
            sc_out = taper_at(z_nom) * rad_out_m
            ct, st = math.cos(tw), math.sin(tw)
            zz = min(z_nom, 571.0)
            # 4 verts per cross-section: [in_left, out_left, out_right, in_right]
            sec = []
            for th, sc in (
                (th_rib - dth, sc_in),
                (th_rib - dth, sc_out),
                (th_rib + dth, sc_out),
                (th_rib + dth, sc_in),
            ):
                px, py = shanghai_tower_profile(th, r_scale=sc)
                sec.append(bm_belts.verts.new((px*ct - py*st, px*st + py*ct, zz)))
            if prev is not None:
                # Left cheek, outer fin face, right cheek (strictly outward normals)
                bm_belts.faces.new((prev[0], prev[1], sec[1], sec[0]))
                bm_belts.faces.new((prev[1], prev[2], sec[2], sec[1]))
                bm_belts.faces.new((prev[2], prev[3], sec[3], sec[2]))
            prev = sec

    # 12 Additional Crisp Knife-Edge Twisting Vertical Glass Fins midway between major ribs (36 total vertical fins!)
    for rib_j in range(12):
        th_rib = 2.0 * math.pi * (rib_j + 0.5) / 12.0 + (math.pi / 24.0)
        dth = 0.0030
        prev = None
        for iz in range(0, N_Z + 1, 4):
            fz = iz / N_Z
            z_nom = fz * H
            if z_nom > 572.0:
                break
            tw = TWIST_RAD * fz
            sc_in = taper_at(z_nom) * 1.005
            sc_out = taper_at(z_nom) * 1.017
            ct, st = math.cos(tw), math.sin(tw)
            zz = min(z_nom, 571.0)
            sec = []
            for th, sc in ((th_rib - dth, sc_in), (th_rib, sc_out), (th_rib + dth, sc_in)):
                px, py = shanghai_tower_profile(th, r_scale=sc)
                sec.append(bm_belts.verts.new((px*ct - py*st, px*st + py*ct, zz)))
            if prev is not None:
                bm_belts.faces.new((prev[0], prev[1], sec[1], sec[0]))
                bm_belts.faces.new((prev[1], prev[2], sec[2], sec[1]))
            prev = sec

    # Top crown parapet metallic rim cap + OPEN HOLLOW SLANTED CROWN WELL WITH RADIAL STEEL SPACE-FRAME TRUSSES!
    # (1:1 architectural match to straight-down God's-Eye photo!)
    rim_in, rim_out = [], []
    tw_top = TWIST_RAD
    sc_top = taper_at(H)
    for iseg in range(N_SEG):
        th = 2.0 * math.pi * iseg / N_SEG
        xo, yo = shanghai_tower_profile(th, r_scale=sc_top * 1.015)
        xi, yi = shanghai_tower_profile(th, r_scale=sc_top * 0.86)
        ct, st = math.cos(tw_top), math.sin(tw_top)
        zc = slant_z_cap(th + tw_top)
        rim_out.append(bm_belts.verts.new((xo*ct - yo*st, xo*st + yo*ct, zc)))
        rim_in.append(bm_belts.verts.new((xi*ct - yi*st, xi*st + yi*ct, zc - 2.0)))
    for iseg in range(N_SEG):
        jn = (iseg + 1) % N_SEG
        bm_belts.faces.new((rim_out[iseg], rim_out[jn], rim_in[jn], rim_in[iseg]))

    # Inner hollow crown well vertical liner & radial space-frame steel truss grid (visible from top-down!)
    well_floor_z = 582.0
    inner_ring_top, inner_ring_bot = [], []
    for iseg in range(N_SEG):
        th = 2.0 * math.pi * iseg / N_SEG
        xi, yi = shanghai_tower_profile(th, r_scale=sc_top * 0.86)
        ct, st = math.cos(tw_top), math.sin(tw_top)
        rx, ry = xi*ct - yi*st, xi*st + yi*ct
        zc = slant_z_cap(th + tw_top) - 2.0
        inner_ring_top.append(bm_belts.verts.new((rx, ry, zc)))
        inner_ring_bot.append(bm_belts.verts.new((rx * 0.92, ry * 0.92, well_floor_z)))
    for iseg in range(N_SEG):
        jn = (iseg + 1) % N_SEG
        bm_belts.faces.new((inner_ring_bot[iseg], inner_ring_bot[jn], inner_ring_top[jn], inner_ring_top[iseg]))
    bm_belts.faces.new(inner_ring_bot)

    # 24 Radial steel space-frame trusses + 3 concentric damper rings inside the open slanted crown well!
    def add_bar(bm_t, p0, p1, w=0.45):
        v0, v1 = Vector(p0), Vector(p1)
        d = v1 - v0
        if d.length < 0.05:
            return
        z_ax = d.normalized()
        up = Vector((0, 0, 1)) if abs(z_ax.z) < 0.95 else Vector((1, 0, 0))
        x_ax = up.cross(z_ax).normalized() * w
        y_ax = z_ax.cross(x_ax).normalized() * w
        c0 = [bm_t.verts.new(v0 + x_ax), bm_t.verts.new(v0 + y_ax), bm_t.verts.new(v0 - x_ax), bm_t.verts.new(v0 - y_ax)]
        c1 = [bm_t.verts.new(v1 + x_ax), bm_t.verts.new(v1 + y_ax), bm_t.verts.new(v1 - x_ax), bm_t.verts.new(v1 - y_ax)]
        for k in range(4):
            kn = (k + 1) % 4
            bm_t.faces.new((c0[k], c0[kn], c1[kn], c1[k]))

    for r_idx in range(24):
        th = 2.0 * math.pi * r_idx / 24.0
        xo, yo = shanghai_tower_profile(th, r_scale=sc_top * 0.85)
        xi, yi = shanghai_tower_profile(th, r_scale=sc_top * 0.42)
        ct, st = math.cos(tw_top), math.sin(tw_top)
        zc_o = slant_z_cap(th + tw_top) - 3.0
        zc_i = slant_z_cap(th + tw_top) - 8.5
        p_out = (xo*ct - yo*st, xo*st + yo*ct, zc_o)
        p_in  = (xi*ct - yi*st, xi*st + yi*ct, zc_i)
        add_bar(bm_belts, p_out, p_in, w=0.38)
        # Secondary diagonal truss strut down to floor well
        add_bar(bm_belts, p_out, (p_in[0], p_in[1], well_floor_z + 4.0), w=0.25)

    for ring_frac in (0.42, 0.58, 0.72):
        pts_r = []
        for iseg in range(36):
            th = 2.0 * math.pi * iseg / 36.0
            xr, yr = shanghai_tower_profile(th, r_scale=sc_top * ring_frac)
            ct, st = math.cos(tw_top), math.sin(tw_top)
            zr = slant_z_cap(th + tw_top) - 3.5 - (0.85 - ring_frac) * 12.0
            pts_r.append((xr*ct - yr*st, xr*st + yr*ct, zr))
        for iseg in range(36):
            add_bar(bm_belts, pts_r[iseg], pts_r[(iseg + 1) % 36], w=0.36)

    # Central "Shanghai Eye" Tuned Mass Damper ring sculpture inside the open crown well
    tmd_pts = []
    for iseg in range(24):
        th = 2.0 * math.pi * iseg / 24.0
        tmd_pts.append((7.8 * math.cos(th), 7.8 * math.sin(th), well_floor_z + 10.5))
    for iseg in range(24):
        add_bar(bm_belts, tmd_pts[iseg], tmd_pts[(iseg + 1) % 24], w=0.55)
        if iseg % 3 == 0:
            add_bar(bm_belts, tmd_pts[iseg], (tmd_pts[iseg][0]*1.5, tmd_pts[iseg][1]*1.5, well_floor_z + 1.0), w=0.32)

    belts_obj = make_mesh_obj("SH_BeltsAndMullions", bm_belts, col, mat=mats["dark_mullion"], smooth=False)
    belts_obj.parent = root

    # --- C2. 8 Warm Recessed Sky-Lobby Atrium Decks visible behind the Double-Skin Glass! ---
    bm_sl = bmesh.new()
    for zb in belt_heights[:-1]:
        z0, z1 = zb + 6.0, zb + 9.2
        r_sl = 34.5 * (1.0 - 0.42 * ((zb / 580.0) ** 1.05))
        rb = [bm_sl.verts.new((r_sl * math.cos(2*math.pi*i/40), r_sl * math.sin(2*math.pi*i/40), z0)) for i in range(40)]
        rt = [bm_sl.verts.new((r_sl * math.cos(2*math.pi*i/40), r_sl * math.sin(2*math.pi*i/40), z1)) for i in range(40)]
        for i in range(40):
            inext = (i + 1) % 40
            bm_sl.faces.new((rb[i], rb[inext], rt[inext], rt[i]))
    sl_obj = make_mesh_obj("SH_SkyLobbyGlow", bm_sl, col, mat=mats["skylobby_glow"], smooth=True)
    sl_obj.parent = root

    # --- D. Iconic Wide Warm-Gold Spiraling V-Notch Spine (Z=12m -> Z=571m, stops cleanly BELOW Crown Welcome LED!) ---
    bm_sp = bmesh.new()
    prev = None
    for iz in range(1, N_Z):
        fz = iz / N_Z
        z_nom = fz * H
        if z_nom > 572.0:
            break
        tw = TWIST_RAD * fz
        sc = taper_at(z_nom) * 1.018
        pair = []
        for th in (-0.095, 0.095):  # Wider ~5.5m-7m architectural golden spiral spine (matches Ref Photos 0 & 1!)
            px, py = shanghai_tower_profile(th, r_scale=sc)
            ct, st = math.cos(tw), math.sin(tw)
            zz = min(z_nom, 571.5)
            pair.append(bm_sp.verts.new((px*ct - py*st, px*st + py*ct, zz)))
        if prev is not None:
            bm_sp.faces.new((prev[0], prev[1], pair[1], pair[0]))
        prev = pair
    sp_obj = make_mesh_obj("SH_SpiralNotchLED", bm_sp, col, mat=mats["sh_spiral_beam"], smooth=True)
    sp_obj.parent = root

    # --- E. Slanted Panoramic Crown LED Screen (Z = 574m -> crown rim - 4m) ---
    bm_cr = bmesh.new()
    uv_cr = bm_cr.loops.layers.uv.new("UVMap")
    cr_bot, cr_top = [], []
    for iseg in range(N_SEG):
        th = 2.0 * math.pi * iseg / N_SEG
        z0 = 574.0
        t0 = z0 / H
        tw0 = TWIST_RAD * t0
        z1 = slant_z_cap(th + TWIST_RAD) - 3.5
        t1 = z1 / H
        tw1 = TWIST_RAD * t1
        x0, y0 = shanghai_tower_profile(th, r_scale=taper_at(z0) * 1.023)
        x1, y1 = shanghai_tower_profile(th, r_scale=taper_at(z1) * 1.023)
        c0, s0 = math.cos(tw0), math.sin(tw0)
        c1, s1 = math.cos(tw1), math.sin(tw1)
        cr_bot.append(bm_cr.verts.new((x0*c0 - y0*s0, x0*s0 + y0*c0, z0)))
        cr_top.append(bm_cr.verts.new((x1*c1 - y1*s1, x1*s1 + y1*c1, z1)))
    for iseg in range(N_SEG):
        jn = (iseg + 1) % N_SEG
        u0, u1 = iseg / N_SEG, (iseg + 1) / N_SEG
        f = bm_cr.faces.new((cr_bot[iseg], cr_bot[jn], cr_top[jn], cr_top[iseg]))
        for lp, (u, v) in zip(f.loops, [(u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0)]):
            lp[uv_cr].uv = (u, v)
    cr_obj = make_mesh_obj("SH_CrownLED", bm_cr, col, mat=mats["sh_crown_led"], smooth=True)
    cr_obj.parent = root

    # --- F. Sculpted Multi-Tiered Curved Golden Commercial Podium + Stepped Plaza Outline (matches overhead ref photo!) ---
    bm_pod = bmesh.new()
    # 1. Curved wrap-around 6-story commercial annex wrapping South/East of Shanghai Tower (Z=0..34m)
    pod_arcs = [
        (40.0, 72.0, -145.0, 25.0, 0.0, 32.0, 28),
        (38.0, 62.0, -135.0, 15.0, 32.0, 38.0, 24),  # Stepped upper glass gallery roof tier
    ]
    for r_in, r_out, a_start, a_end, z0, z1, segs in pod_arcs:
        vo_b, vo_t, vi_b, vi_t = [], [], [], []
        for i in range(segs + 1):
            a = math.radians(a_start + (a_end - a_start) * i / segs)
            ca, sa = math.cos(a), math.sin(a)
            vo_b.append(bm_pod.verts.new((r_out * ca, r_out * sa, z0)))
            vo_t.append(bm_pod.verts.new((r_out * ca, r_out * sa, z1)))
            vi_b.append(bm_pod.verts.new((r_in  * ca, r_in  * sa, z0)))
            vi_t.append(bm_pod.verts.new((r_in  * ca, r_in  * sa, z1)))
        for i in range(segs):
            bm_pod.faces.new((vo_b[i], vo_b[i+1], vo_t[i+1], vo_t[i]))
            bm_pod.faces.new((vi_b[i+1], vi_b[i], vi_t[i], vi_t[i+1]))
            bm_pod.faces.new((vi_t[i], vo_t[i], vo_t[i+1], vi_t[i+1]))
        bm_pod.faces.new((vi_b[0], vo_b[0], vo_t[0], vi_t[0]))
        bm_pod.faces.new((vo_b[-1], vi_b[-1], vi_t[-1], vo_t[-1]))
    # 2. North-West retail entrance pavilion wing
    for (sx, sy, sz, tx, ty, tz) in [
        (54.0, 32.0, 24.0, -28.0, 34.0, 12.0),
        (36.0, 22.0, 16.0,  36.0, 32.0,  8.0),
    ]:
        res = bmesh.ops.create_cube(bm_pod, size=1.0)
        bmesh.ops.scale(bm_pod, vec=(sx, sy, sz), verts=res["verts"])
        bmesh.ops.translate(bm_pod, vec=(tx, ty, tz), verts=res["verts"])
    pod_obj = make_mesh_obj("SH_Podium", bm_pod, col, mat=mats["podium_warm"], smooth=False)
    pod_obj.parent = root

    # 3. Sculpted Stepped Plaza Terrace & Illuminated Architectural Coping Outline (crisp silhouette from top-down!)
    bm_plaza = bmesh.new()
    for r_p, z0, z1 in [(78.0, 0.0, 2.2), (66.0, 2.2, 4.0)]:
        segs = 48
        rb = [bm_plaza.verts.new((r_p * math.cos(2*math.pi*i/segs), r_p * math.sin(2*math.pi*i/segs), z0)) for i in range(segs)]
        rt = [bm_plaza.verts.new((r_p * math.cos(2*math.pi*i/segs), r_p * math.sin(2*math.pi*i/segs), z1)) for i in range(segs)]
        for i in range(segs):
            inext = (i + 1) % segs
            bm_plaza.faces.new((rb[i], rb[inext], rt[inext], rt[i]))
        bm_plaza.faces.new(rt)
    # Crisp roof parapet coping rim on curved podium (Z=32.2m & 38.2m) so podium contour pops from top-down!
    for r_out, zc, a_s, a_e in [(72.2, 32.3, -145.0, 25.0), (62.2, 38.3, -135.0, 15.0)]:
        segs = 28
        for i in range(segs):
            a0 = math.radians(a_s + (a_e - a_s) * i / segs)
            a1 = math.radians(a_s + (a_e - a_s) * (i + 1) / segs)
            r_in = r_out - 2.0
            v0 = bm_plaza.verts.new((r_in * math.cos(a0), r_in * math.sin(a0), zc))
            v1 = bm_plaza.verts.new((r_out * math.cos(a0), r_out * math.sin(a0), zc))
            v2 = bm_plaza.verts.new((r_out * math.cos(a1), r_out * math.sin(a1), zc))
            v3 = bm_plaza.verts.new((r_in * math.cos(a1), r_in * math.sin(a1), zc))
            bm_plaza.faces.new((v0, v1, v2, v3))
    plaza_obj = make_mesh_obj("SH_PlazaBase", bm_plaza, col, mat=mats["plaza_outline"], smooth=False)
    plaza_obj.parent = root

    bm_ps = bmesh.new()
    bmesh.ops.create_cube(bm_ps, size=1.0)
    bmesh.ops.scale(bm_ps, vec=(26.0, 1.2, 18.0), verts=bm_ps.verts)
    bmesh.ops.translate(bm_ps, vec=(32.0, -72.6, 18.0), verts=bm_ps.verts)
    ps_obj = make_mesh_obj("SH_PodiumScreen", bm_ps, col, mat=mats["podium_screen"], smooth=False)
    ps_obj.parent = root

    # --- G. Aviation Obstruction Red Beacons on Crown Rim ---
    for idx, deg in enumerate([35, 155, 275]):
        th = math.radians(deg)
        px, py = shanghai_tower_profile(th - TWIST_RAD, r_scale=sc_top * 0.96)
        ct, st = math.cos(TWIST_RAD), math.sin(TWIST_RAD)
        zc = slant_z_cap(th) + 1.8
        b = add_red_beacon(col, f"SH_Beacon_{idx}", (px*ct - py*st, px*st + py*ct, zc), radius=1.4, mat=mats["beacon"])
        b.parent = root

    return root


# ---------------------------------------------------------------------------
# 2. SHANGHAI WORLD FINANCIAL CENTER (上海环球金融中心 / SWFC, 492.0 m)
# ---------------------------------------------------------------------------
def swfc_section_pts(z, H=492.0, half_w=29.0):
    """
    Exact KPF SWFC geometry:
    Square 58m x 58m at base; two opposite diagonal faces slice inward from Z=80m to Z=492m,
    converging into a narrow 58m x 10.5m chisel ridge at Z=492m.
    Returns 6 counter-clockwise (x, y) vertices in local rotated frame where chisel ridge lies along X!
    """
    # Let local X be the ridge direction (diagonal of the original square!), local Y be the thickness direction.
    # Actually, let's build in the natural square frame rotated 45 deg so:
    # At Z=0: diamond with half-diagonal D = half_w * sqrt(2) = 41.0m -> X in [-41, 41], Y in [-41, 41]
    # Wait: SWFC's two opposing slanted planes cut perpendicular to one diagonal (say Y axis)!
    # At Z=0, Y_cut = 41.0m (no cut -> pure square rotated 45 deg).
    # As Z rises from 70m -> 492m, Y_cut decreases smoothly from 41.0m -> 5.2m!
    D = half_w * math.sqrt(2.0)  # 41.01m
    t = max(0.0, min(1.0, (z - 55.0) / (H - 55.0)))
    # Slight curved arc chamfer like the real SWFC
    y_cut = D * (1.0 - 0.875 * (t ** 0.94))
    y_cut = max(5.2, y_cut)
    # Intersect |x| + |y| <= D with |y| <= y_cut -> yields 6 vertices (hexagon morphing to sharp rectangle!)
    x_int = max(0.01, D - y_cut)
    # Slight gentle vertical taper on outer X tips (41m -> 32m at top, real ridge width ~58m -> half ~29m)
    x_scale = 1.0 - 0.28 * (z / H)
    pts = [
        ( D * x_scale,     0.0),
        ( x_int * x_scale, y_cut),
        (-x_int * x_scale, y_cut),
        (-D * x_scale,     0.0),
        (-x_int * x_scale, -y_cut),
        ( x_int * x_scale, -y_cut),
    ]
    return pts


def build_swfc(col, mats, cx, cy, rot_deg=42.0):
    """
    Build 1:1 SWFC (492m) with TRUE HOLLOW TRAPEZOIDAL SKY PORTAL ('bottle opener')
    by splitting the loft cleanly into:
      - Main lower/mid body: Z = 0 -> 418m
      - Left & Right sloped legs flanking the trapezoidal portal: Z = 418m -> 468m
      - Top 100F skywalk bridge slab: Z = 468m -> 492m
      - Crisp ice-blue/cyan diagonal contour LED strips + upper triangular horizontal LED ribs!
    """
    root = bpy.data.objects.new("Hero_SWFC_Root", None)
    root.location = (cx, cy, 0.0)
    root.rotation_euler = (0.0, 0.0, math.radians(rot_deg))
    link_obj(root, col)

    H = 492.0
    Z_PORT_BOT = 416.0
    Z_PORT_TOP = 468.0

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # --- A. Main Tower Body (Z = 0 -> 416m) ---
    z_levels = [0.0, 20.0, 55.0] + [55.0 + (Z_PORT_BOT - 55.0) * i / 36.0 for i in range(1, 37)]
    rings = []
    for z in z_levels:
        pts = swfc_section_pts(z, H=H)
        rings.append([bm.verts.new((x, y, z)) for (x, y) in pts])

    for iz in range(len(rings) - 1):
        v0 = z_levels[iz] / H
        v1 = z_levels[iz + 1] / H
        for k in range(6):
            kn = (k + 1) % 6
            u0, u1 = k / 6.0, (k + 1) / 6.0
            f = bm.faces.new((rings[iz][k], rings[iz][kn], rings[iz+1][kn], rings[iz+1][k]))
            for lp, (u, v) in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                lp[uv].uv = (u * 2.0, v)

    # Cap portal floor sill at Z = 416m
    bm.faces.new(rings[-1])

    # --- B. Left & Right Portal Piers (Z = 416m -> 468m, creating TRUE HOLLOW TRAPEZOID!) ---
    # At Z=416, outer X half-width ~ 31.1m; portal inner half-width widens from 16.5m (bottom) -> 21.5m (top)!
    def add_portal_pier(side_sign):
        # side_sign = +1 (right pier) or -1 (left pier)
        p_zs = [Z_PORT_BOT + (Z_PORT_TOP - Z_PORT_BOT) * i / 8.0 for i in range(9)]
        prings = []
        for z in p_zs:
            t = (z - Z_PORT_BOT) / (Z_PORT_TOP - Z_PORT_BOT)
            pts = swfc_section_pts(z, H=H)
            x_out    = abs(pts[0][0])
            x_corner = abs(pts[1][0])  # Exact match to main body & top bridge chamfer corner (ZERO step/overhang!)
            y_c      = abs(pts[1][1])
            # Trapezoidal portal opening: wider at top (t=1) than at bottom (t=0)!
            x_in  = 16.5 + 5.2 * t
            if side_sign > 0:
                sec = [(x_out, 0.0), (x_corner, y_c), (x_in, y_c), (x_in, -y_c), (x_corner, -y_c)]
            else:
                sec = [(-x_in, -y_c), (-x_in, y_c), (-x_corner, y_c), (-x_out, 0.0), (-x_corner, -y_c)]
            prings.append([bm.verts.new((x, y, z)) for (x, y) in sec])
        for iz in range(len(prings) - 1):
            v0, v1 = p_zs[iz] / H, p_zs[iz+1] / H
            n = len(prings[iz])
            for k in range(n):
                kn = (k + 1) % n
                f = bm.faces.new((prings[iz][k], prings[iz][kn], prings[iz+1][kn], prings[iz+1][k]))
                for lp, (u, v) in zip(f.loops, [(k/n, v0), ((k+1)/n, v0), ((k+1)/n, v1), (k/n, v1)]):
                    lp[uv].uv = (u, v)

    add_portal_pier(+1)
    add_portal_pier(-1)

    # --- C. Top 100F Skywalk Bridge Crown (Z = 468m -> 492m) ---
    b_zs = [Z_PORT_TOP + (H - Z_PORT_TOP) * i / 5.0 for i in range(6)]
    brings = []
    for z in b_zs:
        pts = swfc_section_pts(z, H=H)
        brings.append([bm.verts.new((x, y, z)) for (x, y) in pts])
    # Underside of skywalk bridge
    bm.faces.new(list(reversed(brings[0])))
    for iz in range(len(brings) - 1):
        v0, v1 = b_zs[iz] / H, b_zs[iz+1] / H
        for k in range(6):
            kn = (k + 1) % 6
            f = bm.faces.new((brings[iz][k], brings[iz][kn], brings[iz+1][kn], brings[iz+1][k]))
            for lp, (u, v) in zip(f.loops, [(k/6, v0), ((k+1)/6, v0), ((k+1)/6, v1), (k/6, v1)]):
                lp[uv].uv = (u, v)
    # Top roof cap + Iconic Recessed 100F Skywalk Glass Skylight Box & Rooftop Parapet (exact match to top-down photo!)
    bm.faces.new(brings[-1])

    swfc_obj = make_mesh_obj("SWFC_MainBody", bm, col, mat=mats["swfc_glass"], smooth=False)
    swfc_obj.parent = root

    # Recessed 100F Skywalk Roof Skylight Gallery & Mechanical Parapet Rim (visible from straight above!)
    bm_rf = bmesh.new()
    res = bmesh.ops.create_cube(bm_rf, size=1.0)
    bmesh.ops.scale(bm_rf, vec=(42.0, 6.2, 2.2), verts=res["verts"])
    bmesh.ops.translate(bm_rf, vec=(0.0, 0.0, H + 1.1), verts=res["verts"])
    # 12 Transversal steel skylight roof truss ribs spanning the 100F glass observation gallery
    for rx_i in range(-18, 19, 3):
        res_r = bmesh.ops.create_cube(bm_rf, size=1.0)
        bmesh.ops.scale(bm_rf, vec=(0.55, 6.8, 2.7), verts=res_r["verts"])
        bmesh.ops.translate(bm_rf, vec=(float(rx_i), 0.0, H + 1.35), verts=res_r["verts"])
    rf_obj = make_mesh_obj("SWFC_RoofSkylight", bm_rf, col, mat=mats["steel"], smooth=False)
    rf_obj.parent = root

    # Illuminated 97F Lower Skywalk Gallery (Z=416.5..421m) + 100F Upper Skywalk Skylight (Z=467..473m & Roof Z=494m)
    bm_rgl = bmesh.new()
    for sx, sy, sz, tz in [
        (34.0, 3.8, 0.65, H + 2.45),     # 100F Roof glass skylight glow
        (32.5, 11.2, 4.2, Z_PORT_BOT + 2.2),  # 97F Lower Portal Observation Bridge glowing glass gallery!
        (42.0, 8.2, 4.4, Z_PORT_TOP - 2.2),   # 100F Upper Portal Observation Bridge ceiling/gallery glow!
    ]:
        res_g = bmesh.ops.create_cube(bm_rgl, size=1.0)
        bmesh.ops.scale(bm_rgl, vec=(sx, sy, sz), verts=res_g["verts"])
        bmesh.ops.translate(bm_rgl, vec=(0.0, 0.0, tz), verts=res_g["verts"])
    rgl_obj = make_mesh_obj("SWFC_RoofSkywalkGlow", bm_rgl, col, mat=mats["skylobby_glow"], smooth=False)
    rgl_obj.parent = root

    # --- C2. 3D Exterior Dark-Anodized Structural Steel Frame & Horizontal Spandrels (Z=24..416m) ---
    bm_sf = bmesh.new()
    def add_sf_bar(p0, p1, w=0.38):
        v0, v1 = Vector(p0), Vector(p1)
        d = v1 - v0
        if d.length < 0.05:
            return
        z_ax = d.normalized()
        up = Vector((0, 0, 1)) if abs(z_ax.z) < 0.95 else Vector((1, 0, 0))
        x_ax = up.cross(z_ax).normalized() * w
        y_ax = z_ax.cross(x_ax).normalized() * w
        c0 = [bm_sf.verts.new(v0 + x_ax), bm_sf.verts.new(v0 + y_ax), bm_sf.verts.new(v0 - x_ax), bm_sf.verts.new(v0 - y_ax)]
        c1 = [bm_sf.verts.new(v1 + x_ax), bm_sf.verts.new(v1 + y_ax), bm_sf.verts.new(v1 - x_ax), bm_sf.verts.new(v1 - y_ax)]
        for k in range(4):
            kn = (k + 1) % 4
            bm_sf.faces.new((c0[k], c0[kn], c1[kn], c1[k]))

    # Horizontal 3D curtain-wall spandrel bands every 14m up the shaft
    for z_sp in range(28, 415, 14):
        pts = swfc_section_pts(float(z_sp), H=H)
        for k in range(6):
            kn = (k + 1) % 6
            p0 = Vector((pts[k][0], pts[k][1], 0.0));  p0 += p0.normalized() * 0.28
            p1 = Vector((pts[kn][0], pts[kn][1], 0.0)); p1 += p1.normalized() * 0.28
            add_sf_bar((p0.x, p0.y, z_sp), (p1.x, p1.y, z_sp), w=0.36)
    # 2 Sharp vertical ridge mullions at the outer chisel blades (indices 0 & 3) running seamlessly Z=0 -> 492m!
    ridge_zs = z_levels + [429.0, 442.0, 455.0, 468.0, 480.0, H]
    for k in (0, 3):
        for iz in range(0, len(ridge_zs) - 1, 2):
            izn = min(len(ridge_zs) - 1, iz + 2)
            p0 = swfc_section_pts(ridge_zs[iz], H=H)[k]
            p1 = swfc_section_pts(ridge_zs[izn], H=H)[k]
            v0 = Vector((p0[0], p0[1], 0.0)); v0 += v0.normalized() * 0.35
            v1 = Vector((p1[0], p1[1], 0.0)); v1 += v1.normalized() * 0.35
            add_sf_bar((v0.x, v0.y, ridge_zs[iz]), (v1.x, v1.y, ridge_zs[izn]), w=0.52)
    sf_obj = make_mesh_obj("SWFC_SteelFrame", bm_sf, col, mat=mats["dark_mullion"], smooth=False)
    sf_obj.parent = root

    # --- C2b. 3D Portal Space-Frame Trusses (94F/97F/100F Skywalks + Soffit Beams) & KPF Facade Mega-Diagrid ---
    bm_tr = bmesh.new()

    def add_tr_bar(p0, p1, w=0.26):
        v0, v1 = Vector(p0), Vector(p1)
        d = v1 - v0
        if d.length < 0.05:
            return
        z_ax = d.normalized()
        up = Vector((0, 0, 1)) if abs(z_ax.z) < 0.95 else Vector((1, 0, 0))
        x_ax = up.cross(z_ax).normalized() * w
        y_ax = z_ax.cross(x_ax).normalized() * w
        c0 = [bm_tr.verts.new(v0 + x_ax), bm_tr.verts.new(v0 + y_ax), bm_tr.verts.new(v0 - x_ax), bm_tr.verts.new(v0 - y_ax)]
        c1 = [bm_tr.verts.new(v1 + x_ax), bm_tr.verts.new(v1 + y_ax), bm_tr.verts.new(v1 - x_ax), bm_tr.verts.new(v1 - y_ax)]
        for k in range(4):
            kn = (k + 1) % 4
            bm_tr.faces.new((c0[k], c0[kn], c1[kn], c1[k]))

    # 1) 94F/97F Lower Skywalk Observation Bridge Warren Space-Frame Truss (Z = 416.25..420.95m)
    n_bays_97 = 8
    xs_97 = [-16.4 + 32.8 * i / n_bays_97 for i in range(n_bays_97 + 1)]
    z97_b, z97_t = Z_PORT_BOT + 0.30, Z_PORT_BOT + 4.90
    y97 = 5.85
    for sy in (+1.0, -1.0):
        # Continuous top & bottom bridge chords + outer portal sill beams (Y = +/-10.1m)
        add_tr_bar((xs_97[0], sy * y97, z97_b), (xs_97[-1], sy * y97, z97_b), w=0.28)
        add_tr_bar((xs_97[0], sy * y97, z97_t), (xs_97[-1], sy * y97, z97_t), w=0.28)
        add_tr_bar((xs_97[0], sy * 10.1, z97_b), (xs_97[-1], sy * 10.1, z97_b), w=0.30)
        for i in range(n_bays_97 + 1):
            add_tr_bar((xs_97[i], sy * y97, z97_b), (xs_97[i], sy * y97, z97_t), w=0.20)
            if i < n_bays_97:
                # Alternating Warren diagonal truss web
                if i % 2 == 0:
                    add_tr_bar((xs_97[i], sy * y97, z97_b), (xs_97[i + 1], sy * y97, z97_t), w=0.20)
                else:
                    add_tr_bar((xs_97[i], sy * y97, z97_t), (xs_97[i + 1], sy * y97, z97_b), w=0.20)
    # Transverse 97F roof & floor cross-beams + portal deck transverse soffit ribs
    for i in range(n_bays_97 + 1):
        add_tr_bar((xs_97[i], -y97, z97_t), (xs_97[i], y97, z97_t), w=0.22)
        add_tr_bar((xs_97[i], -10.1, z97_b), (xs_97[i], 10.1, z97_b), w=0.22)

    # 2) 100F Upper Skywalk Observation Bridge Space-Frame Truss & Underside Soffit Beams (Z = 463.3..474.0m)
    n_bays_100 = 10
    xs_100 = [-21.5 + 43.0 * i / n_bays_100 for i in range(n_bays_100 + 1)]
    z100_b, z100_t = Z_PORT_TOP - 4.70, Z_PORT_TOP - 0.18
    y100 = 4.45
    y_sof = 6.55
    for sy in (+1.0, -1.0):
        add_tr_bar((xs_100[0], sy * y100, z100_b), (xs_100[-1], sy * y100, z100_b), w=0.28)
        add_tr_bar((xs_100[0], sy * y100, z100_t), (xs_100[-1], sy * y100, z100_t), w=0.28)
        # Longitudinal underside soffit edge beams flanking the upper portal ceiling
        add_tr_bar((xs_100[0], sy * y_sof, z100_t), (xs_100[-1], sy * y_sof, z100_t), w=0.30)
        for i in range(n_bays_100 + 1):
            add_tr_bar((xs_100[i], sy * y100, z100_b), (xs_100[i], sy * y100, z100_t), w=0.20)
            if i < n_bays_100:
                if i % 2 == 0:
                    add_tr_bar((xs_100[i], sy * y100, z100_b), (xs_100[i + 1], sy * y100, z100_t), w=0.20)
                else:
                    add_tr_bar((xs_100[i], sy * y100, z100_t), (xs_100[i + 1], sy * y100, z100_b), w=0.20)
        # Diagonal knee-brace haunches tying sloped portal piers into the 100F skywalk bridge soffit
        for sx in (-1.0, +1.0):
            x_pier_lo = sx * (16.5 + 5.2 * ((455.0 - Z_PORT_BOT) / (Z_PORT_TOP - Z_PORT_BOT)))
            add_tr_bar((x_pier_lo, sy * 5.6, 455.0), (sx * 15.2, sy * 5.2, z100_t), w=0.32)
            add_tr_bar((x_pier_lo, sy * 5.6, 455.0), (sx * 17.6, sy * y100, z100_b), w=0.24)
    # Transverse 100F underside soffit beams & glass-floor bridge cross-ties
    for i in range(n_bays_100 + 1):
        add_tr_bar((xs_100[i], -y_sof, z100_t), (xs_100[i], y_sof, z100_t), w=0.24)
        add_tr_bar((xs_100[i], -y100, z100_b), (xs_100[i], y100, z100_b), w=0.20)

    # 3) 100F Upper Observatory Glazed Band Diagonal Structural Lattice (Z = 468.0..474.0m)
    z_obs0, z_obs1 = Z_PORT_TOP, 474.0
    pts_o0 = swfc_section_pts(z_obs0, H=H)
    pts_o1 = swfc_section_pts(z_obs1, H=H)
    y_o0, y_o1 = abs(pts_o0[1][1]) + 0.35, abs(pts_o1[1][1]) + 0.35
    n_obs = 8
    for sy in (+1.0, -1.0):
        add_tr_bar((-22.5, sy * y_o1, z_obs1), (22.5, sy * y_o1, z_obs1), w=0.24)
        for i in range(n_obs):
            xa = -22.4 + 44.8 * i / n_obs
            xb = -22.4 + 44.8 * (i + 1) / n_obs
            xm = 0.5 * (xa + xb)
            add_tr_bar((xa, sy * y_o0, z_obs0), (xm, sy * y_o1, z_obs1), w=0.18)
            add_tr_bar((xm, sy * y_o1, z_obs1), (xb, sy * y_o0, z_obs0), w=0.18)

    # 4) Sloped Portal Pier Inner-Reveal Structural Ribs (Z = 416..468m)
    y_pb = abs(swfc_section_pts(Z_PORT_BOT, H=H)[1][1])
    y_pt = abs(swfc_section_pts(Z_PORT_TOP, H=H)[1][1])
    for sx in (-1.0, +1.0):
        for yf in (-0.75, 0.0, 0.75):
            add_tr_bar((sx * 16.45, yf * y_pb, Z_PORT_BOT), (sx * 21.65, yf * y_pt, Z_PORT_TOP), w=0.24)
        for zm in (429.0, 442.0, 455.0):
            tm = (zm - Z_PORT_BOT) / (Z_PORT_TOP - Z_PORT_BOT)
            xm = sx * (16.45 + 5.2 * tm)
            ym = abs(swfc_section_pts(zm, H=H)[1][1]) * 0.92
            add_tr_bar((xm, -ym, zm), (xm, ym, zm), w=0.22)

    # 5) KPF Giant Diagonal Chamfered Triangular Facades: Subtle 3D Recessed Steel Mega-Diagrid (+0.35m relief!)
    diag_zs = [60.0, 120.0, 180.0, 240.0, 300.0, 358.0, Z_PORT_BOT]
    # 5a) Primary +Y and -Y giant chamfered diagonal faces (3 chord segments per diagonal to hug curved arc chamfer)
    for ti in range(len(diag_zs) - 1):
        za, zb = diag_zs[ti], diag_zs[ti + 1]
        for sy in (+1.0, -1.0):
            for dir_sign in (+1, -1):
                n_ch = 3
                prev_pt = None
                for ci in range(n_ch + 1):
                    u = ci / float(n_ch)
                    zc = za + (zb - za) * u
                    pts_c = swfc_section_pts(zc, H=H)
                    xc_max = abs(pts_c[1][0])
                    yc_rel = abs(pts_c[1][1]) + 0.35
                    xc = (-xc_max + 2.0 * xc_max * u) if dir_sign > 0 else (xc_max - 2.0 * xc_max * u)
                    cur_pt = (xc, sy * yc_rel, zc)
                    if prev_pt is not None:
                        add_tr_bar(prev_pt, cur_pt, w=0.30)
                    prev_pt = cur_pt
            # Horizontal mega-tier transfer tie across the chamfered face
            if ti > 0:
                pts_a = swfc_section_pts(za, H=H)
                xa_m = abs(pts_a[1][0])
                ya_r = abs(pts_a[1][1]) + 0.35
                add_tr_bar((-xa_m, sy * ya_r, za), (xa_m, sy * ya_r, za), w=0.28)

    # 5b) Four tapering side triangular facets: matching KPF structural mega-diagrid (+0.35m outward normal relief)
    side_edges = [(0, 1), (2, 3), (3, 4), (5, 0)]
    for ti in range(len(diag_zs) - 1):
        za, zb = diag_zs[ti], diag_zs[ti + 1]
        for k0, k1 in side_edges:
            for dir_sign in (+1, -1):
                prev_pt = None
                for ci in range(3):
                    u = ci / 2.0
                    zc = za + (zb - za) * u
                    pts_c = swfc_section_pts(zc, H=H)
                    pa = Vector((pts_c[k0][0], pts_c[k0][1], 0.0))
                    pb = Vector((pts_c[k1][0], pts_c[k1][1], 0.0))
                    ev = pb - pa
                    if ev.length < 0.2:
                        continue
                    out_n = Vector((ev.y, -ev.x, 0.0)).normalized()
                    if out_n.dot(0.5 * (pa + pb)) < 0:
                        out_n = -out_n
                    t_edge = u if dir_sign > 0 else (1.0 - u)
                    pos = pa.lerp(pb, t_edge) + out_n * 0.35
                    cur_pt = (pos.x, pos.y, zc)
                    if prev_pt is not None:
                        add_tr_bar(prev_pt, cur_pt, w=0.28)
                    prev_pt = cur_pt

    tr_obj = make_mesh_obj("SWFC_SkywalkTrusses", bm_tr, col, mat=mats["dark_mullion"], smooth=False)
    tr_obj.parent = root

    # --- C3. Sculpted 4-Story SWFC Architectural Podium & Stepped Plaza Outline (Z=0..24m) ---
    bm_spod = bmesh.new()
    for sx, sy, sz, tx, ty, tz in [
        (72.0, 68.0, 22.0, -4.0, -4.0, 11.0),
        (56.0, 48.0,  6.0, -4.0, -4.0, 25.0),
    ]:
        res = bmesh.ops.create_cube(bm_spod, size=1.0)
        bmesh.ops.scale(bm_spod, vec=(sx, sy, sz), verts=res["verts"])
        bmesh.ops.translate(bm_spod, vec=(tx, ty, tz), verts=res["verts"])
    spod_obj = make_mesh_obj("SWFC_Podium", bm_spod, col, mat=mats["podium_warm"], smooth=False)
    spod_obj.parent = root

    bm_splz = bmesh.new()
    for sx, sy, sz, tx, ty, tz in [
        (88.0, 84.0, 2.4, -4.0, -4.0, 1.2),   # Ground architectural plaza apron
        (74.0, 70.0, 0.9, -4.0, -4.0, 22.4),  # Illuminated podium roof coping frame
    ]:
        res = bmesh.ops.create_cube(bm_splz, size=1.0)
        bmesh.ops.scale(bm_splz, vec=(sx, sy, sz), verts=res["verts"])
        bmesh.ops.translate(bm_splz, vec=(tx, ty, tz), verts=res["verts"])
    splz_obj = make_mesh_obj("SWFC_PlazaBase", bm_splz, col, mat=mats["plaza_outline"], smooth=False)
    splz_obj.parent = root

    # --- D. Iconic Cyan / Ice-Blue Diagonal Contour LED Strips + Upper Triangular Face Horizontal Ribs! ---
    bm_led = bmesh.new()

    def add_tube_segment(p0, p1, r=0.55):
        v0, v1 = Vector(p0), Vector(p1)
        d = v1 - v0
        L = d.length
        if L < 0.05:
            return
        z_ax = d.normalized()
        up = Vector((0, 0, 1)) if abs(z_ax.z) < 0.95 else Vector((1, 0, 0))
        x_ax = up.cross(z_ax).normalized()
        y_ax = z_ax.cross(x_ax).normalized()
        ring0, ring1 = [], []
        for s in range(6):
            ang = 2.0 * math.pi * s / 6.0
            off = (x_ax * math.cos(ang) + y_ax * math.sin(ang)) * r
            ring0.append(bm_led.verts.new(v0 + off))
            ring1.append(bm_led.verts.new(v1 + off))
        for s in range(6):
            sn = (s + 1) % 6
            bm_led.faces.new((ring0[s], ring0[sn], ring1[sn], ring1[s]))

    # 1. Four diagonal chamfer contour strips from Z=55m to Z=492m (indices 1, 2, 4, 5 of section!)
    led_zs = [55.0 + (H - 55.0) * i / 32.0 for i in range(33)]
    for corner_idx in (1, 2, 4, 5):
        for i in range(len(led_zs) - 1):
            p0 = swfc_section_pts(led_zs[i], H=H)[corner_idx]
            p1 = swfc_section_pts(led_zs[i + 1], H=H)[corner_idx]
            # Push slightly outward by 0.45m so zero z-fighting!
            v0 = Vector((p0[0], p0[1], 0.0))
            v1 = Vector((p1[0], p1[1], 0.0))
            v0 += v0.normalized() * 0.45
            v1 += v1.normalized() * 0.45
            add_tube_segment((v0.x, v0.y, led_zs[i]), (v1.x, v1.y, led_zs[i + 1]), r=0.58)

    # 2. Top crown perimeter LED bar & trapezoidal sky-portal frame!
    top_pts = swfc_section_pts(H, H=H)
    for k in range(6):
        kn = (k + 1) % 6
        add_tube_segment((top_pts[k][0], top_pts[k][1], H + 0.3), (top_pts[kn][0], top_pts[kn][1], H + 0.3), r=0.65)
    # Portal inner glow frame on both +Y and -Y faces
    y_bot = abs(swfc_section_pts(Z_PORT_BOT, H=H)[1][1]) + 0.45
    y_top = abs(swfc_section_pts(Z_PORT_TOP, H=H)[1][1]) + 0.45
    for sy in (+1.0, -1.0):
        a = (-16.5, sy * y_bot, Z_PORT_BOT)
        b = ( 16.5, sy * y_bot, Z_PORT_BOT)
        c = ( 21.7, sy * y_top, Z_PORT_TOP)
        d = (-21.7, sy * y_top, Z_PORT_TOP)
        add_tube_segment(a, b, r=0.55)
        add_tube_segment(b, c, r=0.55)
        add_tube_segment(c, d, r=0.55)
        add_tube_segment(d, a, r=0.55)

    # 3. Signature Crisp Horizontal Electric Cobalt-Blue LED Louvers across Upper Slanted Cut Faces (Z = 205m -> 490m, sleek 0.24m bars so dark sapphire glass breathes!)
    z_rib = 205.0
    while z_rib <= 489.0:
        pts = swfc_section_pts(z_rib, H=H)
        y_c = abs(pts[1][1]) + 0.44
        x_l, x_r = pts[2][0], pts[1][0]
        if Z_PORT_BOT < z_rib < Z_PORT_TOP:
            t = (z_rib - Z_PORT_BOT) / (Z_PORT_TOP - Z_PORT_BOT)
            x_in = 16.5 + 5.2 * t
            for sy in (+1.0, -1.0):
                add_tube_segment((x_l, sy * y_c, z_rib), (-x_in, sy * y_c, z_rib), r=0.22)
                add_tube_segment((x_in, sy * y_c, z_rib), (x_r, sy * y_c, z_rib), r=0.22)
        else:
            for sy in (+1.0, -1.0):
                add_tube_segment((x_l, sy * y_c, z_rib), (x_r, sy * y_c, z_rib), r=0.24)
        z_rib += 3.8

    led_obj = make_mesh_obj("SWFC_CyanLEDs", bm_led, col, mat=mats["swfc_cyan_led"], smooth=False)
    led_obj.parent = root

    # --- E. Aviation Obstruction Red Beacons ---
    for idx, sx in enumerate([-26.0, 26.0]):
        b = add_red_beacon(col, f"SWFC_Beacon_{idx}", (sx, 0.0, H + 1.8), radius=1.3, mat=mats["beacon"])
        b.parent = root

    return root


# ---------------------------------------------------------------------------
# 3. JIN MAO TOWER (金茂大厦, 420.5 m)
# ---------------------------------------------------------------------------
def jin_mao_cross_polygon(half_size, notch):
    """
    SOM Adrian Smith's notched cross-octagonal floor plan for Jin Mao Tower:
    A square of [-S, S] with 2-step corner re-entrant notches on all 4 corners (20 vertices!).
    """
    s = half_size
    n1 = s - notch
    n2 = s - notch * 0.45
    # Generate 1st quadrant (5 verts), mirror/rotate 4x counter-clockwise
    q1 = [
        (s,   -n1),
        (s,    n1),
        (n2,   n1),
        (n2,   n2),
        (n1,   n2),
    ]
    pts = []
    for k in range(4):
        ang = k * math.pi * 0.5
        ca, sa = int(round(math.cos(ang))), int(round(math.sin(ang)))
        for x, y in q1:
            pts.append((x * ca - y * sa, x * sa + y * ca))
    return pts


def build_jin_mao_tower(col, mats, cx, cy, rot_deg=15.0):
    root = bpy.data.objects.new("Hero_JinMao_Root", None)
    root.location = (cx, cy, 0.0)
    root.rotation_euler = (0.0, 0.0, math.radians(rot_deg))
    link_obj(root, col)

    # Authentic Chinese number-8 progressive shortening setback tiers (total main shaft ~368m)
    tier_heights = [64.0, 56.0, 48.0, 42.0, 36.0, 30.0, 25.0, 21.0, 17.0, 14.0, 11.0, 8.5]
    # Total = 372.5m, followed by 5-tier illuminated pagoda crown (372.5 -> 403m) + pinnacle spire (403 -> 420.5m)

    bm_glass = bmesh.new()
    uv_g = bm_glass.loops.layers.uv.new("UVMap")
    bm_steel = bmesh.new()
    bm_glow  = bmesh.new()

    z_cur = 0.0
    base_half = 26.5  # 53m x 53m base footprint

    def add_jm_bar(bm_t, p0, p1, w=0.22):
        v0, v1 = Vector(p0), Vector(p1)
        d = v1 - v0
        if d.length < 0.05:
            return
        z_ax = d.normalized()
        up = Vector((0, 0, 1)) if abs(z_ax.z) < 0.95 else Vector((1, 0, 0))
        x_ax = up.cross(z_ax).normalized() * w
        y_ax = z_ax.cross(x_ax).normalized() * w
        c0 = [bm_t.verts.new(v0 + x_ax), bm_t.verts.new(v0 + y_ax), bm_t.verts.new(v0 - x_ax), bm_t.verts.new(v0 - y_ax)]
        c1 = [bm_t.verts.new(v1 + x_ax), bm_t.verts.new(v1 + y_ax), bm_t.verts.new(v1 - x_ax), bm_t.verts.new(v1 - y_ax)]
        for k in range(4):
            kn = (k + 1) % 4
            bm_t.faces.new((c0[k], c0[kn], c1[kn], c1[k]))

    def add_stepped_cornice(bm_t, pts_in, pts_mid, pts_out, z_bot, z_mid, z_top):
        """Crisp 2-step overhanging stainless-steel Art Deco pagoda setback cornice (strict outward CCW winding)."""
        nc = len(pts_in)
        vi_b = [bm_t.verts.new((x, y, z_bot)) for (x, y) in pts_in]
        vm_b = [bm_t.verts.new((x, y, z_bot)) for (x, y) in pts_mid]
        vo_m = [bm_t.verts.new((x, y, z_mid)) for (x, y) in pts_out]
        vo_t = [bm_t.verts.new((x, y, z_top)) for (x, y) in pts_out]
        vi_t = [bm_t.verts.new((x, y, z_top)) for (x, y) in pts_in]
        for k in range(nc):
            kn = (k + 1) % nc
            # Lower soffit (-Z), beveled lower step-out, outer vertical fascia (+R), top coping ledge (+Z)
            bm_t.faces.new((vm_b[k], vi_b[k], vi_b[kn], vm_b[kn]))
            bm_t.faces.new((vm_b[k], vm_b[kn], vo_m[kn], vo_m[k]))
            bm_t.faces.new((vo_m[k], vo_m[kn], vo_t[kn], vo_t[k]))
            bm_t.faces.new((vi_t[k], vo_t[k], vo_t[kn], vi_t[kn]))

    for idx, th in enumerate(tier_heights):
        frac = idx / float(len(tier_heights))
        hs = base_half * (1.0 - 0.36 * frac)
        notch = hs * 0.30
        pts = jin_mao_cross_polygon(hs, notch)
        z0, z1 = z_cur, z_cur + th
        n = len(pts)

        # Tier glass shaft
        r0 = [bm_glass.verts.new((x, y, z0)) for (x, y) in pts]
        r1 = [bm_glass.verts.new((x, y, z1)) for (x, y) in pts]
        for k in range(n):
            kn = (k + 1) % n
            f = bm_glass.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
            for lp, (u, v) in zip(f.loops, [(k/n, z0/375.0), ((k+1)/n, z0/375.0), ((k+1)/n, z1/375.0), (k/n, z1/375.0)]):
                lp[uv_g].uv = (u * 3.0, v)
        bm_glass.faces.new(r1)  # Setback terrace roof cap

        # Signature dense vertical brushed stainless-steel mullion fins (+0.12m clearance off glass -> ZERO z-fighting per blender-asset-qa!)
        def add_jm_fin(px, py, out_dir, w_fin, d_fin, za, zb, bm_target=bm_steel):
            tang = Vector((-out_dir.y, out_dir.x, 0.0))
            p_base = Vector((px, py, 0.0)) + out_dir * (d_fin * 0.5 + 0.12)
            corners = [
                p_base - tang * w_fin - out_dir * d_fin * 0.5,
                p_base + tang * w_fin - out_dir * d_fin * 0.5,
                p_base + tang * w_fin + out_dir * d_fin * 0.5,
                p_base - tang * w_fin + out_dir * d_fin * 0.5,
            ]
            fb = [bm_target.verts.new((c.x, c.y, za)) for c in corners]
            ft = [bm_target.verts.new((c.x, c.y, zb)) for c in corners]
            for s in range(4):
                sn = (s + 1) % 4
                bm_target.faces.new((fb[s], fb[sn], ft[sn], ft[s]))
            bm_target.faces.new(ft)

        for k in range(n):
            x, y = pts[k]
            vec = Vector((x, y, 0.0))
            out_v = vec.normalized()
            tang_v = Vector((-out_v.y, out_v.x, 0.0))
            # Refined fluted twin corner-fin columns along all 8 primary octagonal corners (k % 5 in (0, 1))!
            if (k % 5) in (0, 1):
                add_jm_fin(x, y, out_v, 0.34, 0.86, z0, z1 + 0.78)
                for fl_s in (-1.0, +1.0):
                    fx = x + tang_v.x * (0.58 * fl_s)
                    fy = y + tang_v.y * (0.58 * fl_s)
                    add_jm_fin(fx, fy, out_v, 0.17, 1.04, z0, z1 + 0.82)
            else:
                add_jm_fin(x, y, out_v, 0.34, 0.90 if (k % 5 == 3) else 0.78, z0, z1 + 0.6)
            # Add intermediate vertical brushed-steel mullions every ~3.4m across every wide bay!
            xn, yn = pts[(k + 1) % n]
            edge_v = Vector((xn - x, yn - y, 0.0))
            edge_l = edge_v.length
            if edge_l > 6.5:
                n_sub = max(2, int(edge_l / 3.5))
                out_n = Vector((edge_v.y, -edge_v.x, 0.0)).normalized()
                if out_n.dot(Vector((0.5*(x+xn), 0.5*(y+yn), 0.0))) < 0:
                    out_n = -out_n
                for si in range(1, n_sub):
                    f = si / float(n_sub)
                    add_jm_fin(x + edge_v.x * f, y + edge_v.y * f, out_n, 0.22, 0.52, z0, z1 + 0.3)

        # Horizontal brushed-steel floor spandrel bands every ~14m within tall lower/mid tiers
        z_sp = z0 + 14.0
        while z_sp < z1 - 4.0:
            pts_sp = jin_mao_cross_polygon(hs + 0.28, notch * 0.98)
            sb = [bm_steel.verts.new((px, py, z_sp)) for (px, py) in pts_sp]
            st = [bm_steel.verts.new((px, py, z_sp + 0.65)) for (px, py) in pts_sp]
            for k in range(n):
                kn = (k + 1) % n
                bm_steel.faces.new((sb[k], sb[kn], st[kn], st[k]))
            z_sp += 14.0

        # 88F Observatory & Crown Gallery Mullions (Z = 340m..372.5m on upper main tiers 9, 10, 11)
        if z1 > 340.0:
            z_obs_step = 4.2
            z_om = max(340.5, z0 + 3.8)
            while z_om < z1 - 1.8:
                pts_om = jin_mao_cross_polygon(hs + 0.32, notch * 0.98)
                ob = [bm_steel.verts.new((px, py, z_om)) for (px, py) in pts_om]
                ot = [bm_steel.verts.new((px, py, z_om + 0.42)) for (px, py) in pts_om]
                for k in range(n):
                    kn = (k + 1) % n
                    bm_steel.faces.new((ob[k], ob[kn], ot[kn], ot[k]))
                z_om += z_obs_step
            # Subtle illuminated 88F observation gallery vertical mullions at cardinal/diagonal face centers
            for k in (0, 5, 10, 15):
                kn = (k + 1) % n
                mx = 0.5 * (pts[k][0] + pts[kn][0])
                my = 0.5 * (pts[k][1] + pts[kn][1])
                out_m = Vector((mx, my, 0.0)).normalized()
                tang_m = Vector((-out_m.y, out_m.x, 0.0))
                for offs in (-3.2, 0.0, 3.2):
                    add_jm_fin(mx + tang_m.x * offs, my + tang_m.y * offs, out_m, 0.14, 0.34, max(340.0, z0 + 0.6), z1 - 1.4, bm_target=bm_glow)

        # Refined slender warm-gold pagoda setback cornice band (0.9m-1.4m thin architectural wash, NOT thick white bar!)
        cornice_h = max(0.85, min(1.5, th * 0.035))
        pts_out = jin_mao_cross_polygon(hs + 0.40, notch * 0.96)
        gb = [bm_glow.verts.new((x, y, z1 - cornice_h)) for (x, y) in pts_out]
        gt = [bm_glow.verts.new((x, y, z1 + 0.15)) for (x, y) in pts_out]
        for k in range(n):
            kn = (k + 1) % n
            bm_glow.faces.new((gb[k], gb[kn], gt[kn], gt[k]))

        # Stepped projecting stainless-steel horizontal spandrel cornice overhanging each pagoda setback tier!
        pts_c_in  = jin_mao_cross_polygon(hs + 0.04, notch)
        pts_c_mid = jin_mao_cross_polygon(hs + 0.54, notch * 0.95)
        pts_c_out = jin_mao_cross_polygon(hs + 0.88, notch * 0.92)
        add_stepped_cornice(bm_steel, pts_c_in, pts_c_mid, pts_c_out, z1 + 0.18, z1 + 0.46, z1 + 0.80)

        z_cur = z1

    # --- Tiered Octagonal Pagoda Crown (Z = 372.5m -> 404.5m): Dark Glass + Brushed Steel Open-Lattice + Stepped Eaves! ---
    # (Eliminates solid glowing white cone — matches Reference Photos 0 & 1!)
    crown_tiers = [
        (372.5, 381.0, 14.5),
        (381.0, 388.5, 11.2),
        (388.5, 395.0,  8.2),
        (395.0, 400.5,  5.5),
        (400.5, 404.5,  3.2),
    ]
    oct_corner_indices = [0, 1, 5, 6, 10, 11, 15, 16]
    prev_crown_oct = None
    for c_idx, (z0, z1, rad) in enumerate(crown_tiers):
        pts = jin_mao_cross_polygon(rad, rad * 0.28)
        n = len(pts)
        # Main crown tier body in dark reflective glass + steel structure
        cb = [bm_glass.verts.new((x, y, z0)) for (x, y) in pts]
        ct = [bm_glass.verts.new((x * 0.90, y * 0.90, z1)) for (x, y) in pts]
        for k in range(n):
            kn = (k + 1) % n
            bm_glass.faces.new((cb[k], cb[kn], ct[kn], ct[k]))
        bm_glass.faces.new(ct)
        # Thin 1.0m champagne-gold accent trim ring at each crown step only
        gb = [bm_glow.verts.new((x * 1.03, y * 1.03, z1 - 1.0)) for (x, y) in pts]
        gt = [bm_glow.verts.new((x * 0.93, y * 0.93, z1 + 0.15)) for (x, y) in pts]
        for k in range(n):
            kn = (k + 1) % n
            bm_glow.faces.new((gb[k], gb[kn], gt[kn], gt[k]))
        # Stepped projecting stainless-steel pagoda eave cornice at each crown setback tier (tiers 13..16 + crown cap!)
        pts_ci = [(x * 0.89, y * 0.89) for (x, y) in pts]
        pts_cm = [(x * 0.98, y * 0.98) for (x, y) in pts]
        pts_co = [(x * 1.08, y * 1.08) for (x, y) in pts]
        add_stepped_cornice(bm_steel, pts_ci, pts_cm, pts_co, z1 + 0.17, z1 + 0.38, z1 + 0.62)

        # Crown steel vertical filigree corner ribs + illuminated gallery mullions on lower crown (Z=372.5..388.5m)
        for k in range(0, n, 2):
            px, py = pts[k]
            add_jm_fin(px * 0.98, py * 0.98, Vector((px, py, 0.0)).normalized(), 0.24, 0.55, z0, z1 + 0.4)
        if z0 < 385.0:
            for k in (0, 5, 10, 15):
                kn = (k + 1) % n
                mx = 0.5 * (pts[k][0] + pts[kn][0]) * 0.98
                my = 0.5 * (pts[k][1] + pts[kn][1]) * 0.98
                add_jm_fin(mx, my, Vector((mx, my, 0.0)).normalized(), 0.14, 0.34, z0 + 0.5, z1 - 1.1, bm_target=bm_glow)

        # Detailed 88F Open-Lattice Crown Spire Ribs & Diagonal Cross-Bracing connecting all 8 octagonal corners!
        oct_bot = [(pts[k][0] * 1.04, pts[k][1] * 1.04, z0) for k in oct_corner_indices]
        oct_top = [(pts[k][0] * 0.95, pts[k][1] * 0.95, z1) for k in oct_corner_indices]
        for oi in range(8):
            oin = (oi + 1) % 8
            # Tapered exterior open-lattice spire rib along each octagonal corner
            add_jm_bar(bm_steel, oct_bot[oi], oct_top[oi], w=0.24 - 0.02 * c_idx)
            # Open-lattice diagonal X-bracing framing every crown face
            add_jm_bar(bm_steel, oct_bot[oi], oct_top[oin], w=0.14)
            add_jm_bar(bm_steel, oct_bot[oin], oct_top[oi], w=0.14)
            # Continuous diagonal stepped transition rib from previous crown tier
            if prev_crown_oct is not None:
                add_jm_bar(bm_steel, prev_crown_oct[oi], oct_bot[oi], w=0.22)
        prev_crown_oct = oct_top

    # 8 Delicate Flying-Buttress Open-Lattice Spire Ribs sweeping from Crown Top onto the Needle Pinnacle (Z=404.5..411m)
    if prev_crown_oct is not None:
        for oi in range(8):
            p_base = prev_crown_oct[oi]
            ang_sp = math.atan2(p_base[1], p_base[0])
            add_jm_bar(bm_steel, p_base, (1.65 * math.cos(ang_sp), 1.65 * math.sin(ang_sp), 407.0), w=0.18)
            add_jm_bar(bm_steel, (p_base[0] * 0.72, p_base[1] * 0.72, 404.5), (1.30 * math.cos(ang_sp), 1.30 * math.sin(ang_sp), 410.5), w=0.14)

    # --- Stainless Steel Needle Pinnacle Spire (Z = 404.5m -> 420.5m) + 4 Stepped Steel Collar Rings ---
    sp_seg = 12
    rb = [bm_steel.verts.new((1.6 * math.cos(2*math.pi*i/sp_seg), 1.6 * math.sin(2*math.pi*i/sp_seg), 404.0)) for i in range(sp_seg)]
    rt = [bm_steel.verts.new((0.18 * math.cos(2*math.pi*i/sp_seg), 0.18 * math.sin(2*math.pi*i/sp_seg), 420.5)) for i in range(sp_seg)]
    for i in range(sp_seg):
        inext = (i + 1) % sp_seg
        bm_steel.faces.new((rb[i], rb[inext], rt[inext], rt[i]))
    bm_steel.faces.new(rt)
    for zc, rc in [(407.0, 2.2), (410.5, 1.75), (414.0, 1.3), (417.5, 0.85)]:
        cb = [bm_steel.verts.new((rc * math.cos(2*math.pi*i/sp_seg), rc * math.sin(2*math.pi*i/sp_seg), zc - 0.35)) for i in range(sp_seg)]
        ct = [bm_steel.verts.new((rc * math.cos(2*math.pi*i/sp_seg), rc * math.sin(2*math.pi*i/sp_seg), zc + 0.35)) for i in range(sp_seg)]
        for i in range(sp_seg):
            inext = (i + 1) % sp_seg
            bm_steel.faces.new((cb[i], cb[inext], ct[inext], ct[i]))
        bm_steel.faces.new(ct)

    g_obj = make_mesh_obj("JinMao_Glass", bm_glass, col, mat=mats["jinmao_glass"], smooth=False)
    s_obj = make_mesh_obj("JinMao_SteelRibsAndSpire", bm_steel, col, mat=mats["steel"], smooth=False)
    l_obj = make_mesh_obj("JinMao_TierUplights", bm_glow, col, mat=mats["jinmao_tier_light"], smooth=False)
    for o in (g_obj, s_obj, l_obj):
        o.parent = root

    # --- Sculpted 6-Story Jin Mao Architectural Podium & Landscaped Plaza Outline (Z=0..28m) ---
    bm_jpod = bmesh.new()
    for sx, sy, sz, tx, ty, tz in [
        (68.0, 56.0, 24.0,  20.0,  0.0, 12.0),  # East commercial / Grand Hyatt podium wing
        (42.0, 68.0, 18.0, -14.0, -6.0,  9.0),  # South-West gallery annex
        (36.0, 32.0,  5.5,  24.0,  0.0, 26.5),  # Stepped atrium skylight penthouse
    ]:
        res = bmesh.ops.create_cube(bm_jpod, size=1.0)
        bmesh.ops.scale(bm_jpod, vec=(sx, sy, sz), verts=res["verts"])
        bmesh.ops.translate(bm_jpod, vec=(tx, ty, tz), verts=res["verts"])
    jpod_obj = make_mesh_obj("JinMao_Podium", bm_jpod, col, mat=mats["podium_warm"], smooth=False)
    jpod_obj.parent = root

    bm_jplz = bmesh.new()
    for sx, sy, sz, tx, ty, tz in [
        (88.0, 80.0, 2.2,  8.0, -2.0,  1.1),  # Stepped perimeter plaza outline
        (70.0, 58.0, 0.9, 20.0,  0.0, 24.4),  # Illuminated podium roof parapet coping
    ]:
        res = bmesh.ops.create_cube(bm_jplz, size=1.0)
        bmesh.ops.scale(bm_jplz, vec=(sx, sy, sz), verts=res["verts"])
        bmesh.ops.translate(bm_jplz, vec=(tx, ty, tz), verts=res["verts"])
    jplz_obj = make_mesh_obj("JinMao_PlazaBase", bm_jplz, col, mat=mats["plaza_outline"], smooth=False)
    jplz_obj.parent = root

    # --- Mid-Tower Synchronized 'I ♥ SH' Media Accent Panels (4 main faces, Z = 185m..245m) ---
    bm_mp = bmesh.new()
    uv_mp = bm_mp.loops.layers.uv.new("UVMap")
    # Tier 3/4 outer face is around half_size ~ 23.0m
    r_pan = 23.4
    pw = 11.5
    z_p0, z_p1 = 175.0, 232.0
    for ang_deg in (0, 90, 180, 270):
        ang = math.radians(ang_deg)
        nrm = Vector((math.cos(ang), math.sin(ang), 0.0))
        tng = Vector((-math.sin(ang), math.cos(ang), 0.0))
        c0 = nrm * r_pan - tng * pw
        c1 = nrm * r_pan + tng * pw
        v0 = bm_mp.verts.new((c0.x, c0.y, z_p0))
        v1 = bm_mp.verts.new((c1.x, c1.y, z_p0))
        v2 = bm_mp.verts.new((c1.x, c1.y, z_p1))
        v3 = bm_mp.verts.new((c0.x, c0.y, z_p1))
        f = bm_mp.faces.new((v0, v1, v2, v3))
        for lp, (u, v) in zip(f.loops, [(0.0, 0.25), (1.0, 0.25), (1.0, 0.88), (0.0, 0.88)]):
            lp[uv_mp].uv = (u, v)
    mp_obj = make_mesh_obj("JinMao_MediaPanel", bm_mp, col, mat=mats["jinmao_media"], smooth=False)
    mp_obj.parent = root

    # --- Red Aviation Beacon at Pinnacle Tip ---
    b = add_red_beacon(col, "JinMao_Beacon", (0.0, 0.0, 421.2), radius=1.25, mat=mats["beacon"])
    b.parent = root

    return root


def build_all_three_towers(landmarks):
    col = get_or_create_collection("Hero_ThreePieceSuite")
    mats = build_tower_materials()
    sh = landmarks["shanghai_tower"]
    sw = landmarks["swfc"]
    jm = landmarks["jin_mao_tower"]

    r_sh = build_shanghai_tower(col, mats, sh["x"], sh["y"], base_rot_deg=-15.0)
    r_sw = build_swfc(col, mats, sw["x"], sw["y"], rot_deg=118.0)  # Portal faces WSW-ENE toward riverfront & drone!
    r_jm = build_jin_mao_tower(col, mats, jm["x"], jm["y"], rot_deg=15.0)
    return {"shanghai_tower": r_sh, "swfc": r_sw, "jin_mao": r_jm, "mats": mats}
