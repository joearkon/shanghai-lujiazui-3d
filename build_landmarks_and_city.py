"""
Surrounding Shanghai Landmarks, Real OSM Cityscape (3,186 buildings + 712 roads),
Huangpu River S-Bend Embankment (separating Pudong & Puxi Bund), Waterfront LED Screens
(Aurora Plaza 震旦 & Citigroup 花旗), Oriental Pearl Tower (468m), IFC Twin Towers,
Bank of China Tower, Lujiazui Ring Pedestrian Bridge, Bund Heritage Silhouette & Cruise Boats.
"""
import json
import math
import os
import random
import bpy
import bmesh
from mathutils import Vector, Matrix

from build_three_towers import (
    get_or_create_collection,
    link_obj,
    make_mesh_obj,
    add_frame_driver,
    add_red_beacon,
    load_tex,
)

TEX_DIR = r"D:\AI\gemini\shanghai_lujiazui_3towers\textures"
ORIGIN_LAT = 31.2345
ORIGIN_LON = 121.5064


def latlon_to_xy(lat, lon):
    r_lat = 111320.0
    r_lon = 111320.0 * math.cos(math.radians(ORIGIN_LAT))
    return (lon - ORIGIN_LON) * r_lon, (lat - ORIGIN_LAT) * r_lat


# Real GPS centerline of Huangpu River extending FAR past the horizon in both directions (including Xuhui West Bund & Lupu Bridge bend!)
HUANGPU_GPS = [
    (31.1420, 121.4580, 265.0),  # South past Xuhui West Bund
    (31.1680, 121.4620, 255.0),  # Xuhui West Bund (AI Tower / Tank Shanghai)
    (31.1860, 121.4710, 248.0),  # West Bund Media Port / Expo West
    (31.1940, 121.4840, 242.0),  # Lupu Bridge (卢浦大桥) / China Art Museum
    (31.2035, 121.4985, 240.0),  # South Bund curve approaching Nanpu Bridge
    (31.2100, 121.5025, 240.0),  # Nanpu Bridge (南浦大桥)
    (31.2165, 121.5005, 235.0),
    (31.2230, 121.4980, 230.0),
    (31.2285, 121.4960, 225.0),
    (31.2330, 121.4946, 225.0),  # Citigroup / Bund South
    (31.2368, 121.4942, 230.0),  # Aurora / Customs House
    (31.2405, 121.4945, 235.0),  # Oriental Pearl / Peace Hotel
    (31.2442, 121.4968, 240.0),  # Lujiazui NW bend / Waibaidu
    (31.2472, 121.5015, 235.0),  # North Bund curve
    (31.2495, 121.5090, 230.0),  # North of Lujiazui
    (31.2518, 121.5190, 230.0),
    (31.2565, 121.5360, 240.0),
    (31.2680, 121.5650, 255.0),
    (31.2900, 121.6100, 275.0),
    (31.3350, 121.6800, 310.0),
    (31.4000, 121.7700, 360.0),
]


def sample_river_spline(subdivs=8):
    """Catmull-Rom smooth interpolation of Huangpu River centerline (x, y, half_width)."""
    ctrl = [(*latlon_to_xy(la, lo), hw) for (la, lo, hw) in HUANGPU_GPS]
    pts = []
    n = len(ctrl)
    for i in range(n - 1):
        p0 = ctrl[max(0, i - 1)]
        p1 = ctrl[i]
        p2 = ctrl[i + 1]
        p3 = ctrl[min(n - 1, i + 2)]
        steps = subdivs if i < n - 2 else subdivs + 1
        for s in range(steps):
            t = s / float(subdivs)
            t2, t3 = t * t, t * t * t
            res = []
            for k in range(3):
                v = 0.5 * (
                    (2.0 * p1[k])
                    + (-p0[k] + p2[k]) * t
                    + (2.0 * p0[k] - 5.0 * p1[k] + 4.0 * p2[k] - p3[k]) * t2
                    + (-p0[k] + 3.0 * p1[k] - 3.0 * p2[k] + p3[k]) * t3
                )
                res.append(v)
            pts.append(tuple(res))
    return pts


def is_in_huangpu_river(x, y, river_pts, pad=10.0):
    """Fast check whether (x, y) lies inside the Huangpu River water channel."""
    for rx, ry, hw in river_pts:
        dx, dy = x - rx, y - ry
        if dx * dx + dy * dy < (hw + pad) ** 2:
            return True
    return False


# Underground road tunnels / underpasses excluded from surface road decks & traffic
TUNNEL_ROAD_KEYWORDS = ("隧道", "地道", "tunnel", "Tunnel", "地下", "通道")

# Exact hero tower & park footprints excluded from ALL road decks, curbs, markings & streetlights
HERO_ROAD_EXCLUSIONS = [
    (-56.0, -102.2,  68.0),  # Shanghai Tower
    (104.6,   13.0,  52.0),  # SWFC
    (-48.6,   89.4,  48.0),  # Jin Mao Tower
    (-632.9, 605.5,  62.0),  # Oriental Pearl Tower
    (-395.4, 294.3,  36.0),  # IFC North
    (-470.4, 199.3,  36.0),  # IFC South
    (-631.5,   8.1,  35.0),  # Aurora Plaza
    (-562.6, -52.6,  34.0),  # Citigroup Tower
    (-565.0, 355.0,  62.0),  # Super Brand Mall
    (-225.0, 125.0, 124.0),  # Lujiazui Central Green Park
]


def is_tunnel_road(rd):
    name = (rd.get("name") or "").strip()
    return any(k in name for k in TUNNEL_ROAD_KEYWORDS)


def seg_hits_road_exclusion(x0, y0, x1, y1, river_pts, river_pad=10.0, hero_exclusions=HERO_ROAD_EXCLUSIONS):
    """Return True if any sampled point along segment (x0,y0)->(x1,y1) hits Huangpu River or a hero exclusion."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    steps = max(2, int(math.ceil(L / 10.0)))
    for i in range(steps + 1):
        t = i / float(steps)
        px, py = x0 + dx * t, y0 + dy * t
        if is_in_huangpu_river(px, py, river_pts, pad=river_pad):
            return True
        for ex, ey, er in hero_exclusions:
            if (px - ex) ** 2 + (py - ey) ** 2 < er * er:
                return True
    return False


def pt_to_seg_dist(px, py, x0, y0, x1, y1):
    dx, dy = x1 - x0, y1 - y0
    l2 = dx * dx + dy * dy
    if l2 < 1e-6:
        return math.hypot(px - x0, py - y0)
    t = max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / l2))
    return math.hypot(px - (x0 + t * dx), py - (y0 + t * dy))


def collect_major_osm_road_segs(osm_data):
    """Collect all surface major OSM road segments (x0, y0, x1, y1, half_w) for building-vs-road clearance checks."""
    segs = []
    if not osm_data:
        return segs
    for rd in osm_data.get("roads", []):
        hw = rd.get("hw", "")
        if hw not in ("motorway", "trunk", "primary", "secondary"):
            continue
        if is_tunnel_road(rd):
            continue
        name = (rd.get("name") or "").strip()
        if "世纪大道" in name:
            half_w = 12.0
        elif hw in ("motorway", "trunk"):
            half_w = 11.0
        elif hw == "primary":
            half_w = 9.5
        else:
            half_w = 7.5
        pts = rd.get("pts", [])
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            segs.append((x0, y0, x1, y1, half_w))
    return segs


def is_clear_of_major_roads(px, py, bldg_rad, major_segs, extra_margin=3.0):
    """Verify a building center (px, py) with footprint radius bldg_rad does not overlap any major OSM road."""
    pad_box = bldg_rad + 24.0
    for x0, y0, x1, y1, hw in major_segs:
        if px < min(x0, x1) - pad_box or px > max(x0, x1) + pad_box:
            continue
        if py < min(y0, y1) - pad_box or py > max(y0, y1) + pad_box:
            continue
        if pt_to_seg_dist(px, py, x0, y0, x1, y1) < (bldg_rad + hw + extra_margin):
            return False
    return True


def nudge_clear_of_roads(px, py, bldg_rad, major_segs, river_pts, extra_margin=3.0):
    """Keep (px, py) if clear of major OSM roads & river; otherwise nudge to closest road-free spot (or None)."""
    if not major_segs:
        return (px, py)
    if is_clear_of_major_roads(px, py, bldg_rad, major_segs, extra_margin) and (
        river_pts is None or not is_in_huangpu_river(px, py, river_pts, pad=12.0)
    ):
        return (px, py)
    for dist in (14.0, 24.0, 36.0, 50.0, 66.0):
        for k in range(16):
            ang = 2.0 * math.pi * k / 16.0
            nx, ny = px + dist * math.cos(ang), py + dist * math.sin(ang)
            if river_pts is not None and is_in_huangpu_river(nx, ny, river_pts, pad=12.0):
                continue
            if is_clear_of_major_roads(nx, ny, bldg_rad, major_segs, extra_margin):
                return (nx, ny)
    return None


# ---------------------------------------------------------------------------
# Materials for Surrounding Landmarks, OSM City, Roads, Water & Boats
# ---------------------------------------------------------------------------
def build_city_materials():
    mats = {}

    def new_mat(name):
        if name in bpy.data.materials:
            bpy.data.materials.remove(bpy.data.materials[name])
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return m, nt, bsdf

    # Ground asphalt / city base with matte dark nocturnal specular (0.12 -> ZERO grey HDRI washout at far horizon!)
    m, nt, bsdf = new_mat("Mat_CityGround")
    bsdf.inputs["Base Color"].default_value = (0.006, 0.008, 0.013, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.85
    bsdf.inputs["Specular IOR Level"].default_value = 0.12
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    # Distance from Lujiazui core -> fade in twinkling far-city lights past 1,500m so Shanghai extends to the horizon!
    vlen = nt.nodes.new("ShaderNodeVectorMath"); vlen.operation = "LENGTH"
    nt.links.new(geo.outputs["Position"], vlen.inputs[0])
    far_mask = nt.nodes.new("ShaderNodeMapRange")
    far_mask.inputs["From Min"].default_value = 1450.0
    far_mask.inputs["From Max"].default_value = 2100.0
    far_mask.clamp = True
    nt.links.new(vlen.outputs["Value"], far_mask.inputs["Value"])
    # Subtle fade-out near very far edge (3200..6500m) so Shanghai melts seamlessly into dark night horizon!
    edge_fade = nt.nodes.new("ShaderNodeMapRange")
    edge_fade.inputs["From Min"].default_value = 3000.0
    edge_fade.inputs["From Max"].default_value = 6200.0
    edge_fade.inputs["To Min"].default_value = 1.0
    edge_fade.inputs["To Max"].default_value = 0.0
    edge_fade.clamp = True
    nt.links.new(vlen.outputs["Value"], edge_fade.inputs["Value"])
    vor_far = nt.nodes.new("ShaderNodeTexVoronoi")
    vor_far.inputs["Scale"].default_value = 0.045
    nt.links.new(geo.outputs["Position"], vor_far.inputs["Vector"])
    rmp_far = nt.nodes.new("ShaderNodeValToRGB")
    rmp_far.color_ramp.elements[0].position = 0.0
    rmp_far.color_ramp.elements[0].color = (1.0, 0.58, 0.20, 1.0)
    rmp_far.color_ramp.elements[1].position = 0.22
    rmp_far.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(vor_far.outputs["Distance"], rmp_far.inputs["Fac"])
    m_f1 = nt.nodes.new("ShaderNodeMath"); m_f1.operation = "MULTIPLY"
    nt.links.new(far_mask.outputs["Result"], m_f1.inputs[0])
    nt.links.new(edge_fade.outputs["Result"], m_f1.inputs[1])
    m_f2 = nt.nodes.new("ShaderNodeMath"); m_f2.operation = "MULTIPLY"
    m_f2.inputs[1].default_value = 1.65
    nt.links.new(m_f1.outputs[0], m_f2.inputs[0])
    nt.links.new(rmp_far.outputs["Color"], bsdf.inputs["Emission Color"])
    nt.links.new(m_f2.outputs[0], bsdf.inputs["Emission Strength"])
    mats["ground"] = m

    # Huangpu River Velvety Nocturnal Water (tamed grazing Fresnel IOR=1.09 + cool nocturnal specular tint +
    # distance-damped deep navy MixShader -> crisp local Bund/Lujiazui reflections & ZERO yellow HDRI mirror glare from 118F!)
    m, nt, bsdf = new_mat("Mat_HuangpuWater")
    bsdf.inputs["Base Color"].default_value = (0.002, 0.005, 0.013, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["IOR"].default_value = 1.09
    if "Specular Tint" in bsdf.inputs:
        bsdf.inputs["Specular Tint"].default_value = (0.30, 0.48, 0.80, 1.0)

    geo_w = nt.nodes.new("ShaderNodeNewGeometry")
    vlen_w = nt.nodes.new("ShaderNodeVectorMath"); vlen_w.operation = "LENGTH"
    nt.links.new(geo_w.outputs["Position"], vlen_w.inputs[0])

    spec_far = nt.nodes.new("ShaderNodeMapRange")
    spec_far.inputs["From Min"].default_value = 650.0; spec_far.inputs["From Max"].default_value = 2400.0
    spec_far.inputs["To Min"].default_value = 0.22; spec_far.inputs["To Max"].default_value = 0.03
    spec_far.clamp = True
    nt.links.new(vlen_w.outputs["Value"], spec_far.inputs["Value"])
    nt.links.new(spec_far.outputs["Result"], bsdf.inputs["Specular IOR Level"])

    # Layer 1: Smooth directional river swells (Detail=3.0 -> silky nocturnal water, zero Nyquist noise!)
    mp_w1 = nt.nodes.new("ShaderNodeMapping")
    mp_w1.inputs["Scale"].default_value = (0.085, 0.036, 0.06)
    nt.links.new(geo_w.outputs["Position"], mp_w1.inputs["Vector"])
    drv1 = mp_w1.inputs["Location"].driver_add("default_value", 1).driver
    drv1.type = "SCRIPTED"; drv1.expression = "frame * 0.25"
    n_swell = nt.nodes.new("ShaderNodeTexNoise")
    n_swell.inputs["Scale"].default_value = 1.0; n_swell.inputs["Detail"].default_value = 3.0; n_swell.inputs["Roughness"].default_value = 0.52
    nt.links.new(mp_w1.outputs["Vector"], n_swell.inputs["Vector"])

    # Layer 2: Soft cross-wind ripples (Detail=3.5, Scale=(0.24, 0.10) -> realistic vertical reflection streaks!)
    mp_w2 = nt.nodes.new("ShaderNodeMapping")
    mp_w2.inputs["Scale"].default_value = (0.24, 0.10, 0.18)
    nt.links.new(geo_w.outputs["Position"], mp_w2.inputs["Vector"])
    drv2 = mp_w2.inputs["Location"].driver_add("default_value", 0).driver
    drv2.type = "SCRIPTED"; drv2.expression = "frame * 0.35"
    drv2y = mp_w2.inputs["Location"].driver_add("default_value", 1).driver
    drv2y.type = "SCRIPTED"; drv2y.expression = "-frame * 0.28"
    n_cap = nt.nodes.new("ShaderNodeTexNoise")
    n_cap.inputs["Scale"].default_value = 1.0; n_cap.inputs["Detail"].default_value = 3.5; n_cap.inputs["Roughness"].default_value = 0.55
    nt.links.new(mp_w2.outputs["Vector"], n_cap.inputs["Vector"])

    mix_h = nt.nodes.new("ShaderNodeMath"); mix_h.operation = "ADD"
    sc_cap = nt.nodes.new("ShaderNodeMath"); sc_cap.operation = "MULTIPLY"; sc_cap.inputs[1].default_value = 0.45
    nt.links.new(n_cap.outputs["Fac"], sc_cap.inputs[0])
    nt.links.new(n_swell.outputs["Fac"], mix_h.inputs[0])
    nt.links.new(sc_cap.outputs[0], mix_h.inputs[1])

    # Distance-damped bump strength (0.48 close -> 0.10 far) eliminates sub-pixel horizon static!
    bmp_dist = nt.nodes.new("ShaderNodeMapRange")
    bmp_dist.inputs["From Min"].default_value = 1400.0; bmp_dist.inputs["From Max"].default_value = 4200.0
    bmp_dist.inputs["To Min"].default_value = 0.48; bmp_dist.inputs["To Max"].default_value = 0.10
    bmp_dist.clamp = True
    nt.links.new(vlen_w.outputs["Value"], bmp_dist.inputs["Value"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.24
    nt.links.new(bmp_dist.outputs["Result"], bump.inputs["Strength"])
    nt.links.new(mix_h.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # Silky dark nocturnal river roughness (0.20..0.32 close + 0.10 far -> broken dark ripples, zero mirror band!)
    rgh_patch = nt.nodes.new("ShaderNodeMapRange")
    rgh_patch.inputs["From Min"].default_value = 0.28; rgh_patch.inputs["From Max"].default_value = 0.74
    rgh_patch.inputs["To Min"].default_value = 0.20; rgh_patch.inputs["To Max"].default_value = 0.32
    rgh_patch.clamp = True
    nt.links.new(n_swell.outputs["Fac"], rgh_patch.inputs["Value"])

    rgh_far = nt.nodes.new("ShaderNodeMapRange")
    rgh_far.inputs["From Min"].default_value = 1500.0; rgh_far.inputs["From Max"].default_value = 4500.0
    rgh_far.inputs["To Min"].default_value = 0.0; rgh_far.inputs["To Max"].default_value = 0.12
    rgh_far.clamp = True
    nt.links.new(vlen_w.outputs["Value"], rgh_far.inputs["Value"])

    rgh_sum = nt.nodes.new("ShaderNodeMath"); rgh_sum.operation = "ADD"; rgh_sum.use_clamp = True
    nt.links.new(rgh_patch.outputs["Result"], rgh_sum.inputs[0])
    nt.links.new(rgh_far.outputs["Result"], rgh_sum.inputs[1])
    nt.links.new(rgh_sum.outputs[0], bsdf.inputs["Roughness"])

    # Mix with deep midnight-navy absorption diffuse so 75-85 deg grazing angles NEVER turn bright yellow!
    diff_dark = nt.nodes.new("ShaderNodeBsdfDiffuse")
    diff_dark.inputs["Color"].default_value = (0.002, 0.005, 0.014, 1.0)
    diff_dark.inputs["Roughness"].default_value = 0.90
    refl_fac = nt.nodes.new("ShaderNodeMapRange")
    refl_fac.inputs["From Min"].default_value = 600.0; refl_fac.inputs["From Max"].default_value = 2400.0
    refl_fac.inputs["To Min"].default_value = 0.42; refl_fac.inputs["To Max"].default_value = 0.12
    refl_fac.clamp = True
    nt.links.new(vlen_w.outputs["Value"], refl_fac.inputs["Value"])
    mix_w = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(refl_fac.outputs["Result"], mix_w.inputs["Fac"])
    nt.links.new(diff_dark.outputs["BSDF"], mix_w.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], mix_w.inputs[2])
    out_w = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    nt.links.new(mix_w.outputs["Shader"], out_w.inputs["Surface"])
    mats["water"] = m

    # Waterfront golden promenade embankment light strip (subtle realistic warm curb!)
    m, nt, bsdf = new_mat("Mat_WaterfrontGlow")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.10, 0.05, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.60, 0.18, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.95
    mats["waterfront_glow"] = m

    # Matte dark midnight asphalt roads (ZERO weird grazing glare strips; road grid carried by crisp OSM streetlight & traffic pearls!)
    m, nt, bsdf = new_mat("Mat_RoadArtery")
    bsdf.inputs["Base Color"].default_value = (0.009, 0.011, 0.015, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.80
    bsdf.inputs["Specular IOR Level"].default_value = 0.22
    geo_r = nt.nodes.new("ShaderNodeNewGeometry")
    mp_r = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(geo_r.outputs["Position"], mp_r.inputs["Vector"])
    drv_r = mp_r.inputs["Location"].driver_add("default_value", 0).driver
    drv_r.type = "SCRIPTED"
    drv_r.expression = "frame * 1.4"
    vor_r = nt.nodes.new("ShaderNodeTexVoronoi")
    vor_r.inputs["Scale"].default_value = 0.26
    nt.links.new(mp_r.outputs["Vector"], vor_r.inputs["Vector"])
    rmp_r = nt.nodes.new("ShaderNodeValToRGB")
    rmp_r.color_ramp.elements[0].position = 0.0
    rmp_r.color_ramp.elements[0].color = (1.0, 0.52, 0.16, 1.0)
    rmp_r.color_ramp.elements[1].position = 0.16
    rmp_r.color_ramp.elements[1].color = (0.025, 0.015, 0.008, 1.0)
    nt.links.new(vor_r.outputs["Distance"], rmp_r.inputs["Fac"])
    nt.links.new(rmp_r.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 0.55
    mats["road_major"] = m

    m, nt, bsdf = new_mat("Mat_RoadSecondary")
    bsdf.inputs["Base Color"].default_value = (0.008, 0.010, 0.014, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.86
    bsdf.inputs["Specular IOR Level"].default_value = 0.18
    bsdf.inputs["Emission Color"].default_value = (0.22, 0.12, 0.05, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.12
    mats["road_minor"] = m

    # Delicate pinpoint sodium streetlamp pearls across ALL real OSM roads (Pudong + Puxi Bund!)
    m, nt, bsdf = new_mat("Mat_RoadStreetlights")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.74, 0.36, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.66, 0.24, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 3.4
    mats["road_lights"] = m

    # Subtle crimson traffic taillight pearls along major Shanghai arteries (Century Ave, Ring Rd, Bund Blvd, Yan'an Elevated!)
    m, nt, bsdf = new_mat("Mat_RoadTrafficRed")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.18, 0.10, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.16, 0.08, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 3.2
    mats["road_traffic_red"] = m

    # Physical dark architectural roof parapet trim (ZERO glowing blue CAD wireframe!)
    m, nt, bsdf = new_mat("Mat_BuildingOutline")
    bsdf.inputs["Base Color"].default_value = (0.048, 0.056, 0.068, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.42
    bsdf.inputs["Emission Color"].default_value = (0.20, 0.25, 0.32, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.03
    mats["bldg_outline"] = m

    # Oriental Pearl Tower materials (refined dark steel + deep wine-ruby glass + restrained sightseeing decks!)
    m, nt, bsdf = new_mat("Mat_OP_ConcreteSteel")
    bsdf.inputs["Base Color"].default_value = (0.075, 0.088, 0.110, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.62
    bsdf.inputs["Roughness"].default_value = 0.32
    bsdf.inputs["Emission Color"].default_value = (0.10, 0.18, 0.30, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.05
    mats["op_concrete"] = m

    m, nt, bsdf = new_mat("Mat_OP_SphereGlass")
    bsdf.inputs["Base Color"].default_value = (0.065, 0.008, 0.025, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.45
    bsdf.inputs["Roughness"].default_value = 0.065
    bsdf.inputs["Specular IOR Level"].default_value = 0.90
    bsdf.inputs["Coat Weight"].default_value = 0.65
    bsdf.inputs["Coat Roughness"].default_value = 0.03
    bsdf.inputs["Emission Color"].default_value = (0.55, 0.03, 0.16, 1.0)
    v_op = nt.nodes.new("ShaderNodeValue")
    add_frame_driver(v_op, "0.35 + 0.15 * sin(frame * 0.10)")
    nt.links.new(v_op.outputs[0], bsdf.inputs["Emission Strength"])
    mats["op_magenta"] = m

    m, nt, bsdf = new_mat("Mat_OP_ShaftLED")
    bsdf.inputs["Base Color"].default_value = (0.04, 0.28, 0.65, 1.0)
    bsdf.inputs["Emission Color"].default_value = (0.06, 0.45, 0.95, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 2.0
    mats["op_cyan"] = m

    m, nt, bsdf = new_mat("Mat_OP_DeckWarm")
    bsdf.inputs["Base Color"].default_value = (0.06, 0.05, 0.04, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.10
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.72, 0.32, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 1.25
    mats["op_deck_warm"] = m

    m, nt, bsdf = new_mat("Mat_OP_SpireMetal")
    bsdf.inputs["Base Color"].default_value = (0.28, 0.30, 0.34, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.90
    bsdf.inputs["Roughness"].default_value = 0.24
    bsdf.inputs["Emission Color"].default_value = (0.75, 0.62, 0.45, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.25
    mats["op_spire"] = m

    # Aurora Plaza (震旦) warm golden glass curtain-wall PBR atlas (NO solid glowing cream cube!)
    m, nt, bsdf = new_mat("Mat_AuroraGold")
    bsdf.inputs["Metallic"].default_value = 0.55
    bsdf.inputs["Specular IOR Level"].default_value = 0.85
    geo_a = nt.nodes.new("ShaderNodeNewGeometry")
    mp_a = nt.nodes.new("ShaderNodeMapping")
    mp_a.inputs["Scale"].default_value = (1.0 / 90.0, 1.0 / 90.0, 1.0 / 160.0)
    nt.links.new(geo_a.outputs["Position"], mp_a.inputs["Vector"])
    ta_alb = nt.nodes.new("ShaderNodeTexImage"); ta_alb.image = load_tex("facade_supertall_albedo.png", "sRGB")
    ta_rgh = nt.nodes.new("ShaderNodeTexImage"); ta_rgh.image = load_tex("facade_supertall_roughness.png", "Non-Color")
    ta_em  = nt.nodes.new("ShaderNodeTexImage"); ta_em.image  = load_tex("facade_supertall_emissive.png", "sRGB")
    for tn in (ta_alb, ta_rgh, ta_em):
        tn.projection = "BOX"
        tn.projection_blend = 0.04
        nt.links.new(mp_a.outputs["Vector"], tn.inputs["Vector"])
    # Warm architectural gold tint on Aurora's facade glass
    gold_tint = nt.nodes.new("ShaderNodeMix"); gold_tint.data_type = "RGBA"; gold_tint.blend_type = "MIX"
    gold_tint.inputs["Factor"].default_value = 0.35; gold_tint.inputs["B"].default_value = (0.38, 0.24, 0.08, 1.0)
    nt.links.new(ta_alb.outputs["Color"], gold_tint.inputs["A"])
    nt.links.new(gold_tint.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(ta_rgh.outputs["Color"], bsdf.inputs["Roughness"])
    em_tint = nt.nodes.new("ShaderNodeMix"); em_tint.data_type = "RGBA"; em_tint.blend_type = "MULTIPLY"
    em_tint.inputs["Factor"].default_value = 1.0; em_tint.inputs["B"].default_value = (1.0, 0.72, 0.24, 1.0)
    nt.links.new(ta_em.outputs["Color"], em_tint.inputs["A"])
    nt.links.new(em_tint.outputs["Result"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 1.85
    mats["aurora_gold"] = m

    m, nt, bsdf = new_mat("Mat_AuroraLED")
    bsdf.inputs["Base Color"].default_value = (0.02, 0.015, 0.03, 1.0)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    img = nt.nodes.new("ShaderNodeTexImage")
    p_au = os.path.join(TEX_DIR, "led_aurora.png")
    if os.path.exists(p_au):
        img.image = bpy.data.images.load(p_au, check_existing=True)
    nt.links.new(tc.outputs["UV"], img.inputs["Vector"])
    nt.links.new(img.outputs["Color"], bsdf.inputs["Emission Color"])
    v_au = nt.nodes.new("ShaderNodeValue")
    add_frame_driver(v_au, "2.6 + 0.6 * (0.5 + 0.5 * sin(frame * 0.12))")
    nt.links.new(v_au.outputs[0], bsdf.inputs["Emission Strength"])
    mats["aurora_led"] = m

    # Citigroup Tower (花旗集团) giant riverfront LED wall (crisp deep-navy LED like Photo 5, ZERO white blowout!)
    m, nt, bsdf = new_mat("Mat_CitigroupLED")
    bsdf.inputs["Base Color"].default_value = (0.01, 0.02, 0.04, 1.0)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    img = nt.nodes.new("ShaderNodeTexImage")
    p_ci = os.path.join(TEX_DIR, "led_citigroup.png")
    if os.path.exists(p_ci):
        img.image = bpy.data.images.load(p_ci, check_existing=True)
    nt.links.new(tc.outputs["UV"], img.inputs["Vector"])
    nt.links.new(img.outputs["Color"], bsdf.inputs["Emission Color"])
    v_ci = nt.nodes.new("ShaderNodeValue")
    add_frame_driver(v_ci, "2.4 + 0.5 * (0.5 + 0.5 * cos(frame * 0.11))")
    nt.links.new(v_ci.outputs[0], bsdf.inputs["Emission Strength"])
    mats["citigroup_led"] = m

    # IFC Twin Towers: real 2K dark reflective glass + warm champagne-gold illuminated office floors (NO blinding white stripes!)
    m, nt, bsdf = new_mat("Mat_IFC_GoldRib")
    bsdf.inputs["Metallic"].default_value = 0.32
    bsdf.inputs["Specular IOR Level"].default_value = 0.85
    geo_ifc = nt.nodes.new("ShaderNodeNewGeometry")
    sep_ifc = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo_ifc.outputs["Position"], sep_ifc.inputs["Vector"])
    add_xy_i = nt.nodes.new("ShaderNodeMath"); add_xy_i.operation = "ADD"
    nt.links.new(sep_ifc.outputs["X"], add_xy_i.inputs[0]); nt.links.new(sep_ifc.outputs["Y"], add_xy_i.inputs[1])
    comb_i = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy_i.outputs[0], comb_i.inputs["X"]); nt.links.new(sep_ifc.outputs["Z"], comb_i.inputs["Y"])
    mp_i = nt.nodes.new("ShaderNodeMapping"); mp_i.inputs["Scale"].default_value = (1.0/110.0, 1.0/190.0, 1.0)
    nt.links.new(comb_i.outputs["Vector"], mp_i.inputs["Vector"])
    for slot, fname, cs in [
        ("Base Color", "facade_supertall_albedo.png", "sRGB"),
        ("Roughness",  "facade_supertall_roughness.png", "Non-Color"),
    ]:
        tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = load_tex(fname, cs)
        nt.links.new(mp_i.outputs["Vector"], tn.inputs["Vector"])
        nt.links.new(tn.outputs["Color"], bsdf.inputs[slot])
    tn_b = nt.nodes.new("ShaderNodeTexImage"); tn_b.image = load_tex("facade_supertall_bump.png", "Non-Color")
    nt.links.new(mp_i.outputs["Vector"], tn_b.inputs["Vector"])
    bp_i = nt.nodes.new("ShaderNodeBump"); bp_i.inputs["Strength"].default_value = 0.22
    nt.links.new(tn_b.outputs["Color"], bp_i.inputs["Height"]); nt.links.new(bp_i.outputs["Normal"], bsdf.inputs["Normal"])
    tn_e = nt.nodes.new("ShaderNodeTexImage"); tn_e.image = load_tex("facade_supertall_emissive.png", "sRGB")
    nt.links.new(mp_i.outputs["Vector"], tn_e.inputs["Vector"])
    tint_i = nt.nodes.new("ShaderNodeMix"); tint_i.data_type = "RGBA"; tint_i.blend_type = "MULTIPLY"
    tint_i.inputs["Factor"].default_value = 1.0; tint_i.inputs["B"].default_value = (1.0, 0.80, 0.45, 1.0)
    nt.links.new(tn_e.outputs["Color"], tint_i.inputs["A"])
    nt.links.new(tint_i.outputs["Result"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 2.6
    mats["ifc_gold"] = m

    # Photorealistic 2K Interior-Office + Glass-Reflection PBR Shaders using TRUE BOX PROJECTION!
    # (Eliminates diagonal 45-deg stretched white walls forever!)
    def make_osm_bldg_mat(name, atlas_prefix, tint_rgba, em_str, u_span=110.0, v_span=185.0, metallic=0.25):
        m, nt, bsdf = new_mat(name)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Specular IOR Level"].default_value = 0.82
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        mp = nt.nodes.new("ShaderNodeMapping")
        # Box projection uses X/Z on Y-walls and Y/Z on X-walls automatically -> uniform window scale on EVERY wall angle!
        mp.inputs["Scale"].default_value = (1.0 / u_span, 1.0 / u_span, 1.0 / v_span)
        nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])

        t_alb = nt.nodes.new("ShaderNodeTexImage"); t_alb.image = load_tex(f"{atlas_prefix}_albedo.png", "sRGB")
        t_rgh = nt.nodes.new("ShaderNodeTexImage"); t_rgh.image = load_tex(f"{atlas_prefix}_roughness.png", "Non-Color")
        t_bmp = nt.nodes.new("ShaderNodeTexImage"); t_bmp.image = load_tex(f"{atlas_prefix}_bump.png", "Non-Color")
        t_em  = nt.nodes.new("ShaderNodeTexImage"); t_em.image  = load_tex(f"{atlas_prefix}_emissive.png", "sRGB")
        for tn in (t_alb, t_rgh, t_bmp, t_em):
            tn.projection = "BOX"
            tn.projection_blend = 0.04
            nt.links.new(mp.outputs["Vector"], tn.inputs["Vector"])

        nt.links.new(t_alb.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(t_rgh.outputs["Color"], bsdf.inputs["Roughness"])
        bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.20; bmp.inputs["Distance"].default_value = 0.15
        nt.links.new(t_bmp.outputs["Color"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

        # Mask out flat roofs so roofs stay dark architectural concrete/metal (NO lights on roofs!)
        sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Normal"], sep_n.inputs["Vector"])
        abs_nz = nt.nodes.new("ShaderNodeMath"); abs_nz.operation = "ABSOLUTE"
        nt.links.new(sep_n.outputs["Z"], abs_nz.inputs[0])
        wall_mask = nt.nodes.new("ShaderNodeMapRange")
        wall_mask.inputs["From Min"].default_value = 0.40
        wall_mask.inputs["From Max"].default_value = 0.62
        wall_mask.inputs["To Min"].default_value = 1.0
        wall_mask.inputs["To Max"].default_value = 0.0
        wall_mask.clamp = True
        nt.links.new(abs_nz.outputs[0], wall_mask.inputs["Value"])

        tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"
        tint.inputs["Factor"].default_value = 1.0; tint.inputs["B"].default_value = tint_rgba
        nt.links.new(t_em.outputs["Color"], tint.inputs["A"])

        mul_m = nt.nodes.new("ShaderNodeVectorMath"); mul_m.operation = "SCALE"
        nt.links.new(tint.outputs["Result"], mul_m.inputs[0])
        nt.links.new(wall_mask.outputs["Result"], mul_m.inputs["Scale"])
        nt.links.new(mul_m.outputs["Vector"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = em_str
        return m

    # Subdued dark background OSM city canvas (0.55x luminance so the sculpted Three-Piece Suite dominates like Ref Photo 1!)
    mats["osm_high_cool"] = make_osm_bldg_mat(
        "Mat_OSM_HighCool", "facade_supertall", (0.78, 0.86, 1.0, 1.0), em_str=0.72, u_span=115.0, v_span=195.0, metallic=0.38
    )
    mats["osm_high_warm"] = make_osm_bldg_mat(
        "Mat_OSM_HighWarm", "facade_supertall", (1.0, 0.78, 0.46, 1.0), em_str=0.78, u_span=105.0, v_span=180.0, metallic=0.32
    )
    mats["osm_mid_city"] = make_osm_bldg_mat(
        "Mat_OSM_MidCity", "facade_city_osm", (1.0, 0.74, 0.42, 1.0), em_str=0.52, u_span=95.0, v_span=145.0, metallic=0.20
    )
    mats["osm_bund_heritage"] = make_osm_bldg_mat(
        "Mat_OSM_BundHeritage", "facade_city_osm", (1.0, 0.68, 0.28, 1.0), em_str=1.35, u_span=85.0, v_span=120.0, metallic=0.14
    )

    # Dark architectural rooftop mechanical penthouse / concrete parapet (replaces neon roof rings!)
    m, nt, bsdf = new_mat("Mat_DarkRoofMech")
    bsdf.inputs["Base Color"].default_value = (0.020, 0.024, 0.030, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.40
    bsdf.inputs["Roughness"].default_value = 0.55
    mats["roof_mech"] = m

    # Boat subtle realistic cabin glow (NO blinding white Lego bricks on the river!)
    m, nt, bsdf = new_mat("Mat_BoatGlow")
    bsdf.inputs["Base Color"].default_value = (0.08, 0.09, 0.11, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.35
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.72, 0.36, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 2.4
    mats["boat_glow"] = m

    m, nt, bsdf = new_mat("Mat_BoatWake")
    bsdf.inputs["Base Color"].default_value = (0.5, 0.75, 0.9, 1.0)
    bsdf.inputs["Emission Color"].default_value = (0.35, 0.55, 0.75, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 1.6
    bsdf.inputs["Alpha"].default_value = 0.45
    mats["boat_wake"] = m

    # Raised granite sidewalk curbs flanking core Lujiazui & Bund boulevards
    m, nt, bsdf = new_mat("Mat_RoadCurb")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.15, 0.17, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.05
    bsdf.inputs["Roughness"].default_value = 0.76
    mats["road_curb"] = m

    # Warm granite + timber terraced riverside viewing promenades (Pudong Binjiang, Puxi Bund, Hongkou North Bund)
    m, nt, bsdf = new_mat("Mat_WaterfrontPromenade")
    bsdf.inputs["Base Color"].default_value = (0.18, 0.16, 0.13, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.04
    bsdf.inputs["Roughness"].default_value = 0.68
    bsdf.inputs["Emission Color"].default_value = (0.45, 0.34, 0.18, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.08
    mats["promenade_deck"] = m

    # Reflective silver-titanium & architectural glass waterfront viewing pavilions / North Bund Silver Egg Domes
    m, nt, bsdf = new_mat("Mat_WaterfrontPavilion")
    bsdf.inputs["Base Color"].default_value = (0.58, 0.64, 0.72, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.86
    bsdf.inputs["Roughness"].default_value = 0.18
    bsdf.inputs["Specular IOR Level"].default_value = 0.90
    bsdf.inputs["Emission Color"].default_value = (0.95, 0.80, 0.52, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.24
    mats["pavilion_silver"] = m

    # Sleek riverside balustrade posts & warm-lit promenade lamp-post colonnade
    m, nt, bsdf = new_mat("Mat_WaterfrontRails")
    bsdf.inputs["Base Color"].default_value = (0.22, 0.18, 0.13, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.55
    bsdf.inputs["Roughness"].default_value = 0.34
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.72, 0.34, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 1.65
    mats["waterfront_rails"] = m

    return mats


# ---------------------------------------------------------------------------
# Hero Surrounding Landmarks (Oriental Pearl, Aurora, Citigroup, IFC, BOC, Ring, Bund)
# ---------------------------------------------------------------------------
def add_cylinder_bm(bm, p0, p1, r0, r1, segs=16):
    v0, v1 = Vector(p0), Vector(p1)
    d = v1 - v0
    if d.length < 1e-4:
        return
    z_ax = d.normalized()
    up = Vector((0, 0, 1)) if abs(z_ax.z) < 0.95 else Vector((1, 0, 0))
    x_ax = up.cross(z_ax).normalized()
    y_ax = z_ax.cross(x_ax).normalized()
    ring0, ring1 = [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        ring0.append(bm.verts.new(v0 + (x_ax * ca + y_ax * sa) * r0))
        ring1.append(bm.verts.new(v1 + (x_ax * ca + y_ax * sa) * r1))
    for i in range(segs):
        inext = (i + 1) % segs
        bm.faces.new((ring0[i], ring0[inext], ring1[inext], ring1[i]))


def build_oriental_pearl(col, mats, beacon_mat, cx, cy):
    """
    1:1 Detailed 468m Oriental Pearl Radio & TV Tower (东方明珠):
      - Stepped circular architectural base plaza & glass entrance pavilion (NO glowing hula-hoop!)
      - 3 angled tapered concrete buttress legs + 3 secondary base spheres
      - 3 vertical dark concrete/steel elevator shafts + 5 inner space-hotel pods + fine vertical cyan LED strips
      - Geodesic ruby-glass Lower Sphere (25m R @ 90m) & Upper Sphere (22.5m R @ 263m) with recessed
        dark steel structural collars & warm glowing 360-deg sightseeing / revolving-restaurant window bands
      - Space Capsule Sphere (7.8m R @ 342m) + segmented dark-steel broadcast antenna spire (350m..468m)
    """
    root = bpy.data.objects.new("Landmark_OrientalPearl", None)
    root.location = (cx, cy, 0.0)
    link_obj(root, col)

    # 1. Geodesic Ruby-Glass Spheres + Delicate Dark Metallic Geodesic Wireframe Lattice (10/10 realism!)
    bm_sph = bmesh.new()
    for zc, rad, sub in [(90.0, 25.0, 3), (263.0, 22.5, 3), (342.0, 7.8, 2)]:
        res = bmesh.ops.create_icosphere(bm_sph, subdivisions=sub, radius=rad)
        bmesh.ops.translate(bm_sph, vec=(0.0, 0.0, zc), verts=res["verts"])
    o_sph = make_mesh_obj("OP_GeodesicSpheres", bm_sph, col, mat=mats["op_magenta"], smooth=False)
    o_sph.parent = root

    # Geodesic steel truss wireframe overlay around all 3 spheres (gives authentic architectural mullion depth!)
    bm_wf = bmesh.new()
    for zc, rad, sub in [(90.0, 25.15, 3), (263.0, 22.65, 3), (342.0, 7.90, 2)]:
        res = bmesh.ops.create_icosphere(bm_wf, subdivisions=sub, radius=rad)
        bmesh.ops.translate(bm_wf, vec=(0.0, 0.0, zc), verts=res["verts"])
    o_wf = make_mesh_obj("OP_GeodesicLattice", bm_wf, col, mat=mats["op_concrete"], smooth=False)
    wf_mod = o_wf.modifiers.new("Wireframe", type="WIREFRAME")
    wf_mod.thickness = 0.34
    wf_mod.use_replace = True
    o_wf.parent = root

    # 2. Warm Glowing Sightseeing Deck Equator Bands + 5 Inner Space-Hotel Spheres between shafts!
    bm_deck = bmesh.new()
    for zc, rad, hh in [(90.0, 25.25, 2.2), (263.0, 22.75, 2.4), (342.0, 8.0, 1.4)]:
        segs = 36
        rb = [bm_deck.verts.new((rad*math.cos(2*math.pi*i/segs), rad*math.sin(2*math.pi*i/segs), zc - hh*0.5)) for i in range(segs)]
        rt = [bm_deck.verts.new((rad*math.cos(2*math.pi*i/segs), rad*math.sin(2*math.pi*i/segs), zc + hh*0.5)) for i in range(segs)]
        for i in range(segs):
            inext = (i + 1) % segs
            bm_deck.faces.new((rb[i], rb[inext], rt[inext], rt[i]))
    for zh in (132.0, 155.0, 178.0, 201.0, 224.0):
        res = bmesh.ops.create_icosphere(bm_deck, subdivisions=2, radius=5.6)
        bmesh.ops.translate(bm_deck, vec=(0.0, 0.0, zh), verts=res["verts"])
    o_deck = make_mesh_obj("OP_SightseeingDecks", bm_deck, col, mat=mats["op_deck_warm"], smooth=True)
    o_deck.parent = root

    # 3. Dark Architectural Concrete/Steel Structure (Clean grounded tripod legs + dark central rotunda — NO huge grey plastic disk!)
    bm_st = bmesh.new()
    for r_p, z0, z1 in [(28.0, 0.0, 14.0), (20.0, 14.0, 22.0)]:
        segs = 36
        rb = [bm_st.verts.new((r_p*math.cos(2*math.pi*i/segs), r_p*math.sin(2*math.pi*i/segs), z0)) for i in range(segs)]
        rt = [bm_st.verts.new((r_p*math.cos(2*math.pi*i/segs), r_p*math.sin(2*math.pi*i/segs), z1)) for i in range(segs)]
        for i in range(segs):
            inext = (i + 1) % segs
            bm_st.faces.new((rb[i], rb[inext], rt[inext], rt[i]))
        bm_st.faces.new(rt)

    # Structural steel collars framing the spheres
    for zc, rad, hh in [(67.0, 16.5, 4.0), (113.0, 16.5, 4.0), (242.0, 15.5, 4.0), (284.0, 14.0, 4.0), (334.0, 6.5, 3.0), (350.0, 5.2, 3.0)]:
        add_cylinder_bm(bm_st, (0, 0, zc - hh*0.5), (0, 0, zc + hh*0.5), rad, rad * 0.96, 24)

    for i in range(3):
        a = math.radians(i * 120.0 + 30.0)
        ca, sa = math.cos(a), math.sin(a)
        # Concrete buttress footing piers planting cleanly into the plaza ground (Z=0..12m)
        add_cylinder_bm(bm_st, (63*ca, 63*sa, 0.0), (63*ca, 63*sa, 10.0), 8.5, 6.2, 16)
        # Tapered concrete diagonal buttress legs (real angle ~60 deg, dark concrete!)
        add_cylinder_bm(bm_st, (63*ca, 63*sa, 4.0), (15*ca, 15*sa, 88.0), 4.4, 3.5, 16)
        # 3 vertical structural elevator columns (Z=0 -> Z=263m, R=4.2m)
        add_cylinder_bm(bm_st, (13.5*ca, 13.5*sa, 0.0), (12.8*ca, 12.8*sa, 263.0), 4.2, 3.9, 16)
        # Upper 3 tapered struts (Z=275 -> Z=342m)
        add_cylinder_bm(bm_st, (8.5*ca, 8.5*sa, 276.0), (3.8*ca, 3.8*sa, 342.0), 2.5, 1.8, 12)

    for zr in (122, 144, 166, 188, 210, 232):
        for i in range(3):
            a0 = math.radians(i * 120.0 + 30.0)
            a1 = math.radians((i + 1) * 120.0 + 30.0)
            add_cylinder_bm(bm_st, (13.2*math.cos(a0), 13.2*math.sin(a0), zr), (13.2*math.cos(a1), 13.2*math.sin(a1), zr), 1.0, 1.0, 8)
    o_st = make_mesh_obj("OP_ConcreteStructure", bm_st, col, mat=mats["op_concrete"], smooth=True)
    o_st.parent = root

    # 4. Delicate Thin Vertical Cyan Accent LED Strips on Outer Face of Columns + Fine Ground Ring Accent (ref Photo 4!)
    bm_led = bmesh.new()
    for i in range(48):
        a0 = 2.0 * math.pi * i / 48.0
        a1 = 2.0 * math.pi * (i + 1) / 48.0
        add_cylinder_bm(bm_led, (63*math.cos(a0), 63*math.sin(a0), 1.2), (63*math.cos(a1), 63*math.sin(a1), 1.2), 0.75, 0.75, 6)
    for i in range(3):
        a = math.radians(i * 120.0 + 30.0)
        ca, sa = math.cos(a), math.sin(a)
        add_cylinder_bm(bm_led, (17.6*ca, 17.6*sa, 114.0), (17.0*ca, 17.0*sa, 240.0), 0.40, 0.40, 6)
        add_cylinder_bm(bm_led, (65*ca, 65*sa, 5.0), (18*ca, 18*sa, 72.0), 0.30, 0.30, 6)
    o_led = make_mesh_obj("OP_AccentLEDs", bm_led, col, mat=mats["op_cyan"], smooth=True)
    o_led.parent = root

    # 5. Segmented Dark-Steel Broadcast Antenna Mast (Z=350m -> 468m) with realistic stepped broadcast collars!
    bm_sp = bmesh.new()
    for z0, z1, r0, r1 in [
        (350.0, 385.0, 2.8, 2.0),
        (385.0, 420.0, 1.9, 1.2),
        (420.0, 452.0, 1.1, 0.55),
        (452.0, 468.0, 0.50, 0.18),
    ]:
        add_cylinder_bm(bm_sp, (0, 0, z0), (0, 0, z1), r0, r1, 12)
    # Broadcast equipment rings along mast
    for zm, rm in [(368.0, 3.8), (398.0, 2.9), (425.0, 2.1)]:
        add_cylinder_bm(bm_sp, (0, 0, zm - 1.2), (0, 0, zm + 1.2), rm, rm, 16)
    o_sp = make_mesh_obj("OP_BroadcastSpire", bm_sp, col, mat=mats["op_spire"], smooth=True)
    o_sp.parent = root

    b = add_red_beacon(col, "OP_Beacon", (0, 0, 469.5), radius=1.4, mat=beacon_mat)
    b.parent = root
    return root


def build_aurora_plaza(col, mats, beacon_mat, cx, cy):
    """185m Aurora Plaza (震旦国际大楼) — iconic golden glass tower + giant riverfront LED screen clearly visible on West & South-West faces!"""
    root = bpy.data.objects.new("Landmark_AuroraPlaza", None)
    root.location = (cx, cy, 0.0)
    root.rotation_euler = (0.0, 0.0, math.radians(-26.0))
    link_obj(root, col)

    bm = bmesh.new()
    for sx, sy, z0, z1 in [(40.0, 62.0, 0.0, 162.0), (35.0, 56.0, 162.0, 175.0), (26.0, 44.0, 175.0, 185.0)]:
        res = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(sx, sy, z1 - z0), verts=res["verts"])
        bmesh.ops.translate(bm, vec=(0.0, 0.0, 0.5 * (z0 + z1)), verts=res["verts"])
    o_b = make_mesh_obj("Aurora_GoldTower", bm, col, mat=mats["aurora_gold"], smooth=False)
    o_b.parent = root

    # Giant iconic Aurora waterfront LED screen facing West (-X) AND wrap on South (-Y) so clearly legible in BOTH aerial & riverfront angles!
    bm_led = bmesh.new()
    uv = bm_led.loops.layers.uv.new("UVMap")
    # West riverfront face (-X = -20.5)
    x_s = -20.5
    f = bm_led.faces.new((
        bm_led.verts.new((x_s,  29.0,  58.0)),
        bm_led.verts.new((x_s, -29.0,  58.0)),
        bm_led.verts.new((x_s, -29.0, 158.0)),
        bm_led.verts.new((x_s,  29.0, 158.0)),
    ))
    for lp, (u, v) in zip(f.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
        lp[uv].uv = (u, v)
    # South-facing wing (-Y = -31.5) so SW aerial camera sees "震旦 AURORA • I ♥ SH" unmistakably alongside Citigroup!
    y_s = -31.5
    fs = bm_led.faces.new((
        bm_led.verts.new((-18.5, y_s,  64.0)),
        bm_led.verts.new(( 18.5, y_s,  64.0)),
        bm_led.verts.new(( 18.5, y_s, 156.0)),
        bm_led.verts.new((-18.5, y_s, 156.0)),
    ))
    for lp, (u, v) in zip(fs.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
        lp[uv].uv = (u, v)
    o_led = make_mesh_obj("Aurora_GiantLED", bm_led, col, mat=mats["aurora_led"], smooth=False)
    o_led.parent = root

    # Grounded 5-Story Commercial Podium, Illuminated Lobby Arcade & Dark Granite Riverside Terrace (NO floating base!)
    bm_ap = bmesh.new()
    for sx, sy, sz, tx, ty, tz in [
        (56.0, 78.0, 24.0,  2.0, 0.0, 12.0),  # Main 5-story glazed podium wing
        (46.0, 68.0,  7.5, -2.0, 0.0, 27.5),  # Stepped skylight gallery terrace
    ]:
        res = bmesh.ops.create_cube(bm_ap, size=1.0)
        bmesh.ops.scale(bm_ap, vec=(sx, sy, sz), verts=res["verts"])
        bmesh.ops.translate(bm_ap, vec=(tx, ty, tz), verts=res["verts"])
    make_mesh_obj("Aurora_Podium", bm_ap, col, mat=mats["osm_high_warm"], smooth=False).parent = root

    bm_aplz = bmesh.new()
    res = bmesh.ops.create_cube(bm_aplz, size=1.0)
    bmesh.ops.scale(bm_aplz, vec=(68.0, 90.0, 2.2), verts=res["verts"])
    bmesh.ops.translate(bm_aplz, vec=(2.0, 0.0, 1.1), verts=res["verts"])
    make_mesh_obj("Aurora_Plaza", bm_aplz, col, mat=mats["roof_mech"], smooth=False).parent = root

    add_red_beacon(col, "Aurora_Beacon", (0, 0, 186.5), radius=1.0, mat=beacon_mat).parent = root
    return root


def build_citigroup_tower(col, mats, beacon_mat, cx, cy):
    """180m Citigroup Tower (花旗集团大厦) — iconic full-height riverfront LED curtain wall + sculpted 5F grounded podium & lobby plaza!"""
    root = bpy.data.objects.new("Landmark_CitigroupTower", None)
    root.location = (cx, cy, 0.0)
    root.rotation_euler = (0.0, 0.0, math.radians(-18.0))
    link_obj(root, col)

    bm = bmesh.new()
    res = bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(36.0, 56.0, 180.0), verts=res["verts"])
    bmesh.ops.translate(bm, vec=(0.0, 0.0, 90.0), verts=res["verts"])
    o_b = make_mesh_obj("Citigroup_Body", bm, col, mat=mats["osm_high_cool"], smooth=False)
    o_b.parent = root

    # Giant riverfront LED wall (-X face facing Huangpu River & Bund, +X face visible from Pudong aerial!)
    bm_led = bmesh.new()
    uv = bm_led.loops.layers.uv.new("UVMap")
    for x_s, y_a, y_b in [(-18.6, 26.5, -26.5), (18.6, -26.5, 26.5)]:
        v0 = bm_led.verts.new((x_s, y_a,  36.0))
        v1 = bm_led.verts.new((x_s, y_b,  36.0))
        v2 = bm_led.verts.new((x_s, y_b, 178.0))
        v3 = bm_led.verts.new((x_s, y_a, 178.0))
        f = bm_led.faces.new((v0, v1, v2, v3))
        for lp, (u, v) in zip(f.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
            lp[uv].uv = (u, v)
    o_led = make_mesh_obj("Citigroup_GiantLED", bm_led, col, mat=mats["citigroup_led"], smooth=False)
    o_led.parent = root

    # Grounded 5-Story Glazed Commercial Podium, Entrance Canopy & Granite Riverside Plaza (eliminates floating look!)
    bm_cp = bmesh.new()
    for sx, sy, sz, tx, ty, tz in [
        (54.0, 74.0, 26.0,  4.0, 0.0, 13.0),  # 5-story architectural banking podium
        (44.0, 62.0,  8.0,  2.0, 0.0, 30.0),  # Stepped podium roof deck connecting cleanly to LED lower sill (36m)
        (16.0, 38.0,  5.0, -24.0, 0.0, 9.5),  # West riverfront illuminated entrance canopy!
    ]:
        res = bmesh.ops.create_cube(bm_cp, size=1.0)
        bmesh.ops.scale(bm_cp, vec=(sx, sy, sz), verts=res["verts"])
        bmesh.ops.translate(bm_cp, vec=(tx, ty, tz), verts=res["verts"])
    make_mesh_obj("Citigroup_Podium", bm_cp, col, mat=mats["osm_high_warm"], smooth=False).parent = root

    bm_cplz = bmesh.new()
    res = bmesh.ops.create_cube(bm_cplz, size=1.0)
    bmesh.ops.scale(bm_cplz, vec=(68.0, 88.0, 2.2), verts=res["verts"])
    bmesh.ops.translate(bm_cplz, vec=(2.0, 0.0, 1.1), verts=res["verts"])
    make_mesh_obj("Citigroup_Plaza", bm_cplz, col, mat=mats["roof_mech"], smooth=False).parent = root

    add_red_beacon(col, "Citigroup_Beacon", (0, 0, 181.5), radius=1.0, mat=beacon_mat).parent = root
    return root


def build_ifc_twins_and_lujiazui_icons(col, mats, beacon_mat, landmarks, osm_data=None, river_pts=None):
    """Build True-to-Photo César Pelli Shanghai IFC Twin Towers (260m/250m faceted crystal glass + asymmetric diamond crowns)
    + Apple Store Pudong Glass Cylinder + Super Brand Mall (正大广场) + Lujiazui Bank HQ Row + Refined Mingzhu Ring!"""
    # 1. True-to-Photo César Pelli Shanghai IFC South (250m) & IFC North (260m)
    # Sleek tall chamfered-rectangular crystal-glass prisms with angled triangular facet-cut crowns gesturing toward each other!
    bm_ifc_fins  = bmesh.new()
    bm_ifc_crown = bmesh.new()

    def ifc_crystal_ring(hw, hd, ch, shift_x=0.0):
        """Crisp 8-vertex chamfered rectangle (César Pelli faceted crystal footprint — NOT a rounded barrel!)."""
        return [
            (-hw + ch + shift_x, -hd),
            ( hw - ch + shift_x, -hd),
            ( hw      + shift_x, -hd + ch),
            ( hw      + shift_x,  hd - ch),
            ( hw - ch + shift_x,  hd),
            (-hw + ch + shift_x,  hd),
            (-hw      + shift_x,  hd - ch),
            (-hw      + shift_x, -hd + ch),
        ]

    def add_bar_ifc(bm_t, p0, p1, r=0.55):
        v0, v1 = Vector(p0), Vector(p1)
        d = v1 - v0
        if d.length < 0.2:
            return
        z_ax = d.normalized()
        up = Vector((0, 0, 1)) if abs(z_ax.z) < 0.95 else Vector((1, 0, 0))
        x_ax = up.cross(z_ax).normalized() * r
        y_ax = z_ax.cross(x_ax).normalized() * r
        c0 = [bm_t.verts.new(v0 + x_ax), bm_t.verts.new(v0 + y_ax), bm_t.verts.new(v0 - x_ax), bm_t.verts.new(v0 - y_ax)]
        c1 = [bm_t.verts.new(v1 + x_ax), bm_t.verts.new(v1 + y_ax), bm_t.verts.new(v1 - x_ax), bm_t.verts.new(v1 - y_ax)]
        for k in range(4):
            kn = (k + 1) % 4
            bm_t.faces.new((c0[k], c0[kn], c1[kn], c1[k]))

    for key, rot_d, gesture_sgn in [("ifc_south", 24.0, 1.0), ("ifc_north", 24.0, -1.0)]:
        lm = landmarks[key]
        h = lm["h"]
        ca, sa = math.cos(math.radians(rot_d)), math.sin(math.radians(rot_d))
        bm = bmesh.new()
        # Sleek straight crystalline shaft (0 -> h-42m) + sharp César Pelli diagonal diamond-cut facet crown (h-42m -> h)!
        # Opposing towers lean their crystal bevels gently toward each other ("gesturing" dialogue!)
        z_specs = [
            (0.0,      21.5, 16.5, 4.2, 0.0),
            (h - 92.0, 21.0, 16.2, 4.6, 0.0),
            (h - 42.0, 20.4, 15.8, 5.2, 0.0),
            (h - 22.0, 16.2, 13.4, 6.2, gesture_sgn * 2.2),
            (h - 6.0,  10.8,  9.6, 4.8, gesture_sgn * 3.8),
            (h,         7.4,  6.8, 3.2, gesture_sgn * 4.4),
        ]
        rings = []
        for z, hw, hd, ch, sx in z_specs:
            rings.append([bm.verts.new((px, py, z)) for (px, py) in ifc_crystal_ring(hw, hd, ch, sx)])
        for iz in range(len(rings) - 1):
            for i in range(8):
                inext = (i + 1) % 8
                bm.faces.new((rings[iz][i], rings[iz][inext], rings[iz+1][inext], rings[iz+1][i]))
        bm.faces.new(rings[-1])
        # Use sleek silver-blue low-E crystal glass material (true to real Shanghai IFC!)
        obj = make_mesh_obj(f"Landmark_{key}", bm, col, mat=mats["osm_high_cool"], smooth=False)
        obj.location = (lm["x"], lm["y"], 0.0)
        obj.rotation_euler = (0.0, 0.0, math.radians(rot_d))
        add_red_beacon(col, f"{key}_Beacon", (lm["x"], lm["y"], h + 2.0), radius=1.1, mat=beacon_mat)

        def to_w(lx, ly, lz):
            return (lm["x"] + lx * ca - ly * sa, lm["y"] + lx * sa + ly * ca, lz)

        # Uninterrupted fine vertical silver-titanium architectural corner & face fins
        ring_coords = [ifc_crystal_ring(hw + 0.35, hd + 0.35, ch, sx) for (_, hw, hd, ch, sx) in z_specs]
        for iz in range(len(z_specs) - 1):
            z0 = z_specs[iz][0]
            z1 = z_specs[iz + 1][0]
            for i in range(8):
                p0 = to_w(ring_coords[iz][i][0], ring_coords[iz][i][1], z0)
                p1 = to_w(ring_coords[iz + 1][i][0], ring_coords[iz + 1][i][1], z1)
                add_bar_ifc(bm_ifc_fins, p0, p1, r=0.45)

        # Signature Illuminated Diagonal Crystal-Diamond Crown Edge Lines (only on the upper crystal crown facets, Z >= h-42m!)
        for iz in range(2, len(z_specs) - 1):
            z0 = z_specs[iz][0]
            z1 = z_specs[iz + 1][0]
            for i in range(8):
                inext = (i + 1) % 8
                p0 = to_w(ring_coords[iz][i][0], ring_coords[iz][i][1], z0)
                p1 = to_w(ring_coords[iz + 1][i][0], ring_coords[iz + 1][i][1], z1)
                add_bar_ifc(bm_ifc_crown, p0, p1, r=0.52)
                if iz == len(z_specs) - 2:
                    q0 = to_w(ring_coords[iz + 1][i][0], ring_coords[iz + 1][i][1], z1)
                    q1 = to_w(ring_coords[iz + 1][inext][0], ring_coords[iz + 1][inext][1], z1)
                    add_bar_ifc(bm_ifc_crown, q0, q1, r=0.55)

    make_mesh_obj("IFC_SteelFins", bm_ifc_fins, col, mat=mats["op_concrete"], smooth=False)
    make_mesh_obj("IFC_CrownGlow", bm_ifc_crown, col, mat=mats["op_deck_warm"], smooth=False)

    # 1b. Iconic 5-Story Shanghai IFC Mall Curved Podium + Sunken Circular Plaza + World-Famous Apple Pudong Glass Cylinder!
    ix = 0.5 * (landmarks["ifc_north"]["x"] + landmarks["ifc_south"]["x"])
    iy = 0.5 * (landmarks["ifc_north"]["y"] + landmarks["ifc_south"]["y"])
    ca_i, sa_i = math.cos(math.radians(24.0)), math.sin(math.radians(24.0))
    bm_ifcp = bmesh.new()
    for sx, sy, sz, tx, ty, tz in [
        (124.0, 82.0, 24.0, 0.0, 0.0, 12.0),
        ( 98.0, 62.0,  7.0, 0.0, 0.0, 27.5),
        ( 54.0, 38.0,  5.0, 0.0, -36.0, 26.0),
    ]:
        res = bmesh.ops.create_cube(bm_ifcp, size=1.0)
        bmesh.ops.scale(bm_ifcp, vec=(sx, sy, sz), verts=res["verts"])
        bmesh.ops.translate(bm_ifcp, vec=(tx, ty, tz), verts=res["verts"])
    o_ifcp = make_mesh_obj("IFC_Mall_Podium", bm_ifcp, col, mat=mats["osm_high_warm"], smooth=False)
    o_ifcp.location = (ix, iy, 0.0)
    o_ifcp.rotation_euler = (0.0, 0.0, math.radians(24.0))

    bm_ifcplz = bmesh.new()
    res = bmesh.ops.create_cube(bm_ifcplz, size=1.0)
    bmesh.ops.scale(bm_ifcplz, vec=(144.0, 102.0, 2.2), verts=res["verts"])
    bmesh.ops.translate(bm_ifcplz, vec=(0.0, 0.0, 1.1), verts=res["verts"])
    o_ifcplz = make_mesh_obj("IFC_Mall_Plaza", bm_ifcplz, col, mat=mats["roof_mech"], smooth=False)
    o_ifcplz.location = (ix, iy, 0.0)
    o_ifcplz.rotation_euler = (0.0, 0.0, math.radians(24.0))

    # Iconic 12m-tall Glass Cylinder Apple Store Pudong Pavilion (Apple 浦东旗舰店) in the front plaza of IFC!
    ax, ay = ix - 48.0 * ca_i - 36.0 * sa_i, iy - 48.0 * sa_i + 36.0 * ca_i
    bm_ap = bmesh.new()
    segs_ap = 28
    rb = [bm_ap.verts.new((ax + 8.5 * math.cos(2*math.pi*k/segs_ap), ay + 8.5 * math.sin(2*math.pi*k/segs_ap), 0.5)) for k in range(segs_ap)]
    rt = [bm_ap.verts.new((ax + 8.5 * math.cos(2*math.pi*k/segs_ap), ay + 8.5 * math.sin(2*math.pi*k/segs_ap), 13.0)) for k in range(segs_ap)]
    for k in range(segs_ap):
        kn = (k + 1) % segs_ap
        bm_ap.faces.new((rb[k], rb[kn], rt[kn], rt[k]))
    bm_ap.faces.new(rt)
    make_mesh_obj("IFC_AppleCylinder", bm_ap, col, mat=mats["op_cyan"], smooth=True)

    # 1c. Immediate Neighbors of IFC & Lujiazui Financial Core (正大广场 Super Brand Mall + 时代金融中心/上海银行/恒生/太平/渣打/招商/平安!)
    # Fills the EXACT gap between Jin Mao, Central Green Park, IFC & BOC!
    bm_sbm = bmesh.new()
    for sx, sy, sz, tx, ty, tz in [
        (145.0, 78.0, 42.0, -565.0, 355.0, 21.0),  # 正大广场主商场 (Super Brand Mall)
        (110.0, 56.0, 14.0, -565.0, 355.0, 49.0),  # 正大广场玻璃采光顶层
    ]:
        res = bmesh.ops.create_cube(bm_sbm, size=1.0)
        bmesh.ops.scale(bm_sbm, vec=(sx, sy, sz), verts=res["verts"])
        bmesh.ops.rotate(bm_sbm, matrix=Matrix.Rotation(math.radians(-18.0), 3, 'Z'), verts=res["verts"])
        bmesh.ops.translate(bm_sbm, vec=(tx, ty, tz), verts=res["verts"])
    make_mesh_obj("Landmark_SuperBrandMall", bm_sbm, col, mat=mats["osm_high_warm"], smooth=False)

    bm_bk_c = bmesh.new()
    bm_bk_w = bmesh.new()
    core_banks = [
        # (x, y, w, d, h, rot_deg, kind) — Real Lujiazui Bank HQ Row along Yincheng Rd & Century Ave!
        (-152.0, 398.0, 42.0, 34.0, 269.0,  22.0, "cool"),  # 时代金融中心 (One Lujiazui 269m)
        ( -22.0, 382.0, 44.0, 34.0, 252.0,  20.0, "warm"),  # 上海银行大厦 (Bank of Shanghai 252m)
        ( -96.0, 302.0, 38.0, 32.0, 203.0,  20.0, "cool"),  # 恒生银行大厦 (HSBC Building 203m)
        (  72.0, 342.0, 40.0, 32.0, 216.0,  22.0, "cool"),  # 太平金融大厦 (Taiping Finance 216m)
        (  98.0, 238.0, 38.0, 30.0, 142.0,  22.0, "warm"),  # 渣打银行大厦 (Standard Chartered)
        (  12.0, 230.0, 38.0, 30.0, 178.0,  22.0, "cool"),  # 中建大厦 / 银城中路塔楼
        ( 192.0, 282.0, 42.0, 34.0, 208.0,  18.0, "warm"),  # 招商银行上海大厦 (208m)
        ( 186.0, 168.0, 38.0, 32.0, 180.0,  18.0, "cool"),  # 平安金融大厦 (180m)
        (-285.0, 315.0, 36.0, 30.0, 165.0,  24.0, "warm"),  # 国金中心东侧写字楼/汇丰配楼
    ]
    major_segs = collect_major_osm_road_segs(osm_data)
    for bx, by, bw, bd, bh, brot, kind in core_banks:
        podium_rad = 0.5 * math.hypot(bw * 1.28, bd * 1.28)
        pos = nudge_clear_of_roads(bx, by, podium_rad, major_segs, river_pts, extra_margin=3.0)
        if pos is None:
            continue
        bx, by = pos
        bm_t = bm_bk_c if kind == "cool" else bm_bk_w
        # Main shaft + subtle stepped top crown + 4-story podium
        for sc_xy, z0, z1 in [(1.28, 0.0, 18.0), (1.0, 18.0, bh - 18.0), (0.82, bh - 18.0, bh)]:
            res = bmesh.ops.create_cube(bm_t, size=1.0)
            bmesh.ops.scale(bm_t, vec=(bw * sc_xy, bd * sc_xy, z1 - z0), verts=res["verts"])
            bmesh.ops.rotate(bm_t, matrix=Matrix.Rotation(math.radians(brot), 3, 'Z'), verts=res["verts"])
            bmesh.ops.translate(bm_t, vec=(bx, by, 0.5 * (z0 + z1)), verts=res["verts"])
    make_mesh_obj("Landmark_LujiazuiBanksCool", bm_bk_c, col, mat=mats["osm_high_cool"], smooth=False)
    make_mesh_obj("Landmark_LujiazuiBanksWarm", bm_bk_w, col, mat=mats["osm_high_warm"], smooth=False)

    # 2. Bank of China Tower (中银大厦, 226m) — sleek tapered silver-blue twin-wing skyscraper + grounded 4F podium!
    boc = landmarks["boc_tower"]
    bm_boc = bmesh.new()
    for sx, sy, z0, z1 in [(44.0, 32.0, 0.0, 185.0), (36.0, 26.0, 185.0, 215.0), (24.0, 18.0, 215.0, 226.0)]:
        res = bmesh.ops.create_cube(bm_boc, size=1.0)
        bmesh.ops.scale(bm_boc, vec=(sx, sy, z1 - z0), verts=res["verts"])
        bmesh.ops.translate(bm_boc, vec=(0.0, 0.0, 0.5 * (z0 + z1)), verts=res["verts"])
    o_boc = make_mesh_obj("Landmark_BOC", bm_boc, col, mat=mats["osm_high_cool"], smooth=False)
    o_boc.location = (boc["x"], boc["y"], 0.0)
    o_boc.rotation_euler = (0.0, 0.0, math.radians(32.0))

    bm_bocp = bmesh.new()
    res = bmesh.ops.create_cube(bm_bocp, size=1.0)
    bmesh.ops.scale(bm_bocp, vec=(62.0, 50.0, 20.0), verts=res["verts"])
    bmesh.ops.translate(bm_bocp, vec=(0.0, 0.0, 10.0), verts=res["verts"])
    o_bocp = make_mesh_obj("BOC_Podium", bm_bocp, col, mat=mats["osm_high_warm"], smooth=False)
    o_bocp.location = (boc["x"], boc["y"], 0.0)
    o_bocp.rotation_euler = (0.0, 0.0, math.radians(32.0))

    # 3. Refined Lujiazui Iconic Circular Pedestrian Skybridge (明珠环 — elevated white-silver ring + 16 support piers + 4 spoke walkways!)
    rng = landmarks["lujiazui_ring"]
    bm_ring = bmesh.new()
    R_in, R_out, Z_b, Z_t = 52.0, 62.5, 8.2, 10.4
    segs = 48
    vb_i, vb_o, vt_i, vt_o = [], [], [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        vb_i.append(bm_ring.verts.new((R_in*ca, R_in*sa, Z_b)))
        vb_o.append(bm_ring.verts.new((R_out*ca, R_out*sa, Z_b)))
        vt_i.append(bm_ring.verts.new((R_in*ca, R_in*sa, Z_t)))
        vt_o.append(bm_ring.verts.new((R_out*ca, R_out*sa, Z_t)))
    for i in range(segs):
        inext = (i + 1) % segs
        bm_ring.faces.new((vt_i[i], vt_o[i], vt_o[inext], vt_i[inext]))
        bm_ring.faces.new((vb_o[i], vb_o[inext], vt_o[inext], vt_o[i]))
        bm_ring.faces.new((vb_i[inext], vb_i[i], vt_i[i], vt_i[inext]))
    # 16 Architectural Support Piers grounding the elevated ring skybridge
    for i in range(16):
        a = 2.0 * math.pi * i / 16.0
        px, py = 57.2 * math.cos(a), 57.2 * math.sin(a)
        res_p = bmesh.ops.create_cube(bm_ring, size=1.0)
        bmesh.ops.scale(bm_ring, vec=(2.4, 2.4, 8.4), verts=res_p["verts"])
        bmesh.ops.translate(bm_ring, vec=(px, py, 4.2), verts=res_p["verts"])
    # 4 Radiating Elevated Spoke Walkways connecting Mingzhu Ring to Oriental Pearl, IFC & Century Ave!
    for deg_s in (35.0, 125.0, 215.0, 310.0):
        as_r = math.radians(deg_s)
        res_s = bmesh.ops.create_cube(bm_ring, size=1.0)
        bmesh.ops.scale(bm_ring, vec=(55.0, 8.5, 2.0), verts=res_s["verts"])
        bmesh.ops.rotate(bm_ring, matrix=Matrix.Rotation(as_r, 3, 'Z'), verts=res_s["verts"])
        bmesh.ops.translate(bm_ring, vec=(86.0 * math.cos(as_r), 86.0 * math.sin(as_r), 9.2), verts=res_s["verts"])
    o_rng = make_mesh_obj("Landmark_LujiazuiRingBridge", bm_ring, col, mat=mats["op_concrete"], smooth=False)
    o_rng.location = (rng["x"], rng["y"], 0.0)

    # 4. Puxi Bund Iconic Silhouettes: Peace Hotel (和平饭店 green pyramid roof) & Customs House (海关大楼 clock tower)
    ph = landmarks["peace_hotel"]
    bm_ph = bmesh.new()
    res = bmesh.ops.create_cube(bm_ph, size=1.0)
    bmesh.ops.scale(bm_ph, vec=(48.0, 62.0, 56.0), verts=res["verts"])
    bmesh.ops.translate(bm_ph, vec=(0.0, 0.0, 28.0), verts=res["verts"])
    # Pyramid roof
    p_base = [bm_ph.verts.new((x, y, 56.0)) for x, y in [(-14,-14),(14,-14),(14,14),(-14,14)]]
    p_tip = bm_ph.verts.new((0.0, 0.0, 77.0))
    for i in range(4):
        bm_ph.faces.new((p_base[i], p_base[(i+1)%4], p_tip))
    o_ph = make_mesh_obj("Landmark_PeaceHotel", bm_ph, col, mat=mats["osm_bund_heritage"], smooth=False)
    o_ph.location = (ph["x"], ph["y"], 0.0)

    ch = landmarks["customs_house"]
    bm_ch = bmesh.new()
    res = bmesh.ops.create_cube(bm_ch, size=1.0)
    bmesh.ops.scale(bm_ch, vec=(44.0, 76.0, 44.0), verts=res["verts"])
    bmesh.ops.translate(bm_ch, vec=(0.0, 0.0, 22.0), verts=res["verts"])
    res2 = bmesh.ops.create_cube(bm_ch, size=1.0)
    bmesh.ops.scale(bm_ch, vec=(16.0, 16.0, 35.0), verts=res2["verts"])
    bmesh.ops.translate(bm_ch, vec=(12.0, 0.0, 61.5), verts=res2["verts"])
    o_ch = make_mesh_obj("Landmark_CustomsHouse", bm_ch, col, mat=mats["osm_bund_heritage"], smooth=False)
    o_ch.location = (ch["x"], ch["y"], 0.0)


# ---------------------------------------------------------------------------
# Huangpu River S-Bend Water, Pudong & Puxi Land Decks + Waterfront Lights + Boats
# ---------------------------------------------------------------------------
def build_huangpu_and_ground(col, mats):
    river_pts = sample_river_spline(subdivs=8)

    # 1. Giant 48km-diameter Circular City Ground Disk at Z = 0.0m (ZERO square corners, melts seamlessly into Mist!)
    bm_land = bmesh.new()
    R_DISK = 24000.0
    disk_verts = [bm_land.verts.new((R_DISK * math.cos(2*math.pi*i/64), R_DISK * math.sin(2*math.pi*i/64), 0.0)) for i in range(64)]
    bm_land.faces.new(disk_verts)
    make_mesh_obj("Env_PudongPuxiLand", bm_land, col, mat=mats["ground"], smooth=False)

    # 2. Compute left (Puxi) and right (Pudong) embankment curves from real Huangpu River S-bend spline
    puxi_bank = []
    pudong_bank = []
    n = len(river_pts)
    for i in range(n):
        rx, ry, hw = river_pts[i]
        p_prev = river_pts[max(0, i - 1)]
        p_next = river_pts[min(n - 1, i + 1)]
        tx, ty = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
        tl = math.hypot(tx, ty) or 1.0
        tx, ty = tx / tl, ty / tl
        nx_l, ny_l = -ty, tx
        nx_r, ny_r = ty, -tx
        puxi_bank.append((rx + nx_l * hw, ry + ny_l * hw, nx_l, ny_l))
        pudong_bank.append((rx + nx_r * hw, ry + ny_r * hw, nx_r, ny_r))

    # 3. Huangpu River Water Surface strictly inside the real S-bend channel with world-scale UVs (42m tile for crisp WebGL & Cycles waves!)
    bm_w = bmesh.new()
    uv_w = bm_w.loops.layers.uv.new("UVMap")
    vl = [bm_w.verts.new((x, y, 0.06)) for (x, y, _, _) in puxi_bank]
    vr = [bm_w.verts.new((x, y, 0.06)) for (x, y, _, _) in pudong_bank]
    for i in range(n - 1):
        f = bm_w.faces.new((vl[i], vr[i], vr[i+1], vl[i+1]))
        for lp in f.loops:
            co = lp.vert.co
            lp[uv_w].uv = (co.x / 42.0, co.y / 42.0)
    make_mesh_obj("Env_HuangpuRiverWater", bm_w, col, mat=mats["water"], smooth=False)

    # 4. Raised Granite Embankment Curbs & Subtle Golden Waterfront Promenade Strips on BOTH banks
    bm_wall = bmesh.new()
    bm_prom = bmesh.new()
    for bank_pts in (pudong_bank, puxi_bank):
        for i in range(n - 1):
            x0, y0, nx0, ny0 = bank_pts[i]
            x1, y1, nx1, ny1 = bank_pts[i+1]
            # Subtle dark embankment coping wall (Z = 0.0 -> 1.8m)
            w0 = bm_wall.verts.new((x0, y0, 1.8))
            w1 = bm_wall.verts.new((x1, y1, 1.8))
            w2 = bm_wall.verts.new((x1 + nx1 * 4.5, y1 + ny1 * 4.5, 1.8))
            w3 = bm_wall.verts.new((x0 + nx0 * 4.5, y0 + ny0 * 4.5, 1.8))
            bm_wall.faces.new((w0, w1, w2, w3))
            # Delicate warm waterfront promenade strip
            p0 = bm_prom.verts.new((x0 + nx0 * 1.0, y0 + ny0 * 1.0, 1.95))
            p1 = bm_prom.verts.new((x1 + nx1 * 1.0, y1 + ny1 * 1.0, 1.95))
            p2 = bm_prom.verts.new((x1 + nx1 * 3.2, y1 + ny1 * 3.2, 1.95))
            p3 = bm_prom.verts.new((x0 + nx0 * 3.2, y0 + ny0 * 3.2, 1.95))
            bm_prom.faces.new((p0, p1, p2, p3))
    make_mesh_obj("Env_EmbankmentWalls", bm_wall, col, mat=mats["roof_mech"], smooth=False)
    make_mesh_obj("Env_WaterfrontPromenadeLED", bm_prom, col, mat=mats["waterfront_glow"], smooth=False)

    # 5. Animated Huangpu River Cruise Boats gliding cleanly on the water surface (Z = +0.35m)!
    boat_col = get_or_create_collection("Env_RiverBoats", col)
    rng = random.Random(42)
    for b_idx in range(14):
        idx_start = int((b_idx / 14.0) * (len(river_pts) - 14)) + 4
        idx_end   = min(len(river_pts) - 2, idx_start + 8)
        lane_off  = rng.uniform(-0.55, 0.55)
        reverse   = (b_idx % 2 == 1)
        if reverse:
            idx_start, idx_end = idx_end, idx_start

        rx0, ry0, hw0 = river_pts[idx_start]
        rx1, ry1, hw1 = river_pts[idx_end]
        dx, dy = rx1 - rx0, ry1 - ry0
        ang = math.atan2(dy, dx)
        nx, ny = -math.sin(ang), math.cos(ang)
        sx0, sy0 = rx0 + nx * hw0 * lane_off, ry0 + ny * hw0 * lane_off
        sx1, sy1 = rx1 + nx * hw1 * lane_off, ry1 + ny * hw1 * lane_off

        bm_b = bmesh.new()
        res = bmesh.ops.create_cube(bm_b, size=1.0)
        bmesh.ops.scale(bm_b, vec=(36.0, 9.0, 5.5), verts=res["verts"])
        bmesh.ops.translate(bm_b, vec=(0.0, 0.0, 2.2), verts=res["verts"])
        boat = make_mesh_obj(f"Boat_{b_idx:02d}", bm_b, boat_col, mat=mats["boat_glow"], smooth=False)
        boat.location = (sx0, sy0, 0.25)
        boat.rotation_euler = (0.0, 0.0, ang)
        boat.keyframe_insert(data_path="location", frame=1)
        boat.location = (sx1, sy1, 0.25)
        boat.keyframe_insert(data_path="location", frame=240)

        bm_wk = bmesh.new()
        w0 = bm_wk.verts.new((-18.0, 0.0, 0.05))
        w1 = bm_wk.verts.new((-85.0, -14.0, 0.05))
        w2 = bm_wk.verts.new((-85.0,  14.0, 0.05))
        bm_wk.faces.new((w0, w1, w2))
        wake = make_mesh_obj(f"BoatWake_{b_idx:02d}", bm_wk, boat_col, mat=mats["boat_wake"], smooth=False)
        wake.parent = boat

    return river_pts


# ---------------------------------------------------------------------------
# Real OSM 3,186 Buildings (Batched into 4 fast mesh pools!) + 712 Glowing Roads
# ---------------------------------------------------------------------------
def build_osm_city_and_roads(col, mats, osm_data, river_pts):
    landmarks = osm_data["landmarks"]
    # Smart height-aware exclusion zones:
    # (x, y, tall_radius, low_radius): excludes tall OSM parts inside tall_radius so hand-modeled hero towers
    # never collide, while KEEPING real OSM low-rise podiums/wings outside low_radius right beneath the Three-Piece Suite!
    exclusions = [
        (landmarks["shanghai_tower"]["x"],  landmarks["shanghai_tower"]["y"],  92.0, 48.0),
        (landmarks["jin_mao_tower"]["x"],   landmarks["jin_mao_tower"]["y"],   68.0, 32.0),
        (landmarks["swfc"]["x"],            landmarks["swfc"]["y"],            68.0, 34.0),
        (landmarks["oriental_pearl"]["x"],  landmarks["oriental_pearl"]["y"],  85.0, 62.0),
        (landmarks["ifc_south"]["x"],       landmarks["ifc_south"]["y"],       42.0, 36.0),
        (landmarks["ifc_north"]["x"],       landmarks["ifc_north"]["y"],       42.0, 36.0),
        (landmarks["aurora_plaza"]["x"],    landmarks["aurora_plaza"]["y"],    42.0, 38.0),
        (landmarks["citigroup_tower"]["x"], landmarks["citigroup_tower"]["y"], 40.0, 36.0),
        (landmarks["boc_tower"]["x"],       landmarks["boc_tower"]["y"],       38.0, 34.0),
        (landmarks["peace_hotel"]["x"],     landmarks["peace_hotel"]["y"],     40.0, 36.0),
        (landmarks["customs_house"]["x"],   landmarks["customs_house"]["y"],   42.0, 38.0),
    ]

    # Exclusion zones also cover sculpted Hongkou North Bund & Yangpu East Bund Hero Landmarks!
    nb_sinar_x, nb_sinar_y = latlon_to_xy(31.2488, 121.4986)     # 白玉兰广场 320m
    nb_raf_x,   nb_raf_y   = latlon_to_xy(31.2515, 121.5082)     # 北外滩来福士双子塔 263m
    exclusions.extend([
        (nb_sinar_x, nb_sinar_y, 70.0, 48.0),
        (nb_raf_x,   nb_raf_y,   78.0, 52.0),
    ])

    bms = {
        "high_cool": bmesh.new(),
        "high_warm": bmesh.new(),
        "mid_city":  bmesh.new(),
        "bund":      bmesh.new(),
        "roof_mech": bmesh.new(),
        "outlines":  bmesh.new(),
    }

    rng = random.Random(2026)
    built_count = 0

    for b in osm_data["buildings"]:
        cx, cy = b["cx"], b["cy"]
        # Expanded 360-deg bounds covering Lujiazui + Puxi Bund + People's Square + South Bund/Nanpu + Hongkou North Bund + Yangpu!
        if cx < -4100 or cx > 3900 or cy < -3400 or cy > 3400:
            continue
        if is_in_huangpu_river(cx, cy, river_pts, pad=4.0):
            continue
        # Smart height-aware exclusion: keep real low-rise OSM podiums (h <= 45m) around the Three-Piece Suite!
        raw_h = b["h"]
        is_low_podium = (raw_h is not None and raw_h <= 45.0)
        skip = False
        for ex, ey, er_tall, er_low in exclusions:
            er = er_low if is_low_podium else er_tall
            if (cx - ex) ** 2 + (cy - ey) ** 2 < er * er:
                skip = True
                break
        if skip:
            continue

        pts = b["pts"]
        if len(pts) < 3 or len(pts) > 64:
            continue

        # Determine height (real OSM height, or realistic Shanghai Lujiazui/Puxi estimate!)
        h = b["h"]
        dist_ljz = math.hypot(cx + 220.0, cy - 180.0)
        is_puxi_bund = (cx < -1300.0 and -450.0 < cy < 950.0)
        if h is None:
            if is_puxi_bund:
                h = rng.uniform(28.0, 52.0)
            elif dist_ljz < 650.0:
                h = rng.uniform(45.0, 145.0)
            elif dist_ljz < 1200.0:
                h = rng.uniform(26.0, 88.0)
            else:
                h = rng.uniform(18.0, 58.0)
        else:
            h = max(8.0, min(330.0, h))
        # Always anchor OSM buildings solidly to ground Z = 0.0m (prevents floating elevated OSM building:part shards!)
        z0 = 0.0
        if h <= 3.0:
            continue

        # Pick architectural pool
        if is_puxi_bund and h < 85.0:
            bm = bms["bund"]
        elif h >= 95.0:
            bm = bms["high_cool"] if (b["id"] % 2 == 0) else bms["high_warm"]
        else:
            bm = bms["mid_city"]

        # Clean duplicate consecutive vertices & verify non-zero area
        clean = []
        for p in pts:
            if not clean or (abs(p[0] - clean[-1][0]) > 0.2 or abs(p[1] - clean[-1][1]) > 0.2):
                clean.append(p)
        if len(clean) < 3:
            continue
        # Ensure counter-clockwise winding (positive signed area)
        area2 = sum(clean[i][0] * clean[(i+1)%len(clean)][1] - clean[(i+1)%len(clean)][0] * clean[i][1] for i in range(len(clean)))
        if abs(area2) < 12.0:
            continue
        if area2 < 0:
            clean.reverse()

        n = len(clean)
        vb = [bm.verts.new((x, y, z0)) for (x, y) in clean]
        vt = [bm.verts.new((x, y, h))  for (x, y) in clean]
        try:
            for i in range(n):
                inext = (i + 1) % n
                bm.faces.new((vb[i], vb[inext], vt[inext], vt[i]))
            bm.faces.new(vt)
            built_count += 1
        except ValueError:
            continue

        # Add crisp architectural rooftop parapet coping outline on Lujiazui core buildings (<820m from Three-Piece Suite)
        # so every surrounding building & base podium reads with a clean silhouette from top-down (NO garish neon rings!)
        if math.hypot(cx, cy) < 820.0:
            obm = bms["outlines"]
            par_w = 1.15
            z_par = h + 0.35
            for i in range(n):
                x0, y0 = clean[i]
                x1, y1 = clean[(i + 1) % n]
                dx, dy = x1 - x0, y1 - y0
                el = math.hypot(dx, dy)
                if el < 0.8:
                    continue
                # Inward normal for CCW polygon is (-dy/el, dx/el)
                inx, iny = (-dy / el) * par_w, (dx / el) * par_w
                try:
                    v0 = obm.verts.new((x0, y0, z_par))
                    v1 = obm.verts.new((x1, y1, z_par))
                    v2 = obm.verts.new((x1 + inx, y1 + iny, z_par))
                    v3 = obm.verts.new((x0 + inx, y0 + iny, z_par))
                    obm.faces.new((v0, v1, v2, v3))
                except ValueError:
                    pass

        # Add realistic dark architectural mechanical penthouse / parapet on tall skyscrapers (NO neon rings!)
        if h >= 110.0 and dist_ljz < 1200.0:
            rbm = bms["roof_mech"]
            # Stepped inner mechanical core box centered at (cx, cy)
            mx = max(6.0, min(18.0, math.sqrt(abs(area2) * 0.5) * 0.45))
            mh = min(10.0, h * 0.05)
            res = bmesh.ops.create_cube(rbm, size=1.0)
            bmesh.ops.scale(rbm, vec=(mx, mx, mh), verts=res["verts"])
            bmesh.ops.translate(rbm, vec=(cx, cy, h + mh * 0.5), verts=res["verts"])

    make_mesh_obj("OSM_Highrises_Cool",   bms["high_cool"], col, mat=mats["osm_high_cool"])
    make_mesh_obj("OSM_Highrises_Warm",   bms["high_warm"], col, mat=mats["osm_high_warm"])
    make_mesh_obj("OSM_Midrises_City",    bms["mid_city"],  col, mat=mats["osm_mid_city"])
    make_mesh_obj("OSM_Bund_Heritage",    bms["bund"],      col, mat=mats["osm_bund_heritage"])
    make_mesh_obj("OSM_RoofMechanical",   bms["roof_mech"], col, mat=mats["roof_mech"])
    make_mesh_obj("OSM_BuildingOutlines", bms["outlines"],  col, mat=mats["bldg_outline"])

    # --- Real OSM Illuminated Arterial & Citywide Road Network + Full-Radius Streetlamp Pearls & Subtle Red Traffic Dots! ---
    bm_maj = bmesh.new()
    bm_min = bmesh.new()
    bm_sl  = bmesh.new()
    bm_red = bmesh.new()
    for rd in osm_data["roads"]:
        if is_tunnel_road(rd):
            continue
        hw = rd["hw"]
        pts = rd["pts"]
        if len(pts) < 2:
            continue
        is_major = hw in ("motorway", "trunk", "primary", "secondary")
        width = 14.5 if hw in ("motorway", "trunk") else (11.5 if hw == "primary" else (9.0 if hw == "secondary" else 6.5))
        bm_r = bm_maj if is_major else bm_min
        z_r = 0.48 if is_major else 0.34
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            # Skip bridge/tunnel segments passing inside Huangpu River OR any Hero Tower / Central Green Park footprint
            mx, my = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
            if abs(mx) > 4000 or abs(my) > 3400:
                continue
            if seg_hits_road_exclusion(x0, y0, x1, y1, river_pts, river_pad=10.0):
                continue
            dx, dy = x1 - x0, y1 - y0
            L = math.hypot(dx, dy)
            if L < 1.0:
                continue
            nx, ny = (-dy / L) * (width * 0.5), (dx / L) * (width * 0.5)
            v0 = bm_r.verts.new((x0 - nx, y0 - ny, z_r))
            v1 = bm_r.verts.new((x0 + nx, y0 + ny, z_r))
            v2 = bm_r.verts.new((x1 + nx, y1 + ny, z_r))
            v3 = bm_r.verts.new((x1 - nx, y1 - ny, z_r))
            try:
                bm_r.faces.new((v0, v1, v2, v3))
            except ValueError:
                pass

            # Citywide pinpoint warm sodium streetlamp pearls across Lujiazui + Bund + Hongkou North Bund + Yangpu!
            dist_c = math.hypot(mx, my)
            if dist_c < 3400.0:
                spacing = (36.0 if is_major else 48.0) if dist_c < 1100.0 else (56.0 if is_major else 82.0)
                n_dots = max(1, int(L / spacing))
                ux, uy = dx / L, dy / L
                curb_off = width * 0.5 + 1.0
                cnx, cny = (-uy) * curb_off, ux * curb_off
                rad_d = 0.55 if is_major else 0.42
                for di in range(n_dots):
                    t = (di + 0.5) / float(n_dots)
                    px, py = x0 + dx * t, y0 + dy * t
                    for sgn in (-1.0, 1.0):
                        lx, ly = px + sgn * cnx, py + sgn * cny
                        try:
                            d0 = bm_sl.verts.new((lx - rad_d, ly - rad_d, 1.35))
                            d1 = bm_sl.verts.new((lx + rad_d, ly - rad_d, 1.35))
                            d2 = bm_sl.verts.new((lx + rad_d, ly + rad_d, 1.35))
                            d3 = bm_sl.verts.new((lx - rad_d, ly + rad_d, 1.35))
                            bm_sl.faces.new((d0, d1, d2, d3))
                        except ValueError:
                            pass
                # Sparse crimson traffic taillight pearls along major OSM avenues (authentic Shanghai night photo detail!)
                if is_major and L > 14.0:
                    n_red = max(1, int(L / 72.0))
                    lane_off = width * 0.22
                    lnx, lny = (-uy) * lane_off, ux * lane_off
                    rr = 0.46
                    for ri in range(n_red):
                        tr = (ri + 0.35) / float(n_red)
                        rx, ry = x0 + dx * tr + lnx, y0 + dy * tr + lny
                        try:
                            r0 = bm_red.verts.new((rx - rr, ry - rr, 1.10))
                            r1 = bm_red.verts.new((rx + rr, ry - rr, 1.10))
                            r2 = bm_red.verts.new((rx + rr, ry + rr, 1.10))
                            r3 = bm_red.verts.new((rx - rr, ry + rr, 1.10))
                            bm_red.faces.new((r0, r1, r2, r3))
                        except ValueError:
                            pass

    make_mesh_obj("OSM_Roads_MajorGlow",  bm_maj, col, mat=mats["road_major"])
    make_mesh_obj("OSM_Roads_MinorGlow",  bm_min, col, mat=mats["road_minor"])
    make_mesh_obj("OSM_RoadStreetlights", bm_sl,  col, mat=mats["road_lights"])
    make_mesh_obj("OSM_RoadTrafficRed",   bm_red, col, mat=mats["road_traffic_red"])
    print(f"Built {built_count} real OSM buildings + roof outlines + citywide OSM streetlamp & traffic pearls.")


# ---------------------------------------------------------------------------
# Hongkou North Bund (虹口北外滩) & Yangpu East Bund (杨浦东外滩) Iconic Landmarks
# Exact WGS-84 GPS: Sinar Mas Plaza (320m), Raffles City The Bund Twins (263m x 2),
# North Bund Star/Greenland Waterfront Skyline & Yangpu Bridge (208m Twin A-Frame Pylons)!
# ---------------------------------------------------------------------------
def build_hongkou_yangpu_landmarks(col, mats, beacon_mat, river_pts):
    # 1. 上海白玉兰广场 (Sinar Mas Plaza / Magnolia Plaza, 320m — Puxi/Hongkou #1 Supertall!)
    sx, sy = latlon_to_xy(31.2488, 121.4986)
    bm_sm = bmesh.new()
    # Graceful curved lotus-petal tapered body (66-floor oval-diamond profile, Z=0..308m)
    segs, nz = 24, 18
    rings = []
    for iz in range(nz + 1):
        fz = iz / nz
        z = fz * 308.0
        rx = 26.0 * (1.0 - 0.36 * (fz ** 1.15))
        ry = 18.5 * (1.0 - 0.32 * (fz ** 1.15))
        ring = []
        for k in range(segs):
            th = 2.0 * math.pi * k / segs
            # Slanted lotus-petal roofline on top
            z_cap = 320.0 - 16.0 * (0.5 + 0.5 * math.sin(th - 0.5))
            ring.append(bm_sm.verts.new((sx + rx * math.cos(th), sy + ry * math.sin(th), min(z, z_cap))))
        rings.append(ring)
    for iz in range(nz):
        for k in range(segs):
            kn = (k + 1) % segs
            bm_sm.faces.new((rings[iz][k], rings[iz][kn], rings[iz+1][kn], rings[iz+1][k]))
    bm_sm.faces.new(rings[-1])
    # Adjacent W Hotel curved wing (172m) & commercial podium
    for dx, dy, wx, wy, h in [(-46.0, -14.0, 32.0, 22.0, 172.0), (-18.0, -10.0, 96.0, 56.0, 26.0)]:
        res = bmesh.ops.create_cube(bm_sm, size=1.0)
        bmesh.ops.scale(bm_sm, vec=(wx, wy, h), verts=res["verts"])
        bmesh.ops.translate(bm_sm, vec=(sx + dx, sy + dy, h * 0.5), verts=res["verts"])
    make_mesh_obj("Landmark_SinarMasPlaza", bm_sm, col, mat=mats["osm_high_warm"], smooth=True)
    # Glowing Magnolia Crown Ribbon on top of Sinar Mas Plaza (Z=296..320m!)
    bm_smc = bmesh.new()
    for iz_pair in [(296.0, 316.0)]:
        rb, rt = [], []
        for k in range(segs):
            th = 2.0 * math.pi * k / segs
            z_cap = 320.0 - 15.0 * (0.5 + 0.5 * math.sin(th - 0.5))
            rb.append(bm_smc.verts.new((sx + 17.4 * math.cos(th), sy + 13.0 * math.sin(th), z_cap - 14.0)))
            rt.append(bm_smc.verts.new((sx + 16.8 * math.cos(th), sy + 12.6 * math.sin(th), z_cap + 1.0)))
        for k in range(segs):
            kn = (k + 1) % segs
            bm_smc.faces.new((rb[k], rb[kn], rt[kn], rt[k]))
    make_mesh_obj("Landmark_SinarMasCrownLED", bm_smc, col, mat=mats["op_deck_warm"], smooth=True)
    add_red_beacon(col, "SinarMas_Beacon", (sx, sy, 322.0), radius=1.3, mat=beacon_mat)

    # 2. 北外滩来福士双子塔 (Raffles City The Bund Twin Towers, 263m x 2 — "上海最高双子塔"!)
    rx0, ry0 = latlon_to_xy(31.2515, 121.5082)
    bm_rf = bmesh.new()
    for sgn in (-1.0, 1.0):
        tx, ty = rx0 + sgn * 42.0, ry0 + sgn * 8.0
        # Stepped sleek tapered 263m twin shafts
        for z0, z1, w, d in [(0.0, 165.0, 34.0, 28.0), (165.0, 232.0, 29.0, 24.0), (232.0, 263.0, 24.0, 20.0)]:
            res = bmesh.ops.create_cube(bm_rf, size=1.0)
            bmesh.ops.scale(bm_rf, vec=(w, d, z1 - z0), verts=res["verts"])
            bmesh.ops.translate(bm_rf, vec=(tx, ty, 0.5 * (z0 + z1)), verts=res["verts"])
        add_red_beacon(col, f"RafflesNB_Beacon_{int(sgn+1)}", (tx, ty, 265.0), radius=1.2, mat=beacon_mat)
    # Unified 5-story Raffles Mall Podium linking the twin towers
    res_p = bmesh.ops.create_cube(bm_rf, size=1.0)
    bmesh.ops.scale(bm_rf, vec=(124.0, 52.0, 28.0), verts=res_p["verts"])
    bmesh.ops.translate(bm_rf, vec=(rx0, ry0, 14.0), verts=res_p["verts"])
    make_mesh_obj("Landmark_NorthBundRaffles", bm_rf, col, mat=mats["osm_high_cool"], smooth=False)

    # 3. 虹口北外滩 & 杨浦东外滩滨江地标建筑群 (Star Harbour, Greenland North Bund, International Cruise Terminal, Yangpu Riverfront!)
    bm_nb = bmesh.new()
    nb_towers = [
        # (lat, lon, w, d, h) — Real North Bund & Yangpu Waterfront Skyline Clusters
        (31.2504, 121.5028, 36.0, 28.0, 195.0),  # 北外滩星外滩/国客中心塔楼
        (31.2528, 121.5142, 34.0, 28.0, 218.0),  # 北外滩航运中心东塔
        (31.2535, 121.5162, 30.0, 26.0, 186.0),  # 北外滩航运中心西塔
        (31.2546, 121.5228, 36.0, 28.0, 205.0),  # 虹口/杨浦交界绿地滨江塔
        (31.2554, 121.5262, 32.0, 26.0, 168.0),  # 东外滩渔人码头商务楼
        (31.2564, 121.5315, 34.0, 28.0, 178.0),  # 杨浦滨江国际中心
        (31.2578, 121.5368, 32.0, 26.0, 155.0),  # 杨浦东外滩滨江塔
        (31.2598, 121.5430, 36.0, 30.0, 182.0),  # 杨浦大桥北侧地标塔
        (31.2552, 121.5050, 30.0, 26.0, 148.0),  # 虹口提篮桥高层
        (31.2566, 121.5120, 32.0, 26.0, 162.0),  # 虹口东长治路高层
        (31.2582, 121.5205, 34.0, 26.0, 152.0),  # 杨树浦路商办集群
        (31.2595, 121.5290, 32.0, 28.0, 144.0),  # 杨浦东外滩中高层
    ]
    for lat, lon, w, d, h in nb_towers:
        px, py = latlon_to_xy(lat, lon)
        if is_in_huangpu_river(px, py, river_pts, pad=12.0):
            continue
        res = bmesh.ops.create_cube(bm_nb, size=1.0)
        bmesh.ops.scale(bm_nb, vec=(w, d, h), verts=res["verts"])
        bmesh.ops.translate(bm_nb, vec=(px, py, h * 0.5), verts=res["verts"])
    make_mesh_obj("Landmark_HongkouYangpuSkyline", bm_nb, col, mat=mats["osm_high_warm"], smooth=False)

    # 4. 杨浦大桥 (Yangpu Bridge, 208m Twin Inverted-Y Diamond Cable-Stayed Pylons spanning Huangpu River!)
    bx, by = latlon_to_xy(31.2570, 121.5385)
    bridge_ang = math.radians(114.0)  # Perpendicular across the NE Huangpu River channel!
    ca, sa = math.cos(bridge_ang), math.sin(bridge_ang)
    bm_br = bmesh.new()
    bm_br_glow = bmesh.new()

    def add_br_bar(bm_t, p0, p1, r=1.8):
        v0, v1 = Vector(p0), Vector(p1)
        d = v1 - v0
        if d.length < 0.2:
            return
        z_ax = d.normalized()
        up = Vector((0, 0, 1)) if abs(z_ax.z) < 0.95 else Vector((1, 0, 0))
        x_ax = up.cross(z_ax).normalized() * r
        y_ax = z_ax.cross(x_ax).normalized() * r
        c0 = [bm_t.verts.new(v0 + x_ax), bm_t.verts.new(v0 + y_ax), bm_t.verts.new(v0 - x_ax), bm_t.verts.new(v0 - y_ax)]
        c1 = [bm_t.verts.new(v1 + x_ax), bm_t.verts.new(v1 + y_ax), bm_t.verts.new(v1 - x_ax), bm_t.verts.new(v1 - y_ax)]
        for k in range(4):
            kn = (k + 1) % 4
            bm_t.faces.new((c0[k], c0[kn], c1[kn], c1[k]))

    def bpt(u, v, z):
        # Local u along bridge span, v across bridge width
        return (bx + u * ca - v * sa, by + u * sa + v * ca, z)

    # Bridge road deck (span = 1160m, width = 30m, clearance = 48m above Huangpu River!)
    deck_pts = [bpt(-580, -15, 48), bpt(580, -15, 48), bpt(580, 15, 48), bpt(-580, 15, 48)]
    deck_bot = [bpt(-580, -15, 44), bpt(580, -15, 44), bpt(580, 15, 44), bpt(-580, 15, 44)]
    vt = [bm_br.verts.new(p) for p in deck_pts]
    vb = [bm_br.verts.new(p) for p in deck_bot]
    bm_br.faces.new(vt)
    for k in range(4):
        kn = (k + 1) % 4
        bm_br.faces.new((vb[k], vb[kn], vt[kn], vt[k]))
    # Warm golden deck roadway edge light strips
    add_br_bar(bm_br_glow, bpt(-580, -15.5, 49.0), bpt(580, -15.5, 49.0), r=1.1)
    add_br_bar(bm_br_glow, bpt(-580,  15.5, 49.0), bpt(580,  15.5, 49.0), r=1.1)

    # Twin 208m Inverted-Y Diamond Pylons at u = -300m (Yangpu North Bank) & +300m (Pudong South Bank) + Stay Cables!
    for pu in (-300.0, 300.0):
        # Lower legs flaring out from deck (Z=0..52m) -> inward diamond waist (Z=52..165m) -> upper needle spire (165..208m)
        for sv in (-1.0, 1.0):
            add_br_bar(bm_br, bpt(pu, sv * 22.0, 0.0),   bpt(pu, sv * 17.0, 52.0),  r=3.6)
            add_br_bar(bm_br, bpt(pu, sv * 17.0, 52.0),  bpt(pu, sv * 2.5,  168.0), r=3.2)
            add_br_bar(bm_br, bpt(pu, sv * 2.5,  168.0), bpt(pu, 0.0,       208.0), r=2.6)
            # Illuminated golden-amber pylon contour strips
            add_br_bar(bm_br_glow, bpt(pu, sv * 17.5, 52.0), bpt(pu, 0.0, 208.0), r=1.2)
        add_br_bar(bm_br, bpt(pu, -17.0, 44.0), bpt(pu, 17.0, 44.0), r=3.0)
        add_br_bar(bm_br, bpt(pu, -9.0, 128.0), bpt(pu,  9.0, 128.0), r=2.4)
        # Fan of glowing stay cables radiating to both sides of the bridge deck!
        for ci in range(1, 10):
            du = ci * 28.0
            cz = 148.0 + ci * 6.0
            for side_u in (-1.0, 1.0):
                for sv in (-1.0, 1.0):
                    add_br_bar(bm_br_glow, bpt(pu, sv * 2.0, cz), bpt(pu + side_u * du, sv * 14.5, 48.5), r=0.55)
        add_red_beacon(col, f"YangpuBridge_Beacon_{int(pu+400)}", bpt(pu, 0.0, 211.0), radius=1.5, mat=beacon_mat)

    make_mesh_obj("Landmark_YangpuBridge", bm_br, col, mat=mats["op_concrete"], smooth=False)
    make_mesh_obj("Landmark_YangpuBridgeLights", bm_br_glow, col, mat=mats["waterfront_glow"], smooth=False)


# ---------------------------------------------------------------------------
# South Bund / Nanpu Bridge (南浦大桥 150m + 盘龙螺旋引桥) & West Puxi Iconic Skyline
# (外滩中心 198m 金色莲花顶 / 上海世茂国际广场 333m 双尖塔 / 上海明天广场 285m!)
# ---------------------------------------------------------------------------
def build_south_west_landmarks(col, mats, beacon_mat, river_pts):
    def add_bar(bm_t, p0, p1, r=1.8):
        v0, v1 = Vector(p0), Vector(p1)
        d = v1 - v0
        if d.length < 0.2:
            return
        z_ax = d.normalized()
        up = Vector((0, 0, 1)) if abs(z_ax.z) < 0.95 else Vector((1, 0, 0))
        x_ax = up.cross(z_ax).normalized() * r
        y_ax = z_ax.cross(x_ax).normalized() * r
        c0 = [bm_t.verts.new(v0 + x_ax), bm_t.verts.new(v0 + y_ax), bm_t.verts.new(v0 - x_ax), bm_t.verts.new(v0 - y_ax)]
        c1 = [bm_t.verts.new(v1 + x_ax), bm_t.verts.new(v1 + y_ax), bm_t.verts.new(v1 - x_ax), bm_t.verts.new(v1 - y_ax)]
        for k in range(4):
            kn = (k + 1) % 4
            bm_t.faces.new((c0[k], c0[kn], c1[kn], c1[k]))

    # 1. 南浦大桥 (Nanpu Bridge, 150m Twin H-Frame Cable-Stayed Pylons + Iconic 360-deg Spiral Approach Viaduct!)
    nx, ny = latlon_to_xy(31.2082, 121.5018)
    ang = math.radians(16.0)  # Spans West-East across the southern Huangpu River bend!
    ca, sa = math.cos(ang), math.sin(ang)
    bm_nb = bmesh.new()
    bm_nb_gl = bmesh.new()

    def npt(u, v, z):
        return (nx + u * ca - v * sa, ny + u * sa + v * ca, z)

    # Main suspension deck spanning 960m across southern Huangpu River (Z = 46m)
    dt = [bm_nb.verts.new(p) for p in [npt(-480, -16, 46), npt(480, -16, 46), npt(480, 16, 46), npt(-480, 16, 46)]]
    db = [bm_nb.verts.new(p) for p in [npt(-480, -16, 42), npt(480, -16, 42), npt(480, 16, 42), npt(-480, 16, 42)]]
    bm_nb.faces.new(dt)
    for k in range(4):
        kn = (k + 1) % 4
        bm_nb.faces.new((db[k], db[kn], dt[kn], dt[k]))
    add_bar(bm_nb_gl, npt(-480, -16.5, 47.0), npt(480, -16.5, 47.0), r=1.1)
    add_bar(bm_nb_gl, npt(-480,  16.5, 47.0), npt(480,  16.5, 47.0), r=1.1)

    # Twin 150m H-Frame Pylons + Golden Cable Fans
    for pu in (-250.0, 250.0):
        for sv in (-1.0, 1.0):
            add_bar(bm_nb, npt(pu, sv * 19.0, 0.0), npt(pu, sv * 15.5, 150.0), r=3.5)
            add_bar(bm_nb_gl, npt(pu, sv * 16.0, 46.0), npt(pu, sv * 15.5, 150.0), r=1.1)
        add_bar(bm_nb, npt(pu, -18.0, 42.0),  npt(pu, 18.0, 42.0),  r=3.0)
        add_bar(bm_nb, npt(pu, -16.5, 102.0), npt(pu, 16.5, 102.0), r=2.8)
        add_bar(bm_nb, npt(pu, -15.5, 144.0), npt(pu, 15.5, 144.0), r=2.6)
        for ci in range(1, 9):
            du = ci * 24.0
            cz = 96.0 + ci * 6.2
            for side_u in (-1.0, 1.0):
                for sv in (-1.0, 1.0):
                    add_bar(bm_nb_gl, npt(pu, sv * 15.5, cz), npt(pu + side_u * du, sv * 15.0, 46.5), r=0.52)
        add_red_beacon(col, f"NanpuBridge_Beacon_{int(pu+300)}", npt(pu, 0.0, 153.0), radius=1.4, mat=beacon_mat)

    # Iconic Puxi 360-deg Spiral Approach Ramp ("盘龙引桥" — 2 helical loops descending Z=44m -> 4m on West bank!)
    sp_cx, sp_cy, _ = npt(-540.0, -40.0, 0.0)
    prev_p = None
    for si in range(56):
        t = si / 55.0
        a_sp = t * math.pi * 3.2
        r_sp = 92.0 + t * 24.0
        z_sp = 44.0 * (1.0 - t) + 4.0
        cur_p = (sp_cx + r_sp * math.cos(a_sp), sp_cy + r_sp * math.sin(a_sp), z_sp)
        if prev_p is not None:
            add_bar(bm_nb, prev_p, cur_p, r=5.2)
            add_bar(bm_nb_gl, (prev_p[0], prev_p[1], prev_p[2] + 3.2), (cur_p[0], cur_p[1], cur_p[2] + 3.2), r=0.9)
        prev_p = cur_p

    make_mesh_obj("Landmark_NanpuBridge", bm_nb, col, mat=mats["op_concrete"], smooth=False)
    make_mesh_obj("Landmark_NanpuBridgeLights", bm_nb_gl, col, mat=mats["waterfront_glow"], smooth=False)

    # 2. West Puxi & People's Square Hero Supertalls (外滩中心 198m / 世茂国际广场 333m / 明天广场 285m / BFC 南外滩!)
    bm_west_cool = bmesh.new()
    bm_west_warm = bmesh.new()
    bm_west_crown = bmesh.new()

    # A. 外滩中心 (Bund Center, 198m — stepped tower + glowing golden lotus crown right behind Puxi Bund!)
    bcx, bcy = latlon_to_xy(31.2356, 121.4872)
    for w, d, z0, z1 in [(44.0, 44.0, 0.0, 138.0), (36.0, 36.0, 138.0, 174.0), (26.0, 26.0, 174.0, 190.0)]:
        res = bmesh.ops.create_cube(bm_west_warm, size=1.0)
        bmesh.ops.scale(bm_west_warm, vec=(w, d, z1 - z0), verts=res["verts"])
        bmesh.ops.translate(bm_west_warm, vec=(bcx, bcy, 0.5 * (z0 + z1)), verts=res["verts"])
    # Open golden lotus petals on top (Z=186..199m)
    for pi in range(8):
        pa = pi * math.pi / 4.0
        add_bar(bm_west_crown, (bcx + 8.0*math.cos(pa), bcy + 8.0*math.sin(pa), 188.0), (bcx + 15.0*math.cos(pa), bcy + 15.0*math.sin(pa), 199.0), r=1.5)
    add_red_beacon(col, "BundCenter_Beacon", (bcx, bcy, 201.0), radius=1.2, mat=beacon_mat)

    # B. 上海世茂国际广场 (Shimao International Plaza, 333.3m — Iconic Twin-Spire Supertall at People's Square!)
    smx, smy = latlon_to_xy(31.2345, 121.4748)
    for w, d, z0, z1 in [(56.0, 46.0, 0.0, 38.0), (42.0, 36.0, 38.0, 215.0), (34.0, 30.0, 215.0, 255.0)]:
        res = bmesh.ops.create_cube(bm_west_cool, size=1.0)
        bmesh.ops.scale(bm_west_cool, vec=(w, d, z1 - z0), verts=res["verts"])
        bmesh.ops.translate(bm_west_cool, vec=(smx, smy, 0.5 * (z0 + z1)), verts=res["verts"])
    # Twin signature 78m luminous spires rising to 333.3m!
    for sgn in (-1.0, 1.0):
        add_bar(bm_west_crown, (smx + sgn * 10.5, smy, 255.0), (smx + sgn * 10.5, smy, 333.3), r=1.6)
        add_red_beacon(col, f"Shimao_Beacon_{int(sgn+1)}", (smx + sgn * 10.5, smy, 335.0), radius=1.3, mat=beacon_mat)

    # C. 上海明天广场 (Tomorrow Square, 285m — Iconic Pointed Lotus Crown!)
    tmx, tmy = latlon_to_xy(31.2315, 121.4685)
    for w, d, z0, z1 in [(44.0, 44.0, 0.0, 175.0), (34.0, 34.0, 175.0, 245.0), (22.0, 22.0, 245.0, 268.0)]:
        res = bmesh.ops.create_cube(bm_west_cool, size=1.0)
        bmesh.ops.scale(bm_west_cool, vec=(w, d, z1 - z0), verts=res["verts"])
        bmesh.ops.translate(bm_west_cool, vec=(tmx, tmy, 0.5 * (z0 + z1)), verts=res["verts"])
    add_bar(bm_west_crown, (tmx, tmy, 266.0), (tmx, tmy, 285.0), r=3.5)
    add_red_beacon(col, "TomorrowSq_Beacon", (tmx, tmy, 287.0), radius=1.2, mat=beacon_mat)

    # D. 南外滩外滩金融中心 BFC & 陆家嘴南岸滨江高楼群 (fills southern riverbanks cleanly!)
    south_icons = [
        (31.2255, 121.4955, 42.0, 34.0, 180.0),  # BFC 外滩金融中心北塔
        (31.2242, 121.4952, 42.0, 34.0, 180.0),  # BFC 外滩金融中心南塔
        (31.2195, 121.4955, 36.0, 30.0, 148.0),  # 南外滩董家渡滨江塔1
        (31.2165, 121.4970, 38.0, 30.0, 165.0),  # 绿地外滩中心塔楼1
        (31.2145, 121.4975, 40.0, 32.0, 240.0),  # 绿地外滩中心主塔 240m!
        (31.2210, 121.5095, 34.0, 28.0, 158.0),  # 浦东南路/塘桥滨江高层
        (31.2155, 121.5120, 36.0, 30.0, 145.0),  # 陆家嘴南片区高层
    ]
    for lat, lon, w, d, h in south_icons:
        px, py = latlon_to_xy(lat, lon)
        if is_in_huangpu_river(px, py, river_pts, pad=12.0):
            continue
        res = bmesh.ops.create_cube(bm_west_warm, size=1.0)
        bmesh.ops.scale(bm_west_warm, vec=(w, d, h), verts=res["verts"])
        bmesh.ops.translate(bm_west_warm, vec=(px, py, h * 0.5), verts=res["verts"])

    make_mesh_obj("Landmark_WestPuxiCool", bm_west_cool, col, mat=mats["osm_high_cool"], smooth=False)
    make_mesh_obj("Landmark_WestSouthWarm", bm_west_warm, col, mat=mats["osm_high_warm"], smooth=False)
    make_mesh_obj("Landmark_WestCrownsLED", bm_west_crown, col, mat=mats["op_deck_warm"], smooth=False)


# ---------------------------------------------------------------------------
# Pudong South / Lujiazui Riverside (汤臣一品 / 中粮海景 / 世茂滨江花园 7栋)
# & Babai Ban / Weifang / Century Ave South CBD + Collision-Free Urban Infill!
# Eliminates the empty gray zones immediately South & Southeast of Shanghai Tower & Citigroup!
# ---------------------------------------------------------------------------
def build_pudong_south_and_infill(col, mats, beacon_mat, osm_data, river_pts):
    bm_cool  = bmesh.new()
    bm_warm  = bmesh.new()
    bm_mid   = bmesh.new()
    bm_crown = bmesh.new()

    def add_box(bm_t, x, y, w, d, h, z0=0.0, rot_deg=0.0):
        res = bmesh.ops.create_cube(bm_t, size=1.0)
        bmesh.ops.scale(bm_t, vec=(w, d, h), verts=res["verts"])
        if abs(rot_deg) > 0.1:
            bmesh.ops.rotate(bm_t, matrix=Matrix.Rotation(math.radians(rot_deg), 3, 'Z'), verts=res["verts"])
        bmesh.ops.translate(bm_t, vec=(x, y, z0 + h * 0.5), verts=res["verts"])

    hero_pts = []
    major_segs = collect_major_osm_road_segs(osm_data)

    # 1. 汤臣一品 (Tomson Riviera — 4 iconic champagne-gold stepped luxury towers right South of Citigroup!)
    tomson = [
        (31.2323, 121.5011, 28.0, 22.0, 153.0, -14.0),
        (31.2319, 121.5019, 28.0, 22.0, 153.0, -14.0),
        (31.2314, 121.5013, 26.0, 20.0, 146.0, -14.0),
        (31.2310, 121.5022, 26.0, 20.0, 146.0, -14.0),
    ]
    for lat, lon, w, d, h, rot in tomson:
        px, py = latlon_to_xy(lat, lon)
        pos = nudge_clear_of_roads(px, py, 0.5 * math.hypot(w, d), major_segs, river_pts, extra_margin=3.0)
        if pos is None:
            continue
        px, py = pos
        add_box(bm_warm, px, py, w, d, h - 8.0, 0.0, rot)
        add_box(bm_warm, px, py, w * 0.82, d * 0.82, 8.0, h - 8.0, rot)
        add_box(bm_crown, px, py, w * 0.86, d * 0.86, 2.6, h - 9.5, rot)
        hero_pts.append((px, py, 36.0))

    # 2. 中粮海景壹号 (One Park Shanghai) + 鹏利海景 + 财富海景花园 (Luxury Pudong Riverside Row!)
    riverside_lux = [
        (31.2304, 121.5016, 26.0, 20.0, 138.0, -14.0, "warm"),
        (31.2300, 121.5025, 26.0, 20.0, 135.0, -14.0, "warm"),
        (31.2295, 121.5034, 26.0, 20.0, 132.0, -14.0, "warm"),
        (31.2291, 121.5020, 28.0, 20.0, 128.0, -16.0, "cool"),
        (31.2286, 121.5030, 28.0, 20.0, 136.0, -16.0, "cool"),
        (31.2281, 121.5040, 28.0, 20.0, 124.0, -16.0, "warm"),
        (31.2275, 121.5027, 30.0, 22.0, 130.0, -16.0, "warm"),
        (31.2270, 121.5038, 30.0, 22.0, 122.0, -16.0, "cool"),
        # 仁恒滨江园 (Yanlord Garden high-rises)
        (31.2284, 121.5058, 30.0, 22.0, 118.0, -10.0, "warm"),
        (31.2276, 121.5066, 30.0, 22.0, 125.0, -10.0, "cool"),
        (31.2268, 121.5074, 30.0, 22.0, 114.0, -10.0, "warm"),
        (31.2260, 121.5064, 32.0, 22.0, 122.0, -10.0, "warm"),
    ]
    for lat, lon, w, d, h, rot, kind in riverside_lux:
        px, py = latlon_to_xy(lat, lon)
        pos = nudge_clear_of_roads(px, py, 0.5 * math.hypot(w, d), major_segs, river_pts, extra_margin=3.0)
        if pos is None:
            continue
        px, py = pos
        add_box(bm_warm if kind == "warm" else bm_cool, px, py, w, d, h, 0.0, rot)
        hero_pts.append((px, py, 34.0))

    # 3. 世茂滨江花园 (Shimao Riviera Garden — 7 iconic 49-55F 166-192m Pudong riverfront residential skyscrapers!)
    shimao_riv = [
        (31.2262, 121.5036, 30.0, 22.0, 178.0),
        (31.2254, 121.5042, 30.0, 22.0, 188.0),
        (31.2246, 121.5048, 30.0, 22.0, 192.0),
        (31.2238, 121.5054, 30.0, 22.0, 182.0),
        (31.2230, 121.5060, 30.0, 22.0, 176.0),
        (31.2248, 121.5068, 30.0, 22.0, 172.0),
        (31.2236, 121.5074, 30.0, 22.0, 168.0),
    ]
    for idx_s, (lat, lon, w, d, h) in enumerate(shimao_riv):
        px, py = latlon_to_xy(lat, lon)
        pos = nudge_clear_of_roads(px, py, 0.5 * math.hypot(w, d), major_segs, river_pts, extra_margin=3.0)
        if pos is None:
            continue
        px, py = pos
        add_box(bm_cool, px, py, w, d, h - 14.0, 0.0, -18.0)
        add_box(bm_cool, px, py, w * 0.72, d * 0.72, 14.0, h - 14.0, -18.0)
        add_box(bm_crown, px, py, w * 0.76, d * 0.76, 2.4, h - 15.0, -18.0)
        if idx_s in (1, 2, 4):
            add_red_beacon(col, f"ShimaoRiv_Beacon_{idx_s}", (px, py, h + 2.0), radius=1.0, mat=beacon_mat)
        hero_pts.append((px, py, 38.0))

    # 4. 陆家嘴南翼 / 八佰伴商圈 / 世纪大道南侧商务地标 (L+Mall, 中融碧玉蓝天 220m, 新梅联合双塔 156m, 华润时代广场 148m, 第一八佰伴!)
    babaiban_icons = [
        (31.2312, 121.5112, 44.0, 34.0, 178.0, 16.0, "cool"),  # 陆家嘴中心 L+Mall 办公塔
        (31.2305, 121.5136, 38.0, 32.0, 162.0, 16.0, "warm"),  # 华融大厦 / 商城路塔楼
        (31.2298, 121.5162, 42.0, 36.0, 220.0, 14.0, "cool"),  # 中融碧玉蓝天大厦 220m!
        (31.2286, 121.5150, 34.0, 28.0, 156.0, 12.0, "warm"),  # 新梅联合广场东塔
        (31.2282, 121.5162, 34.0, 28.0, 156.0, 12.0, "warm"),  # 新梅联合广场西塔
        (31.2268, 121.5165, 58.0, 48.0,  72.0,  8.0, "warm"),  # 第一八佰伴商厦主体
        (31.2262, 121.5194, 42.0, 34.0, 148.0,  8.0, "cool"),  # 华润时代广场 148m
        (31.2278, 121.5210, 36.0, 30.0, 162.0, 12.0, "warm"),  # 紫金山大酒店 162m
        (31.2294, 121.5200, 38.0, 30.0, 154.0, 14.0, "cool"),  # 生命人寿 / 世纪大道南塔
        (31.2248, 121.5145, 36.0, 28.0, 138.0,  8.0, "cool"),  # 浦东南路/潍坊路商务塔
        (31.2240, 121.5180, 36.0, 28.0, 144.0,  8.0, "warm"),  # 潍坊路高层商办
        (31.2225, 121.5125, 34.0, 28.0, 132.0,  6.0, "cool"),  # 浦东南路高层塔
    ]
    for lat, lon, w, d, h, rot, kind in babaiban_icons:
        px, py = latlon_to_xy(lat, lon)
        pos = nudge_clear_of_roads(px, py, 0.5 * math.hypot(w, d), major_segs, river_pts, extra_margin=3.0)
        if pos is None:
            continue
        px, py = pos
        add_box(bm_warm if kind == "warm" else bm_cool, px, py, w, d, h, 0.0, rot)
        if h >= 145.0:
            add_box(bm_crown, px, py, w * 0.85, d * 0.85, 2.2, h - 3.0, rot)
        hero_pts.append((px, py, 44.0))

    # 5. Smart Collision-Free Spatial Urban Infill across Pudong South & Southeast (X: -680..+1750, Y: -1720..-140)
    # Populates realistic Shanghai Pudong residential & commercial street-blocks ONLY where real OSM has missing voids!
    CELL = 40.0
    occ = set()

    def mark_occ(x, y, rad=20.0):
        gx0, gx1 = int((x - rad) // CELL), int((x + rad) // CELL)
        gy0, gy1 = int((y - rad) // CELL), int((y + rad) // CELL)
        for gx in range(gx0, gx1 + 1):
            for gy in range(gy0, gy1 + 1):
                occ.add((gx, gy))

    for b in osm_data["buildings"]:
        cx, cy = b["cx"], b["cy"]
        if -820 <= cx <= 1900 and -1850 <= cy <= 0:
            mark_occ(cx, cy, 22.0)
    for hx, hy, hr in hero_pts:
        mark_occ(hx, hy, hr * 0.72)
    # Protect ENTIRE major OSM road segments (densely interpolated every 14m, not just vertices!)
    for x0, y0, x1, y1, hw in major_segs:
        if max(x0, x1) < -860 or min(x0, x1) > 1940 or max(y0, y1) < -1890 or min(y0, y1) > 40:
            continue
        L_seg = math.hypot(x1 - x0, y1 - y0)
        steps = max(2, int(math.ceil(L_seg / 14.0)))
        for si in range(steps + 1):
            t = si / float(steps)
            mark_occ(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, hw + 14.0)

    # Precompute Pudong East Riverbank X threshold for each Y so infill NEVER crosses onto Puxi or river!
    def east_bank_x(y_val):
        best_x = -650.0
        best_dy = 1e9
        for rx, ry, hw in river_pts:
            dy = abs(ry - y_val)
            if dy < best_dy:
                best_dy = dy
                best_x = rx + hw + 28.0
        return best_x

    rng = random.Random(202611)
    infill_count = 0
    for gx in range(int(-680 // CELL), int(1720 // CELL) + 1):
        for gy in range(int(-1720 // CELL), int(-140 // CELL) + 1):
            # Leave realistic Pudong 200m urban boulevard corridors every 5th grid line
            if (gx % 5 == 0) or (gy % 5 == 0):
                continue
            if (gx, gy) in occ:
                continue
            cx = (gx + 0.5) * CELL + rng.uniform(-5.0, 5.0)
            cy = (gy + 0.5) * CELL + rng.uniform(-5.0, 5.0)
            if cx < east_bank_x(cy):
                continue
            if is_in_huangpu_river(cx, cy, river_pts, pad=22.0):
                continue
            if not is_clear_of_major_roads(cx, cy, 24.0, major_segs, extra_margin=4.0):
                continue
            # Distance from Lujiazui core controls architectural height profile (tall commercial near CBD -> mid/high residential South)
            d_core = math.hypot(cx - 120.0, cy + 280.0)
            rot = rng.choice([-12.0, -6.0, 0.0, 6.0, 14.0])
            roll = rng.random()
            if d_core < 920.0 and roll < 0.44:
                # Sleek Pudong high-rise tower + 3-4F podium
                w = rng.uniform(22.0, 31.0)
                d = rng.uniform(18.0, 26.0)
                h = rng.uniform(74.0, 142.0)
                add_box(bm_warm if (gx + gy) % 2 == 0 else bm_cool, cx, cy, w, d, h, 0.0, rot)
                add_box(bm_mid, cx, cy, w + 7.0, d + 7.0, rng.uniform(12.0, 18.0), 0.0, rot)
            elif roll < 0.74:
                # Classic Shanghai 18-30F residential high-rise slab tower
                w = rng.uniform(24.0, 34.0)
                d = rng.uniform(14.0, 19.0)
                h = rng.uniform(50.0, 96.0)
                add_box(bm_mid, cx, cy, w, d, h, 0.0, rot)
            else:
                # Paired Shanghai 6-12F courtyard residential blocks
                w = rng.uniform(24.0, 32.0)
                d = rng.uniform(11.0, 15.0)
                h = rng.uniform(22.0, 44.0)
                add_box(bm_mid, cx, cy - 8.5, w, d, h, 0.0, rot)
                add_box(bm_mid, cx, cy + 8.5, w * 0.92, d, h * rng.uniform(0.85, 1.1), 0.0, rot)
            infill_count += 1

    make_mesh_obj("Landmark_PudongSouthCool",   bm_cool,  col, mat=mats["osm_high_cool"], smooth=False)
    make_mesh_obj("Landmark_PudongSouthWarm",   bm_warm,  col, mat=mats["osm_high_warm"], smooth=False)
    make_mesh_obj("Landmark_PudongSouthMid",    bm_mid,   col, mat=mats["osm_mid_city"],  smooth=False)
    make_mesh_obj("Landmark_PudongSouthCrowns", bm_crown, col, mat=mats["op_deck_warm"],  smooth=False)
    print(f"Built Pudong South/Riverside hero landmarks (Tomson Riviera, Shimao Riviera 7x, Babai Ban CBD) + {infill_count} collision-free urban infill blocks!")


# ---------------------------------------------------------------------------
# Lujiazui & Bund Core Flagship Avenues, Raised Granite Curbs & Lane Markings
# Built DIRECTLY from REAL WGS-84 OSM motorway|trunk|primary|secondary polylines
# inside core Lujiazui & Bund (hypot < 1650m) — ZERO building/park/river clipping!
# ---------------------------------------------------------------------------
def build_core_boulevards_and_markings(col, mats, osm_data, river_pts):
    bm_road = bmesh.new()
    bm_curb = bmesh.new()
    bm_mark = bmesh.new()

    def add_ribbon(bm_t, p0, p1, width, z):
        x0, y0 = p0
        x1, y1 = p1
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        if L < 1.0:
            return
        nx, ny = (-dy / L) * (width * 0.5), (dx / L) * (width * 0.5)
        try:
            v0 = bm_t.verts.new((x0 - nx, y0 - ny, z))
            v1 = bm_t.verts.new((x0 + nx, y0 + ny, z))
            v2 = bm_t.verts.new((x1 + nx, y1 + ny, z))
            v3 = bm_t.verts.new((x1 - nx, y1 - ny, z))
            bm_t.faces.new((v0, v1, v2, v3))
        except ValueError:
            pass

    def add_curb_prism(bm_t, p0, p1, width, z0, z1):
        """Raised 3D granite curb/sidewalk slab flanking each side of a core boulevard."""
        x0, y0 = p0
        x1, y1 = p1
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        if L < 1.0:
            return
        nx, ny = (-dy / L) * (width * 0.5), (dx / L) * (width * 0.5)
        try:
            b0 = bm_t.verts.new((x0 - nx, y0 - ny, z0))
            b1 = bm_t.verts.new((x0 + nx, y0 + ny, z0))
            b2 = bm_t.verts.new((x1 + nx, y1 + ny, z0))
            b3 = bm_t.verts.new((x1 - nx, y1 - ny, z0))
            t0 = bm_t.verts.new((x0 - nx, y0 - ny, z1))
            t1 = bm_t.verts.new((x0 + nx, y0 + ny, z1))
            t2 = bm_t.verts.new((x1 + nx, y1 + ny, z1))
            t3 = bm_t.verts.new((x1 - nx, y1 - ny, z1))
            bm_t.faces.new((t0, t1, t2, t3))
            bm_t.faces.new((b0, b1, t1, t0))
            bm_t.faces.new((b1, b2, t2, t1))
            bm_t.faces.new((b2, b3, t3, t2))
            bm_t.faces.new((b3, b0, t0, t3))
        except ValueError:
            pass

    seg_count = 0
    for rd in osm_data.get("roads", []):
        hw = rd.get("hw", "")
        if hw not in ("motorway", "trunk", "primary", "secondary"):
            continue
        if is_tunnel_road(rd):
            continue
        pts = rd.get("pts", [])
        if len(pts) < 2:
            continue
        name = (rd.get("name") or "").strip()
        if "世纪大道" in name:
            width = 24.0
        elif hw in ("motorway", "trunk"):
            width = 22.0
        elif hw == "primary":
            width = 18.5
        elif any(k in name for k in ("陆家嘴环路", "中山东", "中山南", "银城")):
            width = 17.0
        else:
            width = 14.5

        for i in range(len(pts) - 1):
            p0 = (pts[i][0], pts[i][1])
            p1 = (pts[i + 1][0], pts[i + 1][1])
            mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
            if math.hypot(mx, my) >= 1650.0:
                continue
            dx, dy = p1[0] - p0[0], p1[1] - p0[1]
            L = math.hypot(dx, dy)
            if L < 2.0:
                continue
            if seg_hits_road_exclusion(p0[0], p0[1], p1[0], p1[1], river_pts, river_pad=10.0):
                continue

            # 1. Crisp 14.5m-24m asphalt road deck at Z = 0.62m
            add_ribbon(bm_road, p0, p1, width, 0.62)
            seg_count += 1

            ux, uy = dx / L, dy / L
            nx, ny = -uy, ux

            # 2. Raised granite sidewalks / curbs along both edges (Z = 0.44m -> 0.84m)
            curb_w = 2.4
            curb_off = width * 0.5 + curb_w * 0.5
            for sgn in (-1.0, 1.0):
                c0 = (p0[0] + nx * sgn * curb_off, p0[1] + ny * sgn * curb_off)
                c1 = (p1[0] + nx * sgn * curb_off, p1[1] + ny * sgn * curb_off)
                add_curb_prism(bm_curb, c0, c1, curb_w, 0.44, 0.84)

            # 3. Crisp white shoulder lines & dashed lane markings at Z = 0.74m
            if L < 6.0:
                continue
            for sgn in (-1.0, 1.0):
                off = sgn * (width * 0.44)
                add_ribbon(
                    bm_mark,
                    (p0[0] + nx * off, p0[1] + ny * off),
                    (p1[0] + nx * off, p1[1] + ny * off),
                    0.46,
                    0.74,
                )
            n_dash = max(1, int(L / 18.0))
            for di in range(n_dash):
                t0 = (di + 0.16) / float(n_dash)
                t1 = (di + 0.60) / float(n_dash)
                a = (p0[0] + dx * t0, p0[1] + dy * t0)
                b = (p0[0] + dx * t1, p0[1] + dy * t1)
                add_ribbon(bm_mark, a, b, 0.56, 0.74)
                if width >= 18.0:
                    for sgn in (-1.0, 1.0):
                        lo = sgn * (width * 0.22)
                        add_ribbon(bm_mark, (a[0] + nx * lo, a[1] + ny * lo), (b[0] + nx * lo, b[1] + ny * lo), 0.36, 0.74)
            if L > 48.0:
                for t_cw in (0.07, 0.93):
                    cx, cy = p0[0] + dx * t_cw, p0[1] + dy * t_cw
                    n_st = max(4, int(width / 3.2))
                    for si in range(n_st):
                        off = -width * 0.38 + (si / max(1, n_st - 1)) * (width * 0.76)
                        c0 = (cx + nx * off - ux * 2.1, cy + ny * off - uy * 2.1)
                        c1 = (cx + nx * off + ux * 2.1, cy + ny * off + uy * 2.1)
                        add_ribbon(bm_mark, c0, c1, 1.15, 0.76)

    make_mesh_obj("Core_LujiazuiBoulevards", bm_road, col, mat=mats["road_major"], smooth=False)
    make_mesh_obj("Core_RoadCurbs",          bm_curb, col, mat=mats["road_curb"],  smooth=False)
    make_mesh_obj("Core_RoadMarkings",       bm_mark, col, mat=mats["op_concrete"], smooth=False)
    print(f"Built real WGS-84 OSM Core Boulevards ({seg_count} segments), raised granite curbs & lane markings (0 hero/river clips)!")


# ---------------------------------------------------------------------------
# Rich Riverside Viewing Promenades on BOTH Huangpu Riverbanks (Y = -1600m..+2200m)
#   1. Env_WaterfrontPromenades : Stepped granite + timber terraced decks (18m-26m, Z=1.6m) & waterside viewing balconies
#   2. Env_WaterfrontPavilions  : Pudong Binjiang curved viewing pavilions & ferry canopies,
#                                 Hongkou North Bund viewing skywalk + 3 iconic silver "Little Giant Egg" waterdrop domes,
#                                 Puxi Bund cantilevered belvederes & Bund Weather Signal Tower (外滩信号塔)!
#   3. Env_WaterfrontRails      : Sleek riverside balustrade posts & warm-lit twin-globe lamp-post colonnade every 28m!
# ---------------------------------------------------------------------------
def build_waterfront_promenades(col, mats, river_pts):
    bm_prom = bmesh.new()
    bm_pav  = bmesh.new()
    bm_rail = bmesh.new()

    def add_box_local(bm_t, cx, cy, tx, ty, nx, ny, u0, u1, v0, v1, z0, z1):
        """Create an oriented 3D box in river-bank local coordinates: u along tangent, v along landward normal."""
        def wpt(u, v, z):
            return (cx + tx * u + nx * v, cy + ty * u + ny * v, z)
        vb = [bm_t.verts.new(wpt(u, v, z0)) for (u, v) in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
        vt = [bm_t.verts.new(wpt(u, v, z1)) for (u, v) in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
        try:
            bm_t.faces.new(vt)
            for k in range(4):
                kn = (k + 1) % 4
                bm_t.faces.new((vb[k], vb[kn], vt[kn], vt[k]))
        except ValueError:
            pass

    def add_ellipsoid(bm_t, cx, cy, cz, rx, ry, rz, yaw_rad=0.0, segs_u=22, segs_v=12):
        """Smooth architectural ellipsoidal dome (for Hongkou North Bund iconic Silver Waterdrop 'Little Giant Egg' domes!)."""
        res = bmesh.ops.create_uvsphere(bm_t, u_segments=segs_u, v_segments=segs_v, radius=1.0)
        verts = res["verts"]
        # Flatten bottom slightly so the silver waterdrop rests flush on its circular terrace plinth
        for v in verts:
            if v.co.z < -0.25:
                v.co.z = -0.25
        bmesh.ops.scale(bm_t, vec=(rx, ry, rz), verts=verts)
        if abs(yaw_rad) > 1e-4:
            bmesh.ops.rotate(bm_t, matrix=Matrix.Rotation(yaw_rad, 3, 'Z'), verts=verts)
        bmesh.ops.translate(bm_t, vec=(cx, cy, cz), verts=verts)

    def add_curved_pavilion(bm_t, cx, cy, tx, ty, nx, ny, length_u=28.0, depth_v=12.0, height_z=7.8, base_z=1.6):
        """Curved glass-and-steel riverside viewing pavilion with sweeping arched canopy roof & slender columns."""
        n_ribs = 7
        half_u = length_u * 0.5
        # Sleek raised floor plinth
        add_box_local(bm_t, cx, cy, tx, ty, nx, ny, -half_u, half_u, -2.0, depth_v, base_z, base_z + 0.55)
        # Support columns along landward & riverside edges
        for ri in range(n_ribs):
            u = -half_u + (ri / float(n_ribs - 1)) * length_u
            for v_col in (0.6, depth_v - 1.2):
                add_box_local(bm_t, cx, cy, tx, ty, nx, ny, u - 0.35, u + 0.35, v_col - 0.35, v_col + 0.35, base_z + 0.5, base_z + height_z - 0.4)
        # Sweeping wave/arched roof shell overhanging slightly toward the Huangpu River
        n_arc = 10
        prev_ring = None
        for ri in range(n_ribs):
            u = -half_u - 2.0 + (ri / float(n_ribs - 1)) * (length_u + 4.0)
            wave_dz = 1.15 * math.sin((ri / float(n_ribs - 1)) * math.pi)
            ring_top = []
            ring_bot = []
            for ai in range(n_arc + 1):
                f = ai / float(n_arc)
                v = -3.8 + f * (depth_v + 5.6)
                arch_dz = 1.6 * math.sin(f * math.pi)
                z_top = base_z + height_z + wave_dz + arch_dz
                z_bot = z_top - 0.65
                wx = cx + tx * u + nx * v
                wy = cy + ty * u + ny * v
                ring_top.append(bm_t.verts.new((wx, wy, z_top)))
                ring_bot.append(bm_t.verts.new((wx, wy, z_bot)))
            if prev_ring is not None:
                pt_prev, pb_prev = prev_ring
                for ai in range(n_arc):
                    try:
                        bm_t.faces.new((pt_prev[ai], pt_prev[ai + 1], ring_top[ai + 1], ring_top[ai]))
                        bm_t.faces.new((pb_prev[ai + 1], pb_prev[ai], ring_bot[ai], ring_bot[ai + 1]))
                    except ValueError:
                        pass
                # Front & back fascia edge closure
                try:
                    bm_t.faces.new((pb_prev[0], pt_prev[0], ring_top[0], ring_bot[0]))
                    bm_t.faces.new((pt_prev[-1], pb_prev[-1], ring_bot[-1], ring_top[-1]))
                except ValueError:
                    pass
            prev_ring = (ring_top, ring_bot)

    def add_cantilever_balcony(bm_t, cx, cy, tx, ty, nx, ny, radius_u=14.0, jut_v=8.5, base_z=1.6):
        """Semi-circular cantilevered waterside viewing balcony (亲水挑台) jutting toward the Huangpu River."""
        segs = 12
        top_v = []
        bot_v = []
        for k in range(segs + 1):
            ang = -math.pi * 0.5 + math.pi * (k / float(segs))
            u = radius_u * math.sin(ang)
            v = 3.5 - (jut_v + 3.5) * math.cos(ang)  # negative v projects over riverfront quay
            wx, wy = cx + tx * u + nx * v, cy + ty * u + ny * v
            top_v.append(bm_t.verts.new((wx, wy, base_z + 0.12)))
            bot_v.append(bm_t.verts.new((wx, wy, 0.0)))
        try:
            bm_t.faces.new(top_v)
            for k in range(segs):
                bm_t.faces.new((bot_v[k], bot_v[k + 1], top_v[k + 1], top_v[k]))
        except ValueError:
            pass

    def add_lamp_post(bm_t, lx, ly, nx, ny, base_z=1.65):
        """Classic Shanghai Bund / Binjiang twin-globe warm-lit promenade lamp-post (height 6.5m)."""
        # Tapered post shaft
        add_cylinder_bm(bm_t, (lx, ly, base_z), (lx, ly, base_z + 6.0), 0.24, 0.14, 8)
        # Cross-arm bracket perpendicular to bank
        p_a = (lx - nx * 1.15, ly - ny * 1.15, base_z + 5.75)
        p_b = (lx + nx * 1.15, ly + ny * 1.15, base_z + 5.75)
        add_cylinder_bm(bm_t, p_a, p_b, 0.09, 0.09, 6)
        # Twin luminous globes
        for gx, gy, gz in ((p_a[0], p_a[1], base_z + 6.10), (p_b[0], p_b[1], base_z + 6.10)):
            res = bmesh.ops.create_icosphere(bm_t, subdivisions=1, radius=0.42)
            bmesh.ops.translate(bm_t, vec=(gx, gy, gz), verts=res["verts"])

    # Compute Puxi & Pudong riverbank polylines with unit tangents & landward normals
    n = len(river_pts)
    puxi_bank = []
    pudong_bank = []
    for i in range(n):
        rx, ry, hw = river_pts[i]
        p_prev = river_pts[max(0, i - 1)]
        p_next = river_pts[min(n - 1, i + 1)]
        tx, ty = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
        tl = math.hypot(tx, ty) or 1.0
        tx, ty = tx / tl, ty / tl
        nxl, nyl = -ty, tx   # Landward into Puxi / Hongkou North Bund
        nxr, nyr = ty, -tx   # Landward into Pudong Lujiazui / Binjiang
        puxi_bank.append((rx + nxl * hw, ry + nyl * hw, tx, ty, nxl, nyl, ry))
        pudong_bank.append((rx + nxr * hw, ry + nyr * hw, tx, ty, nxr, nyr, ry))

    # 1. Continuous Stepped Granite + Timber Terraced Promenades + Balustrade Rails & Lamp Colonnades on BOTH Banks
    for bank_name, bank_pts in (("pudong", pudong_bank), ("puxi", puxi_bank)):
        # Filter active stretch from Y = -1600m to Y = +2200m
        sub = [p for p in bank_pts if -1660.0 <= p[6] <= 2260.0]
        if len(sub) < 2:
            continue
        arc_accum = 0.0
        next_post_arc = 0.0
        next_lamp_arc = 14.0

        for i in range(len(sub) - 1):
            x0, y0, tx0, ty0, nx0, ny0, ry0 = sub[i]
            x1, y1, tx1, ty1, nx1, ny1, ry1 = sub[i + 1]
            seg_L = math.hypot(x1 - x0, y1 - y0)
            if seg_L < 0.5:
                continue
            mid_y = 0.5 * (ry0 + ry1)
            # Wider grand viewing promenade (24-26m) along core Bund / Lujiazui / North Bund; 19-21m toward ends
            if -350.0 <= mid_y <= 1950.0:
                w_outer = 25.0 if bank_name == "pudong" else 23.0
            else:
                w_outer = 19.5

            # Tier A: Lower waterside granite quay shelf (offset -2.4m..+3.8m, Z = 0.0 -> 1.15m)
            # Tier B: Main grand terraced viewing deck (offset +3.8m..+w_outer, Z = 0.0 -> 1.60m)
            # Tier C: Raised inner timber seating/viewing deck (offset +w_outer-7.5m..+w_outer-1.0m, Z = 1.60 -> 1.98m)
            tiers = [
                (-2.4,  3.8, 0.0, 1.15),
                ( 3.8,  w_outer, 0.0, 1.60),
                (w_outer - 7.5, w_outer - 1.0, 1.60, 1.98),
            ]
            for v_a, v_b, za, zb in tiers:
                p00 = (x0 + nx0 * v_a, y0 + ny0 * v_a)
                p01 = (x0 + nx0 * v_b, y0 + ny0 * v_b)
                p11 = (x1 + nx1 * v_b, y1 + ny1 * v_b)
                p10 = (x1 + nx1 * v_a, y1 + ny1 * v_a)
                try:
                    vt = [bm_prom.verts.new((p[0], p[1], zb)) for p in (p00, p01, p11, p10)]
                    bm_prom.faces.new(vt)
                    # Riverside & landward solid vertical risers (zero floating slabs!)
                    vb0 = bm_prom.verts.new((p00[0], p00[1], za))
                    vb3 = bm_prom.verts.new((p10[0], p10[1], za))
                    bm_prom.faces.new((vb0, vb3, vt[3], vt[0]))
                    vb1 = bm_prom.verts.new((p01[0], p01[1], za))
                    vb2 = bm_prom.verts.new((p11[0], p11[1], za))
                    bm_prom.faces.new((vb1, vt[1], vt[2], vb2))
                except ValueError:
                    pass

            # Continuous sleek riverside balustrade horizontal rails (top rail Z=2.65m, mid rail Z=2.18m at offset +1.6m)
            for z_rail, rad_r in ((2.65, 0.14), (2.18, 0.09)):
                r_p0 = (x0 + nx0 * 1.6, y0 + ny0 * 1.6, z_rail)
                r_p1 = (x1 + nx1 * 1.6, y1 + ny1 * 1.6, z_rail)
                add_cylinder_bm(bm_rail, r_p0, r_p1, rad_r, rad_r, 6)

            # Vertical balustrade stanchion posts every 14m + warm-lit lamp-post colonnade every 28m
            seg_end_arc = arc_accum + seg_L
            while next_post_arc <= seg_end_arc:
                f = (next_post_arc - arc_accum) / seg_L
                px = x0 + (x1 - x0) * f + (nx0 + (nx1 - nx0) * f) * 1.6
                py = y0 + (y1 - y0) * f + (ny0 + (ny1 - ny0) * f) * 1.6
                add_cylinder_bm(bm_rail, (px, py, 1.15), (px, py, 2.70), 0.11, 0.11, 6)
                next_post_arc += 14.0
            while next_lamp_arc <= seg_end_arc:
                f = (next_lamp_arc - arc_accum) / seg_L
                nx_i = nx0 + (nx1 - nx0) * f
                ny_i = ny0 + (ny1 - ny0) * f
                nl = math.hypot(nx_i, ny_i) or 1.0
                nx_i, ny_i = nx_i / nl, ny_i / nl
                lx = x0 + (x1 - x0) * f + nx_i * 5.2
                ly = y0 + (y1 - y0) * f + ny_i * 5.2
                add_lamp_post(bm_rail, lx, ly, nx_i, ny_i, base_z=1.60)
                next_lamp_arc += 28.0
            arc_accum = seg_end_arc

    # Helper to sample a bank frame closest to target river Y
    def sample_bank_at_y(bank_pts, target_y):
        best = min(bank_pts, key=lambda p: abs(p[6] - target_y))
        return best  # (bx, by, tx, ty, nx, ny, ry)

    # 2A. 浦东滨江观景长廊与亲水挑台 (6 curved glass-and-steel viewing pavilions, ferry canopies & pergola corridors!)
    pudong_pav_specs = [
        (-1120.0, 32.0, 12.5, 8.0),  # 世茂滨江亲水观景长廊
        ( -560.0, 28.0, 11.5, 7.6),  # 汤臣一品南滨江游艇渡口雨棚
        (  -70.0, 36.0, 13.0, 8.6),  # 花旗/震旦陆家嘴滨江主观景长廊
        (  320.0, 34.0, 12.5, 8.2),  # 滨江公园音乐喷泉亲水观景亭
        (  740.0, 38.0, 13.5, 8.8),  # 东方明珠滨江轮渡码头曲面穹顶
        ( 1280.0, 34.0, 12.0, 8.0),  # 陆家嘴北滨江对望北外滩观景长廊
    ]
    for ty_pos, plen, pdep, phgt in pudong_pav_specs:
        bx, by, tx, ty, nx, ny, _ = sample_bank_at_y(pudong_bank, ty_pos)
        add_curved_pavilion(bm_pav, bx, by, tx, ty, nx, ny, length_u=plen, depth_v=pdep, height_z=phgt, base_z=1.60)
        add_cantilever_balcony(bm_prom, bx, by, tx, ty, nx, ny, radius_u=plen * 0.55, jut_v=8.8, base_z=1.60)

    # 2B. 虹口北外滩观景走廊 & 标志性银色「小巨蛋」水滴穹顶观景亭 (3 iconic reflective silver ellipsoidal domes + elevated skywalk!)
    nb_egg_specs = [
        (1340.0, 17.0, 10.5, 6.2),  # 北外滩一号大「银色小巨蛋」水滴穹顶
        (1520.0, 13.5,  8.5, 5.0),  # 北外滩二号「银色水滴」观景穹顶
        (1710.0, 15.0,  9.5, 5.6),  # 北外滩三号「银色小巨蛋」面对陆家嘴三件套
    ]
    for ty_pos, rx, ry_d, rz in nb_egg_specs:
        bx, by, tx, ty, nx, ny, _ = sample_bank_at_y(puxi_bank, ty_pos)
        yaw = math.atan2(ty, tx)
        cx_e, cy_e = bx + nx * 11.5, by + ny * 11.5
        # Circular viewing plinth under each silver egg
        add_cylinder_bm(bm_prom, (cx_e, cy_e, 1.55), (cx_e, cy_e, 2.35), rx + 3.0, rx + 2.6, 20)
        add_ellipsoid(bm_pav, cx_e, cy_e, 2.35 + rz * 0.25, rx, ry_d, rz, yaw_rad=yaw, segs_u=24, segs_v=12)
        add_cantilever_balcony(bm_prom, bx, by, tx, ty, nx, ny, radius_u=16.0, jut_v=9.2, base_z=1.60)

    # Elevated sweeping Hongkou North Bund Viewing Skywalk Corridor (Y = 1280m..1820m, Z = 5.6m facing Lujiazui!)
    nb_walk_pts = [p for p in puxi_bank if 1260.0 <= p[6] <= 1840.0]
    for i in range(len(nb_walk_pts) - 1):
        x0, y0, tx0, ty0, nx0, ny0, _ = nb_walk_pts[i]
        x1, y1, tx1, ty1, nx1, ny1, _ = nb_walk_pts[i + 1]
        # Elevated glass-steel skywalk deck at offset +14m..+21m, Z = 5.4m..6.2m
        p00 = (x0 + nx0 * 14.0, y0 + ny0 * 14.0)
        p01 = (x0 + nx0 * 21.0, y0 + ny0 * 21.0)
        p11 = (x1 + nx1 * 21.0, y1 + ny1 * 21.0)
        p10 = (x1 + nx1 * 14.0, y1 + ny1 * 14.0)
        try:
            vt = [bm_pav.verts.new((p[0], p[1], 6.2)) for p in (p00, p01, p11, p10)]
            vb = [bm_pav.verts.new((p[0], p[1], 5.4)) for p in (p00, p01, p11, p10)]
            bm_pav.faces.new(vt)
            bm_pav.faces.new((vb[0], vb[3], vt[3], vt[0]))
            bm_pav.faces.new((vb[1], vt[1], vt[2], vb[2]))
        except ValueError:
            pass
        # Skywalk support piers every 2nd segment
        if i % 2 == 0:
            add_cylinder_bm(bm_pav, (x0 + nx0 * 17.5, y0 + ny0 * 17.5, 1.6), (x0 + nx0 * 17.5, y0 + ny0 * 17.5, 5.5), 0.75, 0.55, 10)
        # Sleek skywalk edge handrail
        add_cylinder_bm(bm_rail, (p00[0], p00[1], 7.25), (p10[0], p10[1], 7.25), 0.14, 0.14, 6)

    # 2C. 浦西外滩亲水平台挑台 & 外滩气象信号塔 (Bund Weather Signal Tower / Gutzlaff Signal Tower at Y ≈ 85m!)
    for ty_pos, plen in ((-460.0, 26.0), (140.0, 32.0), (470.0, 34.0), (820.0, 28.0)):
        bx, by, tx, ty, nx, ny, _ = sample_bank_at_y(puxi_bank, ty_pos)
        add_cantilever_balcony(bm_prom, bx, by, tx, ty, nx, ny, radius_u=plen * 0.52, jut_v=8.5, base_z=1.60)
        add_curved_pavilion(bm_pav, bx, by, tx, ty, nx, ny, length_u=plen, depth_v=11.0, height_z=7.2, base_z=1.60)

    # Iconic Bund Weather Signal Tower (外滩天文台 / 外滩信号塔, height 48m, near Yan'an East Rd & Zhongshan Rd E1!)
    sbx, sby, stx, sty, snx, sny, _ = sample_bank_at_y(puxi_bank, 85.0)
    st_x, st_y = sbx + snx * 13.0, sby + sny * 13.0
    # Stepped cylindrical tower shaft + cantilevered gallery + hemispherical dome cupola + tall weather signal mast & yardarms
    add_cylinder_bm(bm_pav, (st_x, st_y, 1.6),  (st_x, st_y,  7.5), 5.4, 4.8, 16)
    add_cylinder_bm(bm_pav, (st_x, st_y, 7.5),  (st_x, st_y, 22.0), 4.4, 3.6, 16)
    add_cylinder_bm(bm_pav, (st_x, st_y, 21.5), (st_x, st_y, 23.2), 5.8, 5.8, 16)  # Observation gallery cornice
    add_cylinder_bm(bm_pav, (st_x, st_y, 23.2), (st_x, st_y, 28.5), 3.4, 3.1, 16)
    add_ellipsoid(bm_pav, st_x, st_y, 29.2, 3.2, 3.2, 3.6, yaw_rad=0.0, segs_u=16, segs_v=10)
    add_cylinder_bm(bm_pav, (st_x, st_y, 32.0), (st_x, st_y, 48.5), 0.55, 0.18, 10)  # Signal mast spire
    # Iconic horizontal weather-signal cross yardarms on mast
    for z_arm, half_arm in ((38.5, 4.2), (43.5, 3.0)):
        add_cylinder_bm(
            bm_pav,
            (st_x - stx * half_arm, st_y - sty * half_arm, z_arm),
            (st_x + stx * half_arm, st_y + sty * half_arm, z_arm),
            0.18, 0.18, 6,
        )

    make_mesh_obj("Env_WaterfrontPromenades", bm_prom, col, mat=mats["promenade_deck"],   smooth=False)
    make_mesh_obj("Env_WaterfrontPavilions",  bm_pav,  col, mat=mats["pavilion_silver"],  smooth=True)
    make_mesh_obj("Env_WaterfrontRails",      bm_rail, col, mat=mats["waterfront_rails"], smooth=True)
    print("Built rich Huangpu Riverfront Viewing Promenades (Pudong Binjiang 6 pavilions, North Bund 3 Silver Egg domes + skywalk, Puxi Bund belvederes & Signal Tower, twin-globe lamp colonnades)!")


# ---------------------------------------------------------------------------
# Xuhui West Bund (徐汇滨江 / 西岸智塔双子塔 / 西岸传媒港 / 油罐艺术中心)
# + Lupu Bridge (卢浦大桥 550m 钢拱彩虹桥) + China Art Museum (中华艺术宫 东方之冠)!
# ---------------------------------------------------------------------------
def build_xuhui_westbund_and_lupu(col, mats, beacon_mat, river_pts):
    def add_bar(bm_t, p0, p1, r=1.8):
        v0, v1 = Vector(p0), Vector(p1)
        d = v1 - v0
        if d.length < 0.2:
            return
        z_ax = d.normalized()
        up = Vector((0, 0, 1)) if abs(z_ax.z) < 0.95 else Vector((1, 0, 0))
        x_ax = up.cross(z_ax).normalized() * r
        y_ax = z_ax.cross(x_ax).normalized() * r
        c0 = [bm_t.verts.new(v0 + x_ax), bm_t.verts.new(v0 + y_ax), bm_t.verts.new(v0 - x_ax), bm_t.verts.new(v0 - y_ax)]
        c1 = [bm_t.verts.new(v1 + x_ax), bm_t.verts.new(v1 + y_ax), bm_t.verts.new(v1 - x_ax), bm_t.verts.new(v1 - y_ax)]
        for k in range(4):
            kn = (k + 1) % 4
            bm_t.faces.new((c0[k], c0[kn], c1[kn], c1[k]))

    def add_box(bm_t, x, y, w, d, h, z0=0.0, rot_deg=0.0):
        res = bmesh.ops.create_cube(bm_t, size=1.0)
        bmesh.ops.scale(bm_t, vec=(w, d, h), verts=res["verts"])
        if abs(rot_deg) > 0.1:
            bmesh.ops.rotate(bm_t, matrix=Matrix.Rotation(math.radians(rot_deg), 3, 'Z'), verts=res["verts"])
        bmesh.ops.translate(bm_t, vec=(x, y, z0 + h * 0.5), verts=res["verts"])

    # 1. 卢浦大桥 (Lupu Bridge — iconic 550m sweeping steel rainbow arch spanning Huangpu River!)
    lx, ly = latlon_to_xy(31.1940, 121.4840)
    ang = math.radians(122.0)  # Spans NNW-SSE across the Expo/Xuhui Huangpu bend
    ca, sa = math.cos(ang), math.sin(ang)
    bm_lp = bmesh.new()
    bm_lp_gl = bmesh.new()

    def lpt(u, v, z):
        return (lx + u * ca - v * sa, ly + u * sa + v * ca, z)

    # Bridge deck (820m total span, Z=46m)
    dt = [bm_lp.verts.new(p) for p in [lpt(-410, -15, 46), lpt(410, -15, 46), lpt(410, 15, 46), lpt(-410, 15, 46)]]
    db = [bm_lp.verts.new(p) for p in [lpt(-410, -15, 42), lpt(410, -15, 42), lpt(410, 15, 42), lpt(-410, 15, 42)]]
    bm_lp.faces.new(dt)
    for k in range(4):
        kn = (k + 1) % 4
        bm_lp.faces.new((db[k], db[kn], dt[kn], dt[k]))
    add_bar(bm_lp_gl, lpt(-410, -15.5, 47.0), lpt(410, -15.5, 47.0), r=1.1)
    add_bar(bm_lp_gl, lpt(-410,  15.5, 47.0), lpt(410,  15.5, 47.0), r=1.1)

    # Twin signature 550m parabolic steel rainbow arches rising from Z=0 at u=±275m up to Z=148m at u=0!
    segs_a = 28
    for sv in (-1.0, 1.0):
        prev_a = None
        for i in range(segs_a + 1):
            t = -1.0 + 2.0 * i / segs_a  # -1..+1
            u = t * 275.0
            z = 148.0 * (1.0 - t * t) + 2.0
            v = sv * (22.0 - 9.0 * (1.0 - t * t))  # Arches lean inward gracefully toward crown!
            cur = lpt(u, v, z)
            if prev_a is not None:
                add_bar(bm_lp, prev_a, cur, r=3.2)
                add_bar(bm_lp_gl, (prev_a[0], prev_a[1], prev_a[2] + 1.8), (cur[0], cur[1], cur[2] + 1.8), r=1.1)
            # Vertical hanger cables dropping from arch to bridge deck
            if z > 52.0 and i % 2 == 0:
                add_bar(bm_lp, cur, lpt(u, sv * 14.5, 46.0), r=0.55)
            prev_a = cur
    add_red_beacon(col, "LupuBridge_Beacon", lpt(0.0, 0.0, 151.0), radius=1.5, mat=beacon_mat)
    make_mesh_obj("Landmark_LupuBridge", bm_lp, col, mat=mats["op_concrete"], smooth=False)
    make_mesh_obj("Landmark_LupuBridgeLights", bm_lp_gl, col, mat=mats["waterfront_glow"], smooth=False)

    # 2. 徐汇滨江 / 西岸粗略城市模型 (West Bund AI Tower 双子塔 235m + 西岸传媒港 + 西岸金融城 + 油罐艺术中心 5 白罐!)
    bm_xh_cool = bmesh.new()
    bm_xh_warm = bmesh.new()
    bm_xh_tank = bmesh.new()

    # A. 西岸智塔 (West Bund AI Tower Twin Towers, 235m x 2)
    ax, ay = latlon_to_xy(31.1745, 121.4545)
    for sgn in (-1.0, 1.0):
        tx, ty = ax + sgn * 48.0, ay + sgn * 18.0
        add_box(bm_xh_cool, tx, ty, 38.0, 32.0, 210.0, 0.0, 15.0)
        add_box(bm_xh_cool, tx, ty, 28.0, 24.0,  25.0, 210.0, 15.0)
        add_red_beacon(col, f"WestBundAI_Beacon_{int(sgn+1)}", (tx, ty, 237.0), radius=1.2, mat=beacon_mat)
    add_box(bm_xh_warm, ax, ay, 145.0, 56.0, 26.0, 0.0, 15.0)

    # B. 西岸传媒港 (West Bund Media Port: CCTV, Tencent, Alibaba, NetEase, Mango TV waterfront towers!) & 西岸金融城
    westbund_blocks = [
        (31.1778, 121.4562, 42.0, 34.0, 165.0, "cool"),  # 腾讯滨江大厦
        (31.1795, 121.4575, 44.0, 34.0, 148.0, "warm"),  # 传媒港中央塔
        (31.1818, 121.4590, 48.0, 36.0, 132.0, "cool"),  # 网易/湘芒果广场
        (31.1842, 121.4615, 46.0, 36.0, 158.0, "warm"),  # 西岸金融城南塔
        (31.1865, 121.4638, 44.0, 34.0, 185.0, "cool"),  # 西岸金融城主塔
        (31.1890, 121.4665, 42.0, 34.0, 142.0, "warm"),  # 西岸滨江商务塔
        (31.1912, 121.4695, 40.0, 32.0, 125.0, "cool"),  # 龙美术馆/绿地中心片区
        (31.1945, 121.4730, 44.0, 36.0, 138.0, "warm"),  # 徐汇滨江北段高层
        (31.1715, 121.4535, 40.0, 32.0, 140.0, "warm"),  # 西岸数智中心南翼
        (31.1685, 121.4525, 42.0, 32.0, 118.0, "cool"),  # 徐汇南滨江高层
        (31.1820, 121.4520, 46.0, 32.0, 112.0, "cool"),  # 龙耀路/云锦路办公群
        (31.1875, 121.4565, 44.0, 32.0, 126.0, "warm"),  # 龙华中路高层群
        (31.1920, 121.4620, 42.0, 34.0, 115.0, "cool"),  # 瑞宁路高层群
        (31.1975, 121.4775, 44.0, 34.0, 134.0, "warm"),  # 卢浦大桥西侧绿地海外滩
    ]
    for lat, lon, w, d, h, kind in westbund_blocks:
        px, py = latlon_to_xy(lat, lon)
        if is_in_huangpu_river(px, py, river_pts, pad=18.0):
            continue
        add_box(bm_xh_cool if kind == "cool" else bm_xh_warm, px, py, w, d, h, 0.0, 16.0)

    # C. 上海油罐艺术中心 (Tank Shanghai — 5 iconic white cylindrical aviation fuel tanks on the West Bund riverfront!)
    tkx, tky = latlon_to_xy(31.1768, 121.4588)
    for dx, dy, rad, th in [(0, 0, 22, 18), (48, 22, 20, 16), (-42, 34, 18, 15), (20, 62, 24, 19), (-26, -42, 19, 16)]:
        segs_t = 18
        rb = [bm_xh_tank.verts.new((tkx + dx + rad * math.cos(2*math.pi*k/segs_t), tky + dy + rad * math.sin(2*math.pi*k/segs_t), 0.0)) for k in range(segs_t)]
        rt = [bm_xh_tank.verts.new((tkx + dx + rad * math.cos(2*math.pi*k/segs_t), tky + dy + rad * math.sin(2*math.pi*k/segs_t), th)) for k in range(segs_t)]
        for k in range(segs_t):
            kn = (k + 1) % segs_t
            bm_xh_tank.faces.new((rb[k], rb[kn], rt[kn], rt[k]))
        bm_xh_tank.faces.new(rt)

    # D. 世博对岸 · 梅赛德斯-奔驰文化中心 (White flying-saucer arena dome) & 世博前滩高层轮廓
    mbx, mby = latlon_to_xy(31.1892, 121.4932)
    segs_m = 24
    rm0 = [bm_xh_tank.verts.new((mbx + 76 * math.cos(2*math.pi*k/segs_m), mby + 68 * math.sin(2*math.pi*k/segs_m), 18.0)) for k in range(segs_m)]
    rm1 = [bm_xh_tank.verts.new((mbx + 88 * math.cos(2*math.pi*k/segs_m), mby + 78 * math.sin(2*math.pi*k/segs_m), 30.0)) for k in range(segs_m)]
    rm2 = [bm_xh_tank.verts.new((mbx + 48 * math.cos(2*math.pi*k/segs_m), mby + 42 * math.sin(2*math.pi*k/segs_m), 42.0)) for k in range(segs_m)]
    for k in range(segs_m):
        kn = (k + 1) % segs_m
        bm_xh_tank.faces.new((rm0[k], rm0[kn], rm1[kn], rm1[k]))
        bm_xh_tank.faces.new((rm1[k], rm1[kn], rm2[kn], rm2[k]))
    bm_xh_tank.faces.new(rm2)

    # E. 中华艺术宫 (China Art Museum / 原世博中国馆 "东方之冠" — unmistakable crimson inverted stepped pyramid!)
    cmx, cmy = latlon_to_xy(31.1852, 121.4945)
    bm_cam = bmesh.new()
    # 4 massive corner core columns + inverted stepped dougong crown widening upward (Z=0..69m!)
    for sx in (-26.0, 26.0):
        for sy in (-26.0, 26.0):
            add_box(bm_cam, cmx + sx, cmy + sy, 16.0, 16.0, 34.0, 0.0, 0.0)
    for tier, (zw, z0, z1) in enumerate([(76.0, 32.0, 41.0), (96.0, 41.0, 50.0), (116.0, 50.0, 59.0), (138.0, 59.0, 69.0)]):
        add_box(bm_cam, cmx, cmy, zw, zw, z1 - z0, z0, 0.0)

    make_mesh_obj("Landmark_XuhuiWestBundCool", bm_xh_cool, col, mat=mats["osm_high_cool"], smooth=False)
    make_mesh_obj("Landmark_XuhuiWestBundWarm", bm_xh_warm, col, mat=mats["osm_high_warm"], smooth=False)
    make_mesh_obj("Landmark_XuhuiTanks",        bm_xh_tank, col, mat=mats["op_concrete"],   smooth=True)
    make_mesh_obj("Landmark_ChinaArtMuseum",    bm_cam,     col, mat=mats.get("op_ruby", mats["op_concrete"]), smooth=False)
    print("Built Xuhui West Bund (AI Tower Twins, Media Port, Tank Shanghai 5x), Lupu Bridge (550m arch) & Expo China Art Museum!")


# ---------------------------------------------------------------------------
# Pudong West & North Binjiang Real Waterfront Architecture & Continuous Park Belt:
#   1. Continuous 95m-135m Lujiazui & North Binjiang Riverside Park Belt (陆家嘴滨江公园 + 北滨江绿道)
#   2. Museum of Art Pudong / MAP (浦东美术馆, Jean Nouvel pale granite cuboid + sunset corridor bridge!)
#   3. Shanghai International Convention Center (上海国际会议中心 twin gleaming spheres!)
#   4. Harbour City / Lujiazui North Binjiang Financial Hub (陆家嘴滨江金融城 HLC + 文华东方 + 船厂1862 + 九庐/翡翠滨江 + 民生码头筒仓!)
# ---------------------------------------------------------------------------
def build_pudong_binjiang_and_harbour_city(col, mats, beacon_mat, river_pts):
    def add_box(bm_t, x, y, w, d, h, z0=0.0, rot_deg=0.0):
        res = bmesh.ops.create_cube(bm_t, size=1.0)
        bmesh.ops.scale(bm_t, vec=(w, d, h), verts=res["verts"])
        if abs(rot_deg) > 0.1:
            bmesh.ops.rotate(bm_t, matrix=Matrix.Rotation(math.radians(rot_deg), 3, 'Z'), verts=res["verts"])
        bmesh.ops.translate(bm_t, vec=(x, y, z0 + h * 0.5), verts=res["verts"])

    # 1. Continuous Landscaped Pudong Binjiang Riverside Park Belt with world-space UVs (fills BOTH red-box waterfront strips!)
    bm_park = bmesh.new()
    uv_p = bm_park.loops.layers.uv.new("UVMap")
    n = len(river_pts)
    p_inner, p_outer = [], []
    for i in range(n):
        rx, ry, hw = river_pts[i]
        if ry < -1450.0 or ry > 2450.0:
            continue
        p_prev = river_pts[max(0, i - 1)]
        p_next = river_pts[min(n - 1, i + 1)]
        tx, ty = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
        tl = math.hypot(tx, ty) or 1.0
        # Pudong bank outward normal (pointing East/South into Pudong land!)
        nx, ny = ty / tl, -tx / tl
        w_in = 22.0
        w_out = 138.0 if (-350.0 < ry < 650.0 or (rx > -350.0 and ry > 950.0)) else 86.0
        p_inner.append((rx + nx * (hw + w_in),  ry + ny * (hw + w_in)))
        p_outer.append((rx + nx * (hw + w_out), ry + ny * (hw + w_out)))

    for i in range(len(p_inner) - 1):
        a0, b0 = p_inner[i], p_outer[i]
        a1, b1 = p_inner[i + 1], p_outer[i + 1]
        if math.hypot(a1[0] - a0[0], a1[1] - a0[1]) > 420.0:
            continue
        try:
            v0 = bm_park.verts.new((a0[0], a0[1], 0.72))
            v1 = bm_park.verts.new((b0[0], b0[1], 0.72))
            v2 = bm_park.verts.new((b1[0], b1[1], 0.72))
            v3 = bm_park.verts.new((a1[0], a1[1], 0.72))
            f = bm_park.faces.new((v0, v1, v2, v3))
            for lp in f.loops:
                co = lp.vert.co
                lp[uv_p].uv = (co.x / 110.0, co.y / 110.0)
        except ValueError:
            pass
    make_mesh_obj("Env_BinjiangRiversidePark", bm_park, col, mat=mats["ground"], smooth=False)

    # 2. 浦东美术馆 (Museum of Art Pudong / MAP — Jean Nouvel pale granite cuboid + twin horizon mirror windows + sunset bridge!)
    mx, my = latlon_to_xy(31.2382, 121.4982)
    bm_map = bmesh.new()
    bm_map_gl = bmesh.new()
    add_box(bm_map, mx, my, 46.0, 92.0, 30.0, 0.0, -4.0)
    add_box(bm_map, mx - 46.0, my, 52.0, 12.0, 3.8, 7.5, -4.0)
    add_box(bm_map_gl, mx - 23.6, my - 20.0, 1.4, 34.0, 16.0, 8.0, -4.0)
    add_box(bm_map_gl, mx - 23.6, my + 20.0, 1.4, 34.0, 16.0, 8.0, -4.0)
    make_mesh_obj("Landmark_MuseumOfArtPudong", bm_map, col, mat=mats["op_concrete"], smooth=False)
    make_mesh_obj("MAP_GlassWindows", bm_map_gl, col, mat=mats["op_cyan"], smooth=False)

    # 3. 上海国际会议中心 (Shanghai International Convention Center — podium + 2 iconic gleaming glass celestial spheres!)
    ix, iy = latlon_to_xy(31.2414, 121.4994)
    bm_ic = bmesh.new()
    bm_ic_sp = bmesh.new()
    add_box(bm_ic, ix, iy, 64.0, 128.0, 26.0, 0.0, -14.0)
    for dx, dy, zc, rad in [(0.0, -24.0, 34.0, 21.0), (4.0, 28.0, 30.0, 15.0)]:
        res = bmesh.ops.create_uvsphere(bm_ic_sp, u_segments=20, v_segments=12, radius=rad)
        bmesh.ops.translate(bm_ic_sp, vec=(ix + dx, iy + dy, zc), verts=res["verts"])
    make_mesh_obj("Landmark_IntlConventionCenter", bm_ic, col, mat=mats["osm_high_warm"], smooth=False)
    make_mesh_obj("IntlConv_Spheres", bm_ic_sp, col, mat=mats["op_cyan"], smooth=True)

    # 4. 浦东北滨江 · 陆家嘴滨江金融城 (Harbour City HLC + 文华东方 + 船厂1862 + 九庐/翡翠滨江 + 民生码头8万吨筒仓!)
    bm_hc_cool = bmesh.new()
    bm_hc_warm = bmesh.new()
    bm_ship = bmesh.new()
    bm_silo = bmesh.new()

    harbour_towers = [
        (31.2448, 121.5038, 42.0, 32.0, 156.0,  16.0, "warm"),  # 浦东文华东方酒店
        (31.2454, 121.5062, 40.0, 30.0, 142.0,  16.0, "cool"),  # 江临天下 / 银城路滨江塔
        (31.2459, 121.5086, 44.0, 34.0, 185.0,  14.0, "cool"),  # 陆家嘴滨江金融城 HLC 西塔
        (31.2463, 121.5108, 44.0, 34.0, 212.0,  14.0, "cool"),  # 陆家嘴滨江金融城中国人寿中心 (212m)
        (31.2466, 121.5132, 42.0, 34.0, 195.0,  14.0, "warm"),  # 陆家嘴滨江金融城建行/尚悦湾塔
        (31.2469, 121.5156, 44.0, 32.0, 178.0,  14.0, "cool"),  # 陆家嘴滨江金融城东塔
        (31.2452, 121.5118, 86.0, 52.0,  34.0,  14.0, "warm"),  # 尚悦湾广场 Gala Mall 商业裙楼
        (31.2476, 121.5182, 42.0, 32.0, 165.0,  16.0, "warm"),  # 滨江金融城总部塔
        (31.2482, 121.5206, 38.0, 30.0, 148.0,  18.0, "cool"),  # 九庐滨江高层 1
        (31.2486, 121.5228, 38.0, 30.0, 152.0,  18.0, "warm"),  # 九庐滨江高层 2
        (31.2492, 121.5250, 40.0, 30.0, 138.0,  18.0, "cool"),  # 翡翠滨江高层 1
        (31.2498, 121.5274, 40.0, 30.0, 146.0,  20.0, "warm"),  # 翡翠滨江高层 2
        (31.2504, 121.5298, 42.0, 32.0, 134.0,  20.0, "cool"),  # 民生路滨江商务塔
        (31.2512, 121.5322, 44.0, 32.0, 158.0,  22.0, "warm"),  # 民生滨江国际中心
        (31.2520, 121.5348, 42.0, 32.0, 142.0,  22.0, "cool"),  # 洋泾滨江高层群
        (31.2442, 121.5082, 38.0, 30.0, 132.0,  14.0, "warm"),  # 昌邑路二排金融办公塔
        (31.2448, 121.5145, 40.0, 30.0, 140.0,  14.0, "cool"),  # 昌邑路东段写字楼
        (31.2464, 121.5202, 38.0, 30.0, 126.0,  16.0, "warm"),  # 浦东大道北侧高层
    ]
    for lat, lon, w, d, h, rot, kind in harbour_towers:
        px, py = latlon_to_xy(lat, lon)
        if is_in_huangpu_river(px, py, river_pts, pad=36.0):
            continue
        bm_t = bm_hc_cool if kind == "cool" else bm_hc_warm
        add_box(bm_t, px, py, w, d, h, 0.0, rot)
        if h >= 130.0:
            add_box(bm_t, px, py, w * 1.24, d * 1.24, 18.0, 0.0, rot)
            if h >= 180.0:
                add_red_beacon(col, f"HarbourCity_Beacon_{int(px)}", (px, py, h + 2.0), radius=1.0, mat=beacon_mat)

    # 船厂1862 (1862 Fashion Art Center — heritage red-brick industrial shipyard theater on the riverfront!)
    sx, sy = latlon_to_xy(31.2474, 121.5122)
    if not is_in_huangpu_river(sx, sy, river_pts, pad=26.0):
        add_box(bm_ship, sx, sy, 94.0, 36.0, 24.0, 0.0, 14.0)
        add_box(bm_ship, sx, sy, 86.0, 28.0,  6.0, 24.0, 14.0)

    # 民生码头 8 万吨筒仓艺术馆 (Minsheng Wharf — iconic row of 8 giant 48m white cylindrical grain silos!)
    msx, msy = latlon_to_xy(31.2528, 121.5318)
    if not is_in_huangpu_river(msx, msy, river_pts, pad=20.0):
        for si in range(8):
            cx_s = msx + (si - 3.5) * 14.5 * math.cos(math.radians(22.0))
            cy_s = msy + (si - 3.5) * 14.5 * math.sin(math.radians(22.0))
            segs_s = 16
            rb = [bm_silo.verts.new((cx_s + 7.2 * math.cos(2*math.pi*k/segs_s), cy_s + 7.2 * math.sin(2*math.pi*k/segs_s), 0.0)) for k in range(segs_s)]
            rt = [bm_silo.verts.new((cx_s + 7.2 * math.cos(2*math.pi*k/segs_s), cy_s + 7.2 * math.sin(2*math.pi*k/segs_s), 48.0)) for k in range(segs_s)]
            for k in range(segs_s):
                kn = (k + 1) % segs_s
                bm_silo.faces.new((rb[k], rb[kn], rt[kn], rt[k]))
            bm_silo.faces.new(rt)

    make_mesh_obj("Landmark_HarbourCityCool", bm_hc_cool, col, mat=mats["osm_high_cool"], smooth=False)
    make_mesh_obj("Landmark_HarbourCityWarm", bm_hc_warm, col, mat=mats["osm_high_warm"], smooth=False)
    make_mesh_obj("Landmark_Shipyard1862",    bm_ship,    col, mat=mats.get("op_ruby", mats["osm_bund_heritage"]), smooth=False)
    make_mesh_obj("Landmark_MinshengSilos",   bm_silo,    col, mat=mats["op_concrete"],   smooth=True)
    print("Built Lujiazui & North Binjiang Park Belt + MAP (浦东美术馆) + Intl Convention Ctr + Harbour City HLC + Shipyard 1862 + Minsheng Silos!")


def build_all_city_and_landmarks(osm_data, beacon_mat):
    col = get_or_create_collection("City_LandmarksAndOSM")
    mats = build_city_materials()
    landmarks = osm_data["landmarks"]

    river_pts = build_huangpu_and_ground(col, mats)
    build_oriental_pearl(col, mats, beacon_mat, landmarks["oriental_pearl"]["x"], landmarks["oriental_pearl"]["y"])
    build_aurora_plaza(col, mats, beacon_mat, landmarks["aurora_plaza"]["x"], landmarks["aurora_plaza"]["y"])
    build_citigroup_tower(col, mats, beacon_mat, landmarks["citigroup_tower"]["x"], landmarks["citigroup_tower"]["y"])
    build_ifc_twins_and_lujiazui_icons(col, mats, beacon_mat, landmarks, osm_data=osm_data, river_pts=river_pts)
    build_hongkou_yangpu_landmarks(col, mats, beacon_mat, river_pts)
    build_south_west_landmarks(col, mats, beacon_mat, river_pts)
    build_pudong_south_and_infill(col, mats, beacon_mat, osm_data, river_pts)
    build_pudong_binjiang_and_harbour_city(col, mats, beacon_mat, river_pts)
    build_waterfront_promenades(col, mats, river_pts)
    build_core_boulevards_and_markings(col, mats, osm_data, river_pts)
    build_xuhui_westbund_and_lupu(col, mats, beacon_mat, river_pts)
    build_osm_city_and_roads(col, mats, osm_data, river_pts)
    return {"mats": mats, "river_pts": river_pts}
