"""
Master Scene Builder for Shanghai Three-Piece Suite (上海三件套) Aerial & Drone Night Show.
Applies Blender 5.3 + Cycles OptiX best practices (blender-core, blender-time-of-day,
blender-rendering, blender-asset-qa):
  - 1:1 Three-Piece Suite (Shanghai Tower 632m, SWFC 492m, Jin Mao 420.5m)
  - Real OSM Lujiazui + Huangpu River + Puxi Bund (3,186 buildings + 712 glowing roads)
  - Surrounding Hero Landmarks (Oriental Pearl, Aurora Plaza LED, Citigroup LED, IFC Twins, BOC, Bund)
  - Dynamic 3D Volumetric Advection Clouds wrapping around the towers (glowing warm city-lit undersides!)
  - Multi-stage Time-of-Day (Blue Hour -> Deep Night) + synchronized bottom-to-top 'I ♥ SH' Light Show
  - 4 Production Cameras (Video A 16:9 & 9:16 Aerial Overhead, Video B 16:9 & 9:16 Drone Dive/Orbit)
  - Blender 5.3 AgX Punchy + Compositor Fog Glow Glare
  - Saves master .blend and renders 3 Phase-1 lookdev hero stills for user review!
"""
import json
import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

SCRIPT_DIR = r"D:\AI\gemini\shanghai_lujiazui_3towers"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from build_three_towers import build_all_three_towers, get_or_create_collection, link_obj, add_frame_driver
from build_landmarks_and_city import build_all_city_and_landmarks

OSM_JSON = os.path.join(SCRIPT_DIR, "osm_lujiazui.json")
BLEND_OUT = os.path.join(SCRIPT_DIR, "shanghai_3towers_master.blend")
STILL_DIR = os.path.join(SCRIPT_DIR, "stills_phase1")
os.makedirs(STILL_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# Reset & Configure Cycles OptiX GPU (RTX 3070) + Blender 5.3 Compositor
# ---------------------------------------------------------------------------
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.frame_start = 1
    scene.frame_end = 240
    scene.render.fps = 24
    return scene


def setup_cycles_optix(scene, samples=96):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    used = []
    for d in prefs.devices:
        d.use = (d.type == "OPTIX")
        if d.use:
            used.append(d.name)
    scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPTIX"
    scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"

    # Light paths & volume tuning (clean fast clouds + crisp glass reflections!)
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.volume_bounces = 2
    scene.cycles.volume_biased = True
    scene.cycles.volume_step_rate = 1.8
    scene.cycles.volume_max_steps = 128
    scene.cycles.sample_clamp_indirect = 8.0
    scene.cycles.use_light_tree = True
    scene.render.use_persistent_data = False  # Prevents VRAM accumulation on 8GB RTX 3070!

    # Color management: Heavy Cinematic Film HDR (AgX - Medium High Contrast + deep shadow weight)
    scene.view_settings.view_transform = "AgX"
    for look_try in ("AgX - Medium High Contrast", "AgX - Punchy", "AgX - High Contrast"):
        try:
            scene.view_settings.look = look_try
            break
        except TypeError:
            continue
    scene.view_settings.exposure = -0.35

    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    print("Cycles OPTIX enabled on:", used, "| Look:", scene.view_settings.look)


def setup_compositor_53(scene):
    """
    Blender 5.3 Heavy Cinematic HDR Film Grading Stack + Atmospheric Horizon Mist Pass:
      - Mist pass (start=1500m, depth=5800m) seamlessly blends distant city/river/horizon into
        a velvety warm-slate urban night sky haze -> ZERO hard world borders or black sky cuts!
      - Optical Bloom Glare -> White Point -> Heavy Contrast -> Purkinje Saturation -> Output.
    """
    scene.view_layers[0].use_pass_mist = True
    scene.view_layers[0].use_pass_environment = True
    scene.world.mist_settings.use_mist = True
    scene.world.mist_settings.start = 1350.0
    scene.world.mist_settings.depth = 4800.0
    scene.world.mist_settings.falloff = "QUADRATIC"

    ng = bpy.data.node_groups.new("Comp_ShanghaiNight", "CompositorNodeTree")
    scene.compositing_node_group = ng
    scene.render.use_compositing = True
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")

    rl = ng.nodes.new("CompositorNodeRLayers")
    rl.location = (-780, 0)
    img = rl.outputs["Image"]

    # 0. GENIUS Seamless Environment-Pass Horizon Mist (distant geometry dissolves 1:1 into actual layered cloudy World Env pass -> ZERO seam & 100% sky clouds preserved!)
    if "Mist" in rl.outputs and "Env" in rl.outputs:
        mist_mix = ng.nodes.new("ShaderNodeMix")
        mist_mix.location = (-380, 0)
        mist_mix.data_type = "RGBA"
        ng.links.new(rl.outputs["Mist"], mist_mix.inputs["Factor"])
        ng.links.new(img, mist_mix.inputs["A"])
        ng.links.new(rl.outputs["Env"], mist_mix.inputs["B"])
        img = mist_mix.outputs["Result"]

    # 1. Optical Film Bloom / Halation (ultra-subtle cinema lens bloom, NOT exaggerated neon!)
    glare = ng.nodes.new("CompositorNodeGlare")
    glare.location = (-240, 0)
    glare.inputs["Type"].default_value = "Bloom"
    if "Quality" in glare.inputs:
        glare.inputs["Quality"].default_value = "High"
    glare.inputs["Threshold"].default_value = 1.65
    glare.inputs["Strength"].default_value = 0.14
    glare.inputs["Size"].default_value = 0.55
    ng.links.new(img, glare.inputs["Image"])
    img = glare.outputs["Image"]

    # 2. Heavy Cinematic Film Color Balance (verified Blender 5.3 White Point + Bright/Contrast!)
    cb = ng.nodes.new("CompositorNodeColorBalance")
    cb.location = (-20, 0)
    if "Type" in cb.inputs:
        cb.inputs["Type"].default_value = "White Point"
    if "Input Temperature" in cb.inputs:
        cb.inputs["Input Temperature"].default_value = 6100.0
    ng.links.new(img, cb.inputs["Image"])
    img = cb.outputs["Image"]

    # 3. Heavy Filmic Contrast Punch (deep obsidian blacks + crisp HDR highlights!)
    bc = ng.nodes.new("CompositorNodeBrightContrast")
    bc.location = (160, 0)
    if "Bright" in bc.inputs:
        bc.inputs["Bright"].default_value = -0.015
    if "Contrast" in bc.inputs:
        bc.inputs["Contrast"].default_value = 0.08
    ng.links.new(img, bc.inputs["Image"])
    img = bc.outputs["Image"]

    # 4. Purkinje Nocturnal Film Saturation (rich moody film tone!)
    hsv = ng.nodes.new("CompositorNodeHueSat")
    hsv.location = (360, 0)
    hsv.inputs["Saturation"].default_value = 0.88
    hsv.inputs["Value"].default_value = 1.00
    ng.links.new(img, hsv.inputs["Image"])
    img = hsv.outputs["Image"]

    out = ng.nodes.new("NodeGroupOutput")
    out.location = (560, 0)
    ng.links.new(img, out.inputs[0])


# ---------------------------------------------------------------------------
# REAL 4K Poly Haven Shanghai Bund Night HDRI + Heavy Cinematic Lighting Rig!
# (Uses Light Path dual-world: authentic 4K EXR HDRI for glass reflections & ambient,
#  paired with deep cinematic night-sky backdrop so zero HDR horizon distortion!)
# ---------------------------------------------------------------------------
def setup_world_and_lights(scene):
    world = bpy.data.worlds.new("World_ShanghaiNightHDR")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    lp  = nt.nodes.new("ShaderNodeLightPath")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])

    # --- Branch A: REAL 4K Shanghai Bund HDRI (for glass reflections, metallic ribs & rich HDR lighting!) ---
    bg_hdr = nt.nodes.new("ShaderNodeBackground")
    hdri_dir = os.path.join(SCRIPT_DIR, "hdri")
    sh_exr = os.path.join(hdri_dir, "shanghai_bund_4k.exr")
    tw_exr = os.path.join(hdri_dir, "kloppenheim_02_puresky_4k.exr")

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp_h = nt.nodes.new("ShaderNodeMapping")
    mp_h.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(25.0))
    nt.links.new(tc.outputs["Generated"], mp_h.inputs["Vector"])

    night_fac = nt.nodes.new("ShaderNodeValue")
    add_frame_driver(night_fac, "min(1.0, max(0.0, (frame - 10.0) / 65.0))")

    if os.path.exists(sh_exr):
        env_night = nt.nodes.new("ShaderNodeTexEnvironment")
        env_night.image = bpy.data.images.load(sh_exr, check_existing=True)
        nt.links.new(mp_h.outputs["Vector"], env_night.inputs["Vector"])
        if os.path.exists(tw_exr):
            env_twi = nt.nodes.new("ShaderNodeTexEnvironment")
            env_twi.image = bpy.data.images.load(tw_exr, check_existing=True)
            nt.links.new(mp_h.outputs["Vector"], env_twi.inputs["Vector"])
            # Blue-hour twilight HDRI -> Shanghai Bund Night HDRI transition!
            hdr_mix = nt.nodes.new("ShaderNodeMix"); hdr_mix.data_type = "RGBA"
            nt.links.new(night_fac.outputs[0], hdr_mix.inputs["Factor"])
            nt.links.new(env_twi.outputs["Color"], hdr_mix.inputs["A"])
            nt.links.new(env_night.outputs["Color"], hdr_mix.inputs["B"])
            nt.links.new(hdr_mix.outputs["Result"], bg_hdr.inputs["Color"])
        else:
            nt.links.new(env_night.outputs["Color"], bg_hdr.inputs["Color"])
        hdr_str = nt.nodes.new("ShaderNodeValue")
        add_frame_driver(hdr_str, "0.42 - 0.10 * min(1.0, max(0.0, (frame - 10.0) / 65.0))")
        nt.links.new(hdr_str.outputs[0], bg_hdr.inputs["Strength"])
        print("Loaded REAL 4K Shanghai Bund HDRI:", sh_exr)
    else:
        bg_hdr.inputs["Color"].default_value = (0.04, 0.07, 0.14, 1.0)
        bg_hdr.inputs["Strength"].default_value = 0.45

    # --- Branch B: Multi-Layered Atmospheric Night Sky (4-band Urban Glow -> Twilight Indigo -> Starry Zenith + High Cirrus Streaks!) ---
    bg_cam = nt.nodes.new("ShaderNodeBackground")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])

    # 4-tier sky vertical elevation gradient:
    # z <= 0.06: warm amber-slate urban light-pollution horizon
    # z ~ 0.18:  smoky blue-hour / twilight slate band
    # z ~ 0.45:  deep royal midnight indigo
    # z >= 0.78: deep velvet starry zenith
    sky_ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = sky_ramp.color_ramp
    cr.elements[0].position = 0.00; cr.elements[0].color = (0.026, 0.028, 0.042, 1.0)  # Seamless deep mist horizon (matches Mist pass!)
    cr.elements[1].position = 0.14; cr.elements[1].color = (0.022, 0.036, 0.072, 1.0)  # Smoky twilight slate-blue band
    e2 = cr.elements.new(0.40);     e2.color             = (0.010, 0.018, 0.044, 1.0)  # Deep royal midnight indigo
    e3 = cr.elements.new(0.82);     e3.color             = (0.003, 0.005, 0.014, 1.0)  # Deep obsidian starry zenith
    elev_cl = nt.nodes.new("ShaderNodeMapRange")
    elev_cl.inputs["From Min"].default_value = -0.02; elev_cl.inputs["From Max"].default_value = 0.85; elev_cl.clamp = True
    nt.links.new(sep.outputs["Z"], elev_cl.inputs["Value"])
    nt.links.new(elev_cl.outputs["Result"], sky_ramp.inputs["Fac"])

    # Blue-hour tint blend (frames 1..75 smoothly deepen from blue-hour twilight to rich midnight!)
    bh_col = nt.nodes.new("ShaderNodeMix"); bh_col.data_type = "RGBA"; bh_col.blend_type = "ADD"
    nt.links.new(sky_ramp.outputs["Color"], bh_col.inputs["A"])
    bh_col.inputs["B"].default_value = (0.025, 0.058, 0.145, 1.0)
    inv_nf = nt.nodes.new("ShaderNodeMath"); inv_nf.operation = "SUBTRACT"; inv_nf.inputs[0].default_value = 1.0
    nt.links.new(night_fac.outputs[0], inv_nf.inputs[1])
    nt.links.new(inv_nf.outputs[0], bh_col.inputs["Factor"])

    # Subtle high-altitude nocturnal sky cloud streaks (gives the night sky genuine photographic depth!)
    mp_sc = nt.nodes.new("ShaderNodeMapping")
    mp_sc.inputs["Scale"].default_value = (1.6, 4.8, 8.5)
    nt.links.new(tc.outputs["Generated"], mp_sc.inputs["Vector"])
    drv_sc = mp_sc.inputs["Location"].driver_add("default_value", 0).driver
    drv_sc.type = "SCRIPTED"; drv_sc.expression = "frame * 0.0025"
    n_sc = nt.nodes.new("ShaderNodeTexNoise")
    n_sc.inputs["Scale"].default_value = 3.2; n_sc.inputs["Detail"].default_value = 7.0; n_sc.inputs["Roughness"].default_value = 0.62
    nt.links.new(mp_sc.outputs["Vector"], n_sc.inputs["Vector"])
    sc_rmp = nt.nodes.new("ShaderNodeMapRange")
    sc_rmp.inputs["From Min"].default_value = 0.46; sc_rmp.inputs["From Max"].default_value = 0.78
    sc_rmp.inputs["To Min"].default_value = 0.0; sc_rmp.inputs["To Max"].default_value = 0.55; sc_rmp.clamp = True
    nt.links.new(n_sc.outputs["Fac"], sc_rmp.inputs["Value"])
    # Mask sky clouds strictly above horizon (z > 0.03)
    z_sky = nt.nodes.new("ShaderNodeMapRange")
    z_sky.inputs["From Min"].default_value = 0.02; z_sky.inputs["From Max"].default_value = 0.18; z_sky.clamp = True
    nt.links.new(sep.outputs["Z"], z_sky.inputs["Value"])
    sc_mask = nt.nodes.new("ShaderNodeMath"); sc_mask.operation = "MULTIPLY"
    nt.links.new(sc_rmp.outputs["Result"], sc_mask.inputs[0]); nt.links.new(z_sky.outputs["Result"], sc_mask.inputs[1])

    sky_with_clouds = nt.nodes.new("ShaderNodeMix"); sky_with_clouds.data_type = "RGBA"
    nt.links.new(sc_mask.outputs[0], sky_with_clouds.inputs["Factor"])
    nt.links.new(bh_col.outputs["Result"], sky_with_clouds.inputs["A"])
    sky_with_clouds.inputs["B"].default_value = (0.115, 0.155, 0.235, 1.0)  # Rich moonlit silver-indigo high night clouds (NO artificial stars!)

    nt.links.new(sky_with_clouds.outputs["Result"], bg_cam.inputs["Color"])
    bg_str = nt.nodes.new("ShaderNodeValue")
    add_frame_driver(bg_str, "0.95 - 0.18 * min(1.0, max(0.0, (frame - 10.0) / 65.0))")
    nt.links.new(bg_str.outputs[0], bg_cam.inputs["Strength"])

    nt.links.new(bg_hdr.outputs["Background"], mix_sh.inputs[1])
    nt.links.new(bg_cam.outputs["Background"], mix_sh.inputs[2])

    # Sculpted Cinema Rim Moonlight + Visible Photorealistic Moon & Lunar Halo (per blender-time-of-day Rule 4!)
    l_col = get_or_create_collection("Env_Lighting")

    # 1. Hard Rim Moonlight (angle 0.6 deg for crisp metallic highlights & real architectural shadows!)
    moon_data = bpy.data.lights.new("Light_MoonRim", type="SUN")
    moon_data.energy = 0.68
    moon_data.color = (0.72, 0.84, 1.0)
    moon_data.angle = math.radians(0.6)
    moon_obj = bpy.data.objects.new("Light_MoonRim", moon_data)
    moon_obj.rotation_euler = (math.radians(48.0), math.radians(-20.0), math.radians(-128.0))
    link_obj(moon_obj, l_col)

    # 1b. Realistic Photographic Full Moon (radius 48m, visible lunar maria craters, cubic soft halo — ZERO clipped paper ball!)
    bm_m = bmesh.new()
    bmesh.ops.create_uvsphere(bm_m, u_segments=32, v_segments=24, radius=48.0)
    mesh_m = bpy.data.meshes.new("Env_MoonSphere")
    bm_m.to_mesh(mesh_m); bm_m.free()
    mesh_m.polygons.foreach_set("use_smooth", [True] * len(mesh_m.polygons))
    moon_disc = bpy.data.objects.new("Env_MoonSphere", mesh_m)
    moon_disc.location = (1850.0, 2650.0, 1560.0)
    moon_disc.visible_shadow = False
    link_obj(moon_disc, l_col)

    m_moon = bpy.data.materials.new("Mat_MoonDisc")
    mnt = m_moon.node_tree; mnt.nodes.clear()
    m_out = mnt.nodes.new("ShaderNodeOutputMaterial")
    m_em = mnt.nodes.new("ShaderNodeEmission")
    m_tc = mnt.nodes.new("ShaderNodeTexCoord")
    m_ns = mnt.nodes.new("ShaderNodeTexNoise")
    m_ns.inputs["Scale"].default_value = 3.2; m_ns.inputs["Detail"].default_value = 10.0; m_ns.inputs["Roughness"].default_value = 0.65
    mnt.links.new(m_tc.outputs["Object"], m_ns.inputs["Vector"])
    m_cr = mnt.nodes.new("ShaderNodeValToRGB")
    m_cr.color_ramp.elements[0].position = 0.36; m_cr.color_ramp.elements[0].color = (0.18, 0.21, 0.27, 1.0)  # Crisp dark lunar maria craters
    m_cr.color_ramp.elements[1].position = 0.68; m_cr.color_ramp.elements[1].color = (0.96, 0.92, 0.82, 1.0)  # Soft ivory-silver highlands
    mnt.links.new(m_ns.outputs["Fac"], m_cr.inputs["Fac"])
    mnt.links.new(m_cr.outputs["Color"], m_em.inputs["Color"])
    m_em.inputs["Strength"].default_value = 3.2
    mnt.links.new(m_em.outputs["Emission"], m_out.inputs["Surface"])
    moon_disc.data.materials.append(m_moon)

    # Steep Power(3.5) Atmospheric Lunar Halo (luminous & soft, ZERO hard circle edge!)
    bm_h = bmesh.new()
    bmesh.ops.create_uvsphere(bm_h, u_segments=24, v_segments=16, radius=240.0)
    mesh_h = bpy.data.meshes.new("Env_MoonHalo")
    bm_h.to_mesh(mesh_h); bm_h.free()
    mesh_h.polygons.foreach_set("use_smooth", [True] * len(mesh_h.polygons))
    moon_halo = bpy.data.objects.new("Env_MoonHalo", mesh_h)
    moon_halo.location = (1850.0, 2650.0, 1560.0)
    moon_halo.visible_shadow = False
    link_obj(moon_halo, l_col)
    m_halo = bpy.data.materials.new("Mat_MoonHalo")
    hnt = m_halo.node_tree; hnt.nodes.clear()
    h_out = hnt.nodes.new("ShaderNodeOutputMaterial")
    h_vol = hnt.nodes.new("ShaderNodeVolumePrincipled")
    h_vol.inputs["Density"].default_value = 0.0
    h_vol.inputs["Emission Color"].default_value = (0.72, 0.82, 1.0, 1.0)
    h_tc = hnt.nodes.new("ShaderNodeTexCoord")
    h_sub = hnt.nodes.new("ShaderNodeVectorMath"); h_sub.operation = "SUBTRACT"
    h_sub.inputs[1].default_value = (0.5, 0.5, 0.5)
    hnt.links.new(h_tc.outputs["Generated"], h_sub.inputs[0])
    h_len = hnt.nodes.new("ShaderNodeVectorMath"); h_len.operation = "LENGTH"
    hnt.links.new(h_sub.outputs["Vector"], h_len.inputs[0])
    h_rmp = hnt.nodes.new("ShaderNodeMapRange")
    h_rmp.inputs["From Min"].default_value = 0.10; h_rmp.inputs["From Max"].default_value = 0.48
    h_rmp.inputs["To Min"].default_value = 1.0; h_rmp.inputs["To Max"].default_value = 0.0; h_rmp.clamp = True
    hnt.links.new(h_len.outputs["Value"], h_rmp.inputs["Value"])
    h_pow = hnt.nodes.new("ShaderNodeMath"); h_pow.operation = "POWER"; h_pow.inputs[1].default_value = 3.5
    hnt.links.new(h_rmp.outputs["Result"], h_pow.inputs[0])
    h_sc = hnt.nodes.new("ShaderNodeMath"); h_sc.operation = "MULTIPLY"; h_sc.inputs[1].default_value = 0.0038
    hnt.links.new(h_pow.outputs[0], h_sc.inputs[0])
    hnt.links.new(h_sc.outputs[0], h_vol.inputs["Emission Strength"])
    hnt.links.new(h_vol.outputs["Volume"], h_out.inputs["Volume"])
    moon_halo.data.materials.append(m_halo)

    # 2. Hero Sculpted Architectural Base Uplights (matching real photo: crisp cool-white base wash on Jin Mao/SWFC + warm champagne on Shanghai Tower!)
    for idx, (lx, ly, lz, sz, energy, col_rgb) in enumerate([
        ( -48.6,   89.4,   8.0,  75.0, 4.5e6, (0.82, 0.90, 1.00)),  # Jin Mao iconic cool-white pagoda base floodlight!
        ( 104.6,   13.0,   8.0,  85.0, 3.8e6, (0.72, 0.86, 1.00)),  # SWFC crisp cool-blue/white base wash!
        ( -56.0, -102.2,  12.0,  95.0, 3.2e6, (1.00, 0.74, 0.36)),  # Shanghai Tower warm champagne base lobby glow!
        (-520.0,  260.0,  28.0, 420.0, 1.1e6, (1.00, 0.56, 0.20)),
        (-1480.0, 350.0,  28.0, 520.0, 1.8e6, (1.00, 0.64, 0.24)),
    ]):
        ld = bpy.data.lights.new(f"Light_CityUp_{idx}", type="AREA")
        ld.shape = "DISK"
        ld.size = sz
        ld.energy = energy
        ld.color = col_rgb
        lo = bpy.data.objects.new(f"Light_CityUp_{idx}", ld)
        lo.location = (lx, ly, lz)
        lo.rotation_euler = (math.radians(180.0), 0.0, 0.0)
        link_obj(lo, l_col)


# ---------------------------------------------------------------------------
# Dynamic 3D Volumetric Advection Clouds wrapping around the Three-Piece Suite!
# (Inspired directly by Reference Photos 3 & 4: glowing golden undersides, drifting smoothly!)
# ---------------------------------------------------------------------------
def build_dynamic_cloud_sea():
    col = get_or_create_collection("Env_DynamicClouds")

    def make_cloud_layer(name, center, size_xyz, base_scale, density_max, drift_xy, z_glow_strength):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size_xyz, verts=bm.verts)
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        obj.location = center
        link_obj(obj, col)

        m = bpy.data.materials.new(f"Mat_{name}")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        vol = nt.nodes.new("ShaderNodeVolumePrincipled")
        nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])

        vol.inputs["Color"].default_value = (0.94, 0.90, 0.86, 1.0)
        vol.inputs["Anisotropy"].default_value = 0.42

        # World position -> animated drift -> 3D billowy cloud noise!
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        mp = nt.nodes.new("ShaderNodeMapping")
        # Flatten Z slightly so advection clouds form realistic horizontal strata/wisps!
        mp.inputs["Scale"].default_value = (1.0, 1.0, 2.6)
        nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])

        drv_x = mp.inputs["Location"].driver_add("default_value", 0).driver
        drv_x.type = "SCRIPTED"
        drv_x.expression = f"frame * {drift_xy[0]}"
        drv_y = mp.inputs["Location"].driver_add("default_value", 1).driver
        drv_y.type = "SCRIPTED"
        drv_y.expression = f"frame * {drift_xy[1]}"

        n_main = nt.nodes.new("ShaderNodeTexNoise")
        n_main.inputs["Scale"].default_value = base_scale
        n_main.inputs["Detail"].default_value = 8.0
        n_main.inputs["Roughness"].default_value = 0.64
        n_main.inputs["Distortion"].default_value = 0.42
        nt.links.new(mp.outputs["Vector"], n_main.inputs["Vector"])

        # Secondary billowy cumulus pocket turbulence (carves crisp 3D depth & layered cloud puffs!)
        n_billow = nt.nodes.new("ShaderNodeTexNoise")
        n_billow.inputs["Scale"].default_value = base_scale * 2.8
        n_billow.inputs["Detail"].default_value = 6.0
        n_billow.inputs["Roughness"].default_value = 0.58
        nt.links.new(mp.outputs["Vector"], n_billow.inputs["Vector"])

        mix_tur = nt.nodes.new("ShaderNodeMix"); mix_tur.data_type = "FLOAT"
        mix_tur.inputs["Factor"].default_value = 0.34
        nt.links.new(n_main.outputs["Fac"], mix_tur.inputs["A"])
        nt.links.new(n_billow.outputs["Fac"], mix_tur.inputs["B"])

        # Crisp wispy cloud threshold (clean localized billowing pockets like real photo — NO muddy brown blanket!)
        rmp_d = nt.nodes.new("ShaderNodeMapRange")
        rmp_d.inputs["From Min"].default_value = 0.55
        rmp_d.inputs["From Max"].default_value = 0.78
        rmp_d.inputs["To Min"].default_value = 0.0
        rmp_d.inputs["To Max"].default_value = density_max
        rmp_d.clamp = True
        nt.links.new(mix_tur.outputs["Result"], rmp_d.inputs["Value"])

        # Wide smooth Object-space box fade on X, Y, Z (0.20 -> 1.0 eliminates ANY horizontal cloud shelf!)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep_g = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Generated"], sep_g.inputs["Vector"])

        def smooth_edge_fade(sock, start_fade=0.35):
            # 1 - abs(2*u - 1) -> 0 at borders (0,1), 1 in middle (0.5)
            m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = 2.0
            nt.links.new(sock, m2.inputs[0])
            s1 = nt.nodes.new("ShaderNodeMath"); s1.operation = "SUBTRACT"; s1.inputs[1].default_value = 1.0
            nt.links.new(m2.outputs[0], s1.inputs[0])
            ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
            nt.links.new(s1.outputs[0], ab.inputs[0])
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs["From Min"].default_value = start_fade
            mr.inputs["From Max"].default_value = 1.0
            mr.inputs["To Min"].default_value = 1.0
            mr.inputs["To Max"].default_value = 0.0
            mr.clamp = True
            nt.links.new(ab.outputs[0], mr.inputs["Value"])
            return mr.outputs["Result"]

        fx = smooth_edge_fade(sep_g.outputs["X"], 0.40)
        fy = smooth_edge_fade(sep_g.outputs["Y"], 0.40)
        fz = smooth_edge_fade(sep_g.outputs["Z"], 0.18)

        m_xy = nt.nodes.new("ShaderNodeMath"); m_xy.operation = "MULTIPLY"
        nt.links.new(fx, m_xy.inputs[0]); nt.links.new(fy, m_xy.inputs[1])
        m_xyz = nt.nodes.new("ShaderNodeMath"); m_xyz.operation = "MULTIPLY"
        nt.links.new(m_xy.outputs[0], m_xyz.inputs[0]); nt.links.new(fz, m_xyz.inputs[1])

        final_d = nt.nodes.new("ShaderNodeMath"); final_d.operation = "MULTIPLY"
        nt.links.new(rmp_d.outputs["Result"], final_d.inputs[0])
        nt.links.new(m_xyz.outputs[0], final_d.inputs[1])
        nt.links.new(final_d.outputs[0], vol.inputs["Density"])

        # Warm city-lit cloud underside scatter: strong golden-amber underglow at low Z, fading to dark smoky mist at high Z!
        z_under = nt.nodes.new("ShaderNodeMapRange")
        z_under.inputs["From Min"].default_value = 0.15
        z_under.inputs["From Max"].default_value = 0.72
        z_under.inputs["To Min"].default_value = 1.0
        z_under.inputs["To Max"].default_value = 0.12
        z_under.clamp = True
        nt.links.new(sep_g.outputs["Z"], z_under.inputs["Value"])

        glow_col = nt.nodes.new("ShaderNodeMix")
        glow_col.data_type = "RGBA"
        glow_col.inputs["A"].default_value = (0.72, 0.56, 0.42, 1.0)   # Clean warm-silver city mist scatter (NO muddy brown haze!)
        glow_col.inputs["B"].default_value = (0.20, 0.28, 0.44, 1.0)   # Cool moonlit nocturnal slate cloud crest (matches ref photo!)
        nt.links.new(sep_g.outputs["Z"], glow_col.inputs["Factor"])
        nt.links.new(glow_col.outputs["Result"], vol.inputs["Emission Color"])

        em_z = nt.nodes.new("ShaderNodeMath"); em_z.operation = "MULTIPLY"
        nt.links.new(final_d.outputs[0], em_z.inputs[0])
        nt.links.new(z_under.outputs["Result"], em_z.inputs[1])
        em_scale = nt.nodes.new("ShaderNodeMath"); em_scale.operation = "MULTIPLY"
        em_scale.inputs[1].default_value = z_glow_strength
        nt.links.new(em_z.outputs[0], em_scale.inputs[0])
        nt.links.new(em_scale.outputs[0], vol.inputs["Emission Strength"])

        obj.data.materials.append(m)
        return obj

    # 3 Distinct Layered Dynamic Cloud Strata (Sculpted localized billowing clouds — keeps Huangpu River water reflections sharp!)
    # Layer 1: Ultra-light localized mist east of Huangpu River (density 0.0018 -> ZERO beige veil over river reflections!)
    make_cloud_layer(
        "CloudDeck_RiverMist",
        center=(120.0, 120.0, 95.0),
        size_xyz=(1800.0, 1800.0, 95.0),
        base_scale=0.0030,
        density_max=0.0018,
        drift_xy=(0.95, -0.42),
        z_glow_strength=0.30,
    )
    # Layer 2: Mid sculpted billowy cumulus wisps weaving around Three-Piece Suite waists (higher peak density 0.024 + low self-emission 0.32 -> real 3D self-shadowing!)
    make_cloud_layer(
        "CloudDeck_LowAdvection",
        center=(-160.0, 120.0, 260.0),
        size_xyz=(2800.0, 2600.0, 220.0),
        base_scale=0.0025,
        density_max=0.0240,
        drift_xy=(1.65, -0.78),
        z_glow_strength=0.32,
    )
    # Layer 3: Upper moonlit wispy cirrus veil sweeping past Jin Mao crown, SWFC portal & Shanghai Tower peak (410m..670m)
    make_cloud_layer(
        "CloudDeck_HighWisps",
        center=(-140.0, 120.0, 540.0),
        size_xyz=(2600.0, 2400.0, 260.0),
        base_scale=0.0032,
        density_max=0.0050,
        drift_xy=(2.6, -1.15),
        z_glow_strength=0.22,
    )


# ---------------------------------------------------------------------------
# 4 Production Cameras (Refined Framing: Zero Cropped Landmarks, Dual-Bank River View, Zero Dead Sky!)
# ---------------------------------------------------------------------------
def build_cameras(landmarks):
    cam_col = get_or_create_collection("Cameras")

    def make_tracked_cam(name, lens_mm, key_locs, key_targets):
        tgt = bpy.data.objects.new(f"{name}_Target", None)
        link_obj(tgt, cam_col)
        for fr, loc in key_targets:
            tgt.location = loc
            tgt.keyframe_insert(data_path="location", frame=fr)

        cd = bpy.data.cameras.new(name)
        cd.lens = lens_mm
        cd.clip_start = 2.0
        cd.clip_end = 35000.0
        cd.dof.use_dof = False
        co = bpy.data.objects.new(name, cd)
        link_obj(co, cam_col)
        for fr, loc in key_locs:
            co.location = loc
            co.keyframe_insert(data_path="location", frame=fr)

        tr = co.constraints.new(type="TRACK_TO")
        tr.target = tgt
        tr.track_axis = "TRACK_NEGATIVE_Z"
        tr.up_axis = "UP_Y"
        return co

    # Video A (16:9): Monumental Overhead Rotating Panorama over Huangpu River & Bund-side looking across
    # BOTH shores: winding dark Huangpu River (left/foreground) + Aurora (震旦) & Citigroup (花旗) LED screens
    # fully framed + Oriental Pearl + IFC Twins + Three-Piece Suite rising through golden-lit clouds!
    cam_a_16 = make_tracked_cam(
        "CamA_Aerial_16x9",
        lens_mm=24.0,
        key_locs=[
            (1,   (-1520.0,  620.0, 720.0)),
            (80,  (-1540.0,  100.0, 670.0)),
            (160, (-1440.0, -340.0, 630.0)),
            (240, (-1220.0, -760.0, 580.0)),
        ],
        key_targets=[
            (1,   (-360.0, 120.0, 210.0)),
            (120, (-280.0,  90.0, 240.0)),
            (240, (-180.0,  50.0, 275.0)),
        ],
    )

    # Video A (9:16 Vertical — Tighter dramatic framing: Shanghai Tower fills 82% of height, <15% atmospheric night sky!)
    cam_a_9 = make_tracked_cam(
        "CamA_Aerial_9x16",
        lens_mm=27.0,
        key_locs=[
            (1,   (-1300.0, 1140.0, 680.0)),
            (120, (-1220.0,  880.0, 635.0)),
            (240, (-1080.0,  600.0, 595.0)),
        ],
        key_targets=[
            (1,   (-340.0, 180.0, 290.0)),
            (120, (-240.0, 120.0, 320.0)),
            (240, (-140.0,  60.0, 345.0)),
        ],
    )

    # Video B (16:9): Overhead -> Rotating -> Cinema Drone Dive into exact still_03 hero distance!
    # Cleanly frames Three-Piece Suite + skyline WITHOUT half-slicing Oriental Pearl on the left edge!
    cam_b_16 = make_tracked_cam(
        "CamB_Drone_16x9",
        lens_mm=24.0,
        key_locs=[
            (1,   (-820.0,  460.0, 760.0)),
            (60,  (-880.0,  -40.0, 580.0)),
            (120, (-700.0, -520.0, 420.0)),
            (188, (-400.0, -780.0, 355.0)),  # Clean hero close-up: Oriental Pearl cleanly out of frame edge, all 3 towers majestic!
            (240, ( -40.0, -800.0, 425.0)),
        ],
        key_targets=[
            (1,   (-100.0, 25.0, 255.0)),
            (90,  ( -40.0, 15.0, 300.0)),
            (188, (  22.0, 18.0, 355.0)),
            (240, (  35.0, 22.0, 370.0)),
        ],
    )

    # Video B (9:16 Vertical Overhead-Rotating-Drone Companion)
    cam_b_9 = make_tracked_cam(
        "CamB_Drone_9x16",
        lens_mm=23.0,
        key_locs=[
            (1,   (-780.0,  420.0, 740.0)),
            (120, (-660.0, -560.0, 395.0)),
            (240, (-220.0, -790.0, 385.0)),
        ],
        key_targets=[
            (1,   (-80.0, 20.0, 265.0)),
            (120, ( -5.0, 15.0, 330.0)),
            (240, ( 20.0, 20.0, 360.0)),
        ],
    )

    return {
        "aerial_16": cam_a_16,
        "aerial_9":  cam_a_9,
        "drone_16":  cam_b_16,
        "drone_9":   cam_b_9,
    }


# ---------------------------------------------------------------------------
# Basic Geometry QA Audit (per blender-core / blender-asset-qa rules)
# ---------------------------------------------------------------------------
def run_quick_qa():
    total_objs = len(bpy.data.objects)
    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    total_polys = sum(len(o.data.polygons) for o in mesh_objs)
    total_verts = sum(len(o.data.vertices) for o in mesh_objs)
    print(f"=== SCENE QA REPORT ===")
    print(f"Objects: {total_objs} (Meshes: {len(mesh_objs)}) | Verts: {total_verts:,} | Polys: {total_polys:,}")
    for hero in ["Hero_ShanghaiTower_Root", "Hero_SWFC_Root", "Hero_JinMao_Root"]:
        if hero in bpy.data.objects:
            o = bpy.data.objects[hero]
            kids = [k for k in bpy.data.objects if k.parent == o and k.type == "MESH"]
            max_z = max(max((k.matrix_world @ v.co).z for v in k.data.vertices) for k in kids)
            print(f"  {hero:24s} loc=({o.location.x:6.1f}, {o.location.y:6.1f}) parts={len(kids)} peak_Z={max_z:.1f}m")


# ---------------------------------------------------------------------------
# Main Build + Phase 1 Lookdev Still Renders
# ---------------------------------------------------------------------------
def main():
    with open(OSM_JSON, "r", encoding="utf-8") as f:
        osm_data = json.load(f)

    scene = reset_scene()
    setup_cycles_optix(scene, samples=96)
    setup_world_and_lights(scene)
    setup_compositor_53(scene)

    three = build_all_three_towers(osm_data["landmarks"])
    build_all_city_and_landmarks(osm_data, three["mats"]["beacon"])
    build_dynamic_cloud_sea()
    cams = build_cameras(osm_data["landmarks"])

    scene.camera = cams["aerial_16"]
    scene.frame_set(185)
    bpy.context.view_layer.update()
    run_quick_qa()

    # Save master .blend BEFORE rendering so it's reusable for both 16:9 & 9:16 animations!
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"Saved master blend: {BLEND_OUT}")

    # Render 3 Phase-1 Hero Lookdev Stills for User Review!
    renders = [
        ("still_01_aerial_16x9.png",        cams["aerial_16"], 1920, 1080, 185, 96),
        ("still_02_aerial_9x16.png",        cams["aerial_9"],  1080, 1920, 165, 96),
        ("still_03_drone_closeup_16x9.png", cams["drone_16"],  1920, 1080, 188, 112),
    ]
    for fname, cam, rx, ry, fr, spp in renders:
        scene.camera = cam
        scene.render.resolution_x = rx
        scene.render.resolution_y = ry
        scene.render.resolution_percentage = 100
        scene.cycles.samples = spp
        scene.frame_set(fr)
        out_path = os.path.join(STILL_DIR, fname)
        scene.render.filepath = out_path
        print(f"Rendering {fname} ({rx}x{ry} @ frame {fr}, {spp} spp)...")
        bpy.ops.render.render(write_still=True)
        sz = os.path.getsize(out_path) if os.path.exists(out_path) else 0
        print(f"  Done: {out_path} ({sz:,} bytes)")


if __name__ == "__main__":
    main()
