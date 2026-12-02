import json, math, os
import bpy, bmesh
from mathutils import Vector, Matrix

# ============================================================================
# TOKYO TOWER 332.9M + MINATO-KU HIGH-CRAFT PHASE 2 ARCHITECTURAL SCULPT
# Origin: Tokyo Tower Center (35.6585805 N, 139.7454329 E)
# Blender: +X = East (m), +Y = North (m), +Z = Up (m)
# ============================================================================
OSM_PATH       = r"D:\AI\gemini\tokyo_tower_1to1\osm_tokyo_tower.json"
OSM_LOCAL_PATH = r"D:\AI\gemini\tokyo_tower_1to1\osm_tokyo_local_roads.json"
OSM_POIS_PATH  = r"D:\AI\gemini\tokyo_tower_1to1\osm_tokyo_pois.json"
OUT_ROADS_JSON = r"D:\AI\gemini\shanghai_lujiazui_3towers\web_viewer\tokyo_roads.json"
OUT_BILLS_JSON = r"D:\AI\gemini\shanghai_lujiazui_3towers\web_viewer\tokyo_billboards.json"
OUT_TREES_JSON = r"D:\AI\gemini\shanghai_lujiazui_3towers\web_viewer\tokyo_trees.json"
OUT_BLEND      = r"D:\AI\gemini\tokyo_tower_1to1\tokyo_tower_master.blend"
OUT_GLB        = r"D:\AI\gemini\shanghai_lujiazui_3towers\web_viewer\tokyotower_1to1_draco.glb"

ORIGIN_LAT = 35.6585805
ORIGIN_LON = 139.7454329
M_PER_LAT = 111320.0
M_PER_LON = 111320.0 * math.cos(math.radians(ORIGIN_LAT))

def gps2xy(lat, lon):
    return ((lon - ORIGIN_LON) * M_PER_LON, (lat - ORIGIN_LAT) * M_PER_LAT)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def make_mat(name, color, rough=0.72, metal=0.0, emit=(0,0,0), emit_str=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if emit_str > 0:
            bsdf.inputs["Emission Color"].default_value = (emit[0], emit[1], emit[2], 1.0)
            bsdf.inputs["Emission Strength"].default_value = emit_str
    return m

MATS = {
    # Ground, Water, Roads & Streetscape
    "ground":      make_mat("TT_Ground",        (0.14, 0.16, 0.19), rough=0.92),
    "plaza":       make_mat("TT_PlazaStone",    (0.56, 0.54, 0.50), rough=0.84),
    "brick":       make_mat("TT_PlazaBrick",    (0.52, 0.28, 0.22), rough=0.86),
    "park":        make_mat("TT_ShibaPark",     (0.11, 0.26, 0.14), rough=0.90),
    "water":       make_mat("TT_TokyoBay",      (0.05, 0.16, 0.28), rough=0.14, metal=0.22),
    "road_maj":    make_mat("TT_RoadMajor",     (0.12, 0.13, 0.16), rough=0.78),
    "sidewalk":    make_mat("TT_Sidewalk",      (0.46, 0.48, 0.50), rough=0.86),
    "road_mark":   make_mat("TT_RoadMarks",     (0.92, 0.93, 0.95), rough=0.70, emit=(0.85, 0.86, 0.88), emit_str=0.18),
    "rail":        make_mat("TT_Railway",       (0.38, 0.42, 0.48), rough=0.65, metal=0.35),
    "lamp_pole":   make_mat("TT_LampPole",      (0.22, 0.24, 0.28), rough=0.50, metal=0.65),
    "sodium_glow": make_mat("TT_SodiumGlow",    (1.00, 0.72, 0.34), rough=0.20, emit=(1.00, 0.64, 0.20), emit_str=2.60),
    "sign_blue":   make_mat("TT_SignBlue",      (0.08, 0.34, 0.72), rough=0.35, emit=(0.14, 0.48, 0.96), emit_str=1.25),
    "traffic_red": make_mat("TT_TrafficRed",    (1.00, 0.14, 0.10), rough=0.18, emit=(1.00, 0.12, 0.08), emit_str=3.40),
    "traffic_grn": make_mat("TT_TrafficGreen",  (0.10, 0.96, 0.56), rough=0.18, emit=(0.10, 0.96, 0.54), emit_str=3.10),
    "neon_cyan":   make_mat("TT_NeonCyan",      (0.28, 0.88, 1.00), rough=0.20, emit=(0.24, 0.84, 1.00), emit_str=2.40),
    "neon_red":    make_mat("TT_NeonRed",       (1.00, 0.22, 0.28), rough=0.20, emit=(1.00, 0.20, 0.26), emit_str=2.50),

    # Foliage (Shiba Park Evergreen + Golden Autumn Momiji-dani!)
    "tree_green":  make_mat("TT_TreeGreen",     (0.08, 0.21, 0.11), rough=0.94),
    "tree_autumn": make_mat("TT_TreeAutumn",    (0.32, 0.24, 0.12), rough=0.92),
    "tree_trunk":  make_mat("TT_TreeTrunk",     (0.20, 0.15, 0.11), rough=0.95),

    # Urban Buildings & Rooftops
    "city_cool":   make_mat("TT_CityCool",      (0.70, 0.78, 0.88), rough=0.58, metal=0.24),
    "city_warm":   make_mat("TT_CityWarm",      (0.84, 0.79, 0.72), rough=0.70, metal=0.06),
    "city_mid":    make_mat("TT_CityMid",       (0.75, 0.77, 0.81), rough=0.72, metal=0.10),
    "roof_equip":  make_mat("TT_RoofEquip",     (0.42, 0.45, 0.50), rough=0.76, metal=0.28),
    "euro_cream":  make_mat("TT_EuroCream",     (0.82, 0.68, 0.48), rough=0.72),
    "euro_roof":   make_mat("TT_EuroRoof",      (0.18, 0.20, 0.24), rough=0.65, metal=0.18),
    "warm_win":    make_mat("TT_WarmWindow",    (1.00, 0.86, 0.56), rough=0.18, emit=(1.00, 0.82, 0.46), emit_str=2.10),

    # Tokyo Tower Official International Orange & Pure White + Decks!
    "tt_red":      make_mat("TT_TowerRed",      (0.92, 0.19, 0.11), rough=0.28, metal=0.62, emit=(1.0, 0.38, 0.08), emit_str=1.25),
    "tt_white":    make_mat("TT_TowerWhite",    (0.96, 0.97, 0.99), rough=0.26, metal=0.52, emit=(1.0, 0.64, 0.28), emit_str=1.05),
    "tt_core":     make_mat("TT_CoreDark",      (0.14, 0.16, 0.20), rough=0.45, metal=0.55, emit=(1.0, 0.44, 0.10), emit_str=0.42),
    "tt_foottown": make_mat("TT_FootTownStone", (0.86, 0.84, 0.80), rough=0.68, metal=0.08),
    "tt_glass":    make_mat("TT_DeckGlass",     (0.14, 0.22, 0.36), rough=0.08, metal=0.40, emit=(1.0, 0.78, 0.44), emit_str=1.35),
    "tt_neon":     make_mat("TT_DeckNeon",      (0.84, 0.94, 1.00), rough=0.15, emit=(0.76, 0.90, 1.00), emit_str=2.60),
    "tt_beacon":   make_mat("TT_BeaconRed",     (1.00, 0.14, 0.10), rough=0.20, emit=(1.0, 0.12, 0.08), emit_str=3.5),

    # Hero Minato-ku Skyscrapers (Azabudai 325m, Roppongi 238m, Toranomon 266m, Prince Park 104m)
    "hero_glass":  make_mat("TT_HeroGlass",     (0.58, 0.72, 0.88), rough=0.18, metal=0.58),
    "hero_fin":    make_mat("TT_HeroFin",       (0.78, 0.82, 0.88), rough=0.38, metal=0.42),
    "hero_dark":   make_mat("TT_HeroDark",      (0.14, 0.18, 0.25), rough=0.42, metal=0.45),
    "hero_gold":   make_mat("TT_HeroCrown",     (0.95, 0.82, 0.55), rough=0.22, metal=0.45, emit=(1.0, 0.85, 0.52), emit_str=1.15),

    # Zojo-ji Temple (Authentic Deep Edo Cinnabar Lacquer + Aged Hinoki Timber + Smoked Ibushi-Gin Tiles!)
    "zojo_red":    make_mat("TT_ZojoRed",       (0.56, 0.075, 0.055), rough=0.46, emit=(0.45, 0.06, 0.04), emit_str=0.16),
    "zojo_wood":   make_mat("TT_ZojoWood",      (0.15, 0.095, 0.065), rough=0.78),
    "zojo_roof":   make_mat("TT_ZojoRoof",      (0.11, 0.13, 0.17), rough=0.52, metal=0.22),
    "zojo_gold":   make_mat("TT_ZojoGold",      (0.95, 0.77, 0.28), rough=0.26, metal=0.86),

    # Rainbow Bridge
    "bridge_w":    make_mat("TT_RainbowWhite",  (0.92, 0.95, 0.98), rough=0.34, metal=0.48, emit=(0.85, 0.92, 1.0), emit_str=0.92),
}

def finalize_bm(bm, name, mat, smooth=False):
    if len(bm.verts) == 0:
        bm.free()
        return None
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    scene.collection.objects.link(obj)
    if smooth:
        for p in obj.data.polygons: p.use_smooth = True
    return obj

def add_box(bm, cx, cy, cz, sx, sy, sz, rot_z=0.0):
    """Fast O(1) pure-BMesh box creator (100x faster than bmesh.ops.create_cube on large meshes!)."""
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    c, s = math.cos(rot_z), math.sin(rot_z)
    corners = [(-hx,-hy,-hz),(hx,-hy,-hz),(hx,hy,-hz),(-hx,hy,-hz),
               (-hx,-hy, hz),(hx,-hy, hz),(hx,hy, hz),(-hx,hy, hz)]
    vs = [bm.verts.new((cx + x*c - y*s, cy + x*s + y*c, cz + z)) for (x, y, z) in corners]
    for fidx in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
        try: bm.faces.new((vs[fidx[0]], vs[fidx[1]], vs[fidx[2]], vs[fidx[3]]))
        except ValueError: pass

def add_extruded_poly(bm, pts, z0, z1, wid=0):
    """Fast O(1) pure-BMesh vertical polygon extrusion with per-building UV ID (ZERO roof checkerboards!)."""
    n = len(pts)
    if n < 3: return
    uv_layer = bm.loops.layers.uv.verify()
    h1 = (((wid * 2654435761) & 0xFFFF) / 65535.0)
    h2 = ((((wid * 2246822519) ^ 0x5A5A) & 0xFFFF) / 65535.0)
    vb = [bm.verts.new((x, y, z0)) for (x, y) in pts]
    vt = [bm.verts.new((x, y, z1)) for (x, y) in pts]
    new_faces = []
    for i in range(n):
        j = (i + 1) % n
        try: new_faces.append(bm.faces.new((vb[i], vb[j], vt[j], vt[i])))
        except ValueError: pass
    try:
        ft = bm.faces.new(vt)
        if n > 4:
            res = bmesh.ops.triangulate(bm, faces=[ft])
            new_faces.extend(res["faces"])
        else:
            new_faces.append(ft)
    except ValueError: pass
    for f in new_faces:
        for lp in f.loops:
            lp[uv_layer].uv = (h1, h2)

def add_cyl(bm, cx, cy, cz, r1, r2, depth, segs=12, rot_x=0.0, rot_z=0.0):
    m = Matrix.Translation((cx, cy, cz))
    if abs(rot_z) > 1e-5: m = m @ Matrix.Rotation(rot_z, 4, 'Z')
    if abs(rot_x) > 1e-5: m = m @ Matrix.Rotation(rot_x, 4, 'X')
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r1, radius2=r2, depth=depth, matrix=m)

def add_ribbon(bm, pts, width, z_val):
    if len(pts) < 2: return
    hw = width * 0.5
    prev_l = prev_r = None
    for i, (x, y) in enumerate(pts):
        if i == 0: dx, dy = pts[1][0] - x, pts[1][1] - y
        elif i == len(pts) - 1: dx, dy = x - pts[i-1][0], y - pts[i-1][1]
        else: dx, dy = pts[i+1][0] - pts[i-1][0], pts[i+1][1] - pts[i-1][1]
        L = math.hypot(dx, dy)
        if L < 1e-4: continue
        nx, ny = -dy / L * hw, dx / L * hw
        vl, vr = bm.verts.new((x + nx, y + ny, z_val)), bm.verts.new((x - nx, y - ny, z_val))
        if prev_l is not None:
            try: bm.faces.new((prev_l, prev_r, vr, vl))
            except ValueError: pass
        prev_l, prev_r = vl, vr

def add_polygon_flat(bm, pts, z_val):
    if len(pts) < 3: return
    if pts[0] == pts[-1]: pts = pts[:-1]
    if len(pts) < 3: return
    vs = [bm.verts.new((x, y, z_val)) for (x, y) in pts]
    try:
        f = bm.faces.new(vs)
        bmesh.ops.triangulate(bm, faces=[f])
    except ValueError: pass

def add_strut(bm, p1, p2, r=0.55):
    v1, v2 = Vector(p1), Vector(p2)
    dv = v2 - v1
    L = dv.length
    if L < 0.15: return
    mid = (v1 + v2) * 0.5
    q = Vector((0, 0, 1)).rotation_difference(dv.normalized())
    mat = Matrix.Translation(mid) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((r * 2, r * 2, L, 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat)

def add_chamfered_prism(bm, cx, cy, z0, z1, hx, hy, ch):
    """Creates an 8-sided chamfered rectangular prism (clean architectural tower massing)."""
    pts = [
        (cx - hx + ch, cy - hy), (cx + hx - ch, cy - hy),
        (cx + hx, cy - hy + ch), (cx + hx, cy + hy - ch),
        (cx + hx - ch, cy + hy), (cx - hx + ch, cy + hy),
        (cx - hx, cy + hy - ch), (cx - hx, cy - hy + ch),
    ]
    vs = [bm.verts.new((x, y, z0)) for (x, y) in pts]
    f = bm.faces.new(vs)
    ret = bmesh.ops.extrude_face_region(bm, geom=[f])
    top_v = [e for e in ret["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=top_v, vec=(0, 0, z1 - z0))
    top_f = [e for e in ret["geom"] if isinstance(e, bmesh.types.BMFace)]
    bmesh.ops.triangulate(bm, faces=top_f)

# ============================================================================
# 1. LOAD REAL MINATO-KU / TOKYO TOWER OSM DATA (16,939 buildings!)
# ============================================================================
with open(OSM_PATH, "r", encoding="utf-8") as f:
    osm = json.load(f)

nodes, ways = {}, []
for e in osm["elements"]:
    t = e["type"]
    if t == "node": nodes[e["id"]] = e
    elif t == "way": ways.append(e)

def way_pts(w):
    return [gps2xy(nodes[nid]["lat"], nodes[nid]["lon"]) for nid in w.get("nodes", []) if nid in nodes]

AZABUDAI_XY    = gps2xy(35.6606, 139.7404)
ROPPONGI_XY    = gps2xy(35.6604, 139.7292)
TORANOMON_XY   = gps2xy(35.6669, 139.7495)
ZOJOJI_XY      = gps2xy(35.6574, 139.7482)
PRINCE_PARK_XY = gps2xy(35.6548, 139.7484)
# 6 Iconic Surrounding Landmarks from User's Reference Photo (Hamamatsucho / Shiba / Azabudai!)
WTC_SOUTH_XY   = gps2xy(35.6552, 139.7568)  # World Trade Center Building South Tower 197m
CREA_TOWER_XY  = gps2xy(35.6572, 139.7565)  # Nihon Seimei Hamamatsucho Crea Tower 156m
SHIBA_PARK_XY  = gps2xy(35.6545, 139.7525)  # Shiba Park Building ("Gunkan Building") 62m
NEC_TOWER_XY   = gps2xy(35.6494, 139.7484)  # NEC Super Tower 180m (iconic wind aperture!)
TOKYO_PR_XY    = gps2xy(35.6584, 139.7488)  # Tokyo Prince Hotel 45m (crisp white slab beside Tower!)
HOLLAND_XY     = gps2xy(35.6619, 139.7450)  # Holland Hills Mori Tower 106m
ATAGO_MORI_XY  = gps2xy(35.6632, 139.7495)  # Atago Green Hills Mori Tower 187m (iconic tapering lotus-bud!)
KAMIYACHO_XY   = gps2xy(35.6635, 139.7438)  # Kamiyacho Trust Tower 180m
AZABU_RES_A_XY = gps2xy(35.6612, 139.7422)  # Azabudai Hills Residence A 237m

def in_hero_zone(cx, cy, minx=None, maxx=None, miny=None, maxy=None):
    if math.hypot(cx, cy) < 62.0: return True
    if math.hypot(cx - AZABUDAI_XY[0], cy - AZABUDAI_XY[1]) < 62.0: return True
    if math.hypot(cx - ROPPONGI_XY[0], cy - ROPPONGI_XY[1]) < 58.0: return True
    if math.hypot(cx - TORANOMON_XY[0], cy - TORANOMON_XY[1]) < 46.0: return True
    if math.hypot(cx - ZOJOJI_XY[0], cy - ZOJOJI_XY[1]) < 78.0: return True
    if math.hypot(cx - (ZOJOJI_XY[0] + 114.0), cy - (ZOJOJI_XY[1] - 6.0)) < 36.0: return True  # Clear Sangedatsumon Red Gate!
    if math.hypot(cx - PRINCE_PARK_XY[0], cy - PRINCE_PARK_XY[1]) < 42.0: return True
    if math.hypot(cx - WTC_SOUTH_XY[0], cy - WTC_SOUTH_XY[1]) < 44.0: return True
    if math.hypot(cx - CREA_TOWER_XY[0], cy - CREA_TOWER_XY[1]) < 34.0: return True
    if math.hypot(cx - SHIBA_PARK_XY[0], cy - SHIBA_PARK_XY[1]) < 46.0: return True
    if math.hypot(cx - NEC_TOWER_XY[0], cy - NEC_TOWER_XY[1]) < 42.0: return True
    if math.hypot(cx - TOKYO_PR_XY[0], cy - TOKYO_PR_XY[1]) < 44.0: return True
    if math.hypot(cx - HOLLAND_XY[0], cy - HOLLAND_XY[1]) < 32.0: return True
    if math.hypot(cx - ATAGO_MORI_XY[0], cy - ATAGO_MORI_XY[1]) < 38.0: return True
    if math.hypot(cx - KAMIYACHO_XY[0], cy - KAMIYACHO_XY[1]) < 36.0: return True
    if math.hypot(cx - AZABU_RES_A_XY[0], cy - AZABU_RES_A_XY[1]) < 36.0: return True
    if math.hypot(cx + 255.0, cy + 95.0) < 34.0: return True  # Foreground Azabudai domed cultural hall
    # Strict AABB collision check against Sakurada-dori corridor so ZERO OSM buildings ever poke onto the road!
    if minx is not None:
        if maxx > -20.5 and minx < 20.5 and maxy > -1060.0 and miny < -52.0: return True
        if maxx > 18.0 and minx < 52.0 and maxy > -875.0 and miny < -795.0: return True
    else:
        if abs(cx) < 22.0 and -1060.0 < cy < -55.0: return True
        if 18.0 < cx < 52.0 and -875.0 < cy < -795.0: return True
    return False

bm_g = bmesh.new()
bmesh.ops.create_grid(bm_g, x_segments=1, y_segments=1, size=2400.0)
finalize_bm(bm_g, "TT_GroundPlane", MATS["ground"])

bm_water, bm_park, bm_road, bm_rail = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
bm_sidewalk, bm_marks, bm_plaza, bm_brick = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
bm_lamp_pole, bm_sodium = bmesh.new(), bmesh.new()
bldg_candidates = []
park_polys = []         # Store EXACT OSM park polygons for strict point-in-polygon tree placement!
road_segs = []          # Store nearby road segments so ZERO trees ever grow on asphalt!
bldg_aabbs = []         # Store nearby building footprints so ZERO trees ever poke through roofs!
traffic_road_paths = [] # Export real major OSM road polylines for live multi-avenue traffic in Three.js!

def is_underground(tags):
    if tags.get("tunnel") in ("yes", "building_passage", "avalanche_protector"): return True
    if tags.get("location") == "underground" or tags.get("covered") == "yes": return True
    try:
        if float(str(tags.get("layer", "0")).split(";")[0]) < 0: return True
    except Exception: pass
    return False

def get_layer(tags):
    try: return float(str(tags.get("layer", "0")).split(";")[0])
    except Exception: return 0.0

def add_elevated_viaduct(bm_deck, bm_pier, pts, width, z_top):
    """Real 3D Japanese elevated highway/railway viaduct: 1.4m box-girder deck + side concrete barriers + concrete piers!"""
    if len(pts) < 2: return
    hw = width * 0.5
    deck_bot = z_top - 1.4
    rail_top = z_top + 1.05
    prev = None
    acc_len = 0.0
    for i, (x, y) in enumerate(pts):
        if i == 0: dx, dy = pts[1][0] - x, pts[1][1] - y
        elif i == len(pts) - 1: dx, dy = x - pts[i-1][0], y - pts[i-1][1]
        else: dx, dy = pts[i+1][0] - pts[i-1][0], pts[i+1][1] - pts[i-1][1]
        L = math.hypot(dx, dy)
        if L < 1e-4: continue
        nx, ny = -dy / L * hw, dx / L * hw
        # Top deck, underside, and concrete side walls
        tl = bm_deck.verts.new((x + nx, y + ny, z_top))
        tr = bm_deck.verts.new((x - nx, y - ny, z_top))
        bl = bm_deck.verts.new((x + nx, y + ny, deck_bot))
        br = bm_deck.verts.new((x - nx, y - ny, deck_bot))
        pl = bm_pier.verts.new((x + nx, y + ny, rail_top))
        pr = bm_pier.verts.new((x - nx, y - ny, rail_top))
        plb = bm_pier.verts.new((x + nx, y + ny, deck_bot))
        prb = bm_pier.verts.new((x - nx, y - ny, deck_bot))
        if prev is not None:
            ptl, ptr, pbl, pbr, ppl, ppr, pplb, pprb, px, py = prev
            seg_d = math.hypot(x - px, y - py)
            acc_len += seg_d
            try: bm_deck.faces.new((ptl, ptr, tr, tl))       # Top asphalt deck
            except ValueError: pass
            try: bm_deck.faces.new((pbl, bl, br, pbr))       # Underside girder
            except ValueError: pass
            try: bm_pier.faces.new((pplb, plb, pl, ppl))     # Left concrete barrier wall
            except ValueError: pass
            try: bm_pier.faces.new((pprb, ppr, pr, prb))     # Right concrete barrier wall
            except ValueError: pass
            # Concrete bridge support pier every ~38m
            if acc_len >= 38.0:
                acc_len = 0.0
                add_box(bm_pier, x, y, deck_bot * 0.5, 2.4, 2.4, deck_bot)
                add_box(bm_pier, x, y, deck_bot - 0.6, width * 0.85, 2.0, 1.2, rot_z=math.atan2(dy, dx) + math.pi * 0.5)
        prev = (tl, tr, bl, br, pl, pr, plb, prb, x, y)

def add_road_segs(pts, hw_rad=10.5):
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]; x1, y1 = pts[i + 1]
        if max(abs(x0), abs(y0)) < 1050.0 or max(abs(x1), abs(y1)) < 1050.0:
            road_segs.append((x0, y0, x1, y1, hw_rad))

def add_dashed_centerline(bm_m, pts, z_val=0.47):
    """Adds crisp Japanese dashed white lane markings along real OSM avenues!"""
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]; x1, y1 = pts[i + 1]
        seg_l = math.hypot(x1 - x0, y1 - y0)
        if seg_l < 6.0: continue
        dx, dy = (x1 - x0) / seg_l, (y1 - y0) / seg_l
        nx, ny = -dy * 0.14, dx * 0.14
        d = 2.0
        while d + 4.5 < seg_l:
            ax, ay = x0 + dx * d, y0 + dy * d
            bx, by = x0 + dx * (d + 4.5), y0 + dy * (d + 4.5)
            v0 = bm_m.verts.new((ax + nx, ay + ny, z_val))
            v1 = bm_m.verts.new((ax - nx, ay - ny, z_val))
            v2 = bm_m.verts.new((bx - nx, by - ny, z_val))
            v3 = bm_m.verts.new((bx + nx, by + ny, z_val))
            try: bm_m.faces.new((v0, v1, v2, v3))
            except ValueError: pass
            d += 12.0

for w in ways:
    tags = w.get("tags") or {}
    nids = w.get("nodes", [])
    pts = way_pts(w)
    if len(pts) < 2: continue
    is_closed = len(nids) >= 4 and nids[0] == nids[-1]

    if tags.get("natural") == "water" and is_closed:
        add_polygon_flat(bm_water, pts, 0.28)
    elif "waterway" in tags:
        add_ribbon(bm_water, pts, 32.0, 0.25)
    elif tags.get("leisure") in ("park", "garden") and is_closed:
        add_polygon_flat(bm_park, pts, 0.16)
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        park_polys.append((min(xs), max(xs), min(ys), max(ys), pts[:-1] if pts[0]==pts[-1] else pts))
    elif "highway" in tags:
        if is_underground(tags): continue  # NEVER render underground road tunnels on the surface!
        hw = tags["highway"]
        mid_d = math.hypot(pts[0][0], pts[0][1])
        is_elev = (tags.get("bridge") == "yes" or get_layer(tags) > 0) and hw in ("motorway", "motorway_link", "trunk")
        if is_elev:
            # Real 3D Elevated Shuto Expressway Viaduct (box girder + concrete side barriers + piers!)
            add_elevated_viaduct(bm_road, bm_sidewalk, pts, 14.0, 7.8)
            add_road_segs(pts, 16.5)
        elif hw in ("motorway", "trunk", "primary"):
            add_ribbon(bm_sidewalk, pts, 21.0, 0.26)
            add_ribbon(bm_road, pts, 15.5, 0.42)
            add_road_segs(pts, 16.0)
            if mid_d < 1050.0:
                add_dashed_centerline(bm_marks, pts, 0.47)
                if len(pts) >= 3 and len(traffic_road_paths) < 65:
                    traffic_road_paths.append([[round(p[0], 1), round(-p[1], 1)] for p in pts])
        elif hw == "secondary":
            add_ribbon(bm_sidewalk, pts, 15.0, 0.24)
            add_ribbon(bm_road, pts, 11.0, 0.40)
            add_road_segs(pts, 12.5)
            if mid_d < 900.0:
                add_dashed_centerline(bm_marks, pts, 0.45)
                if len(pts) >= 3 and len(traffic_road_paths) < 85:
                    traffic_road_paths.append([[round(p[0], 1), round(-p[1], 1)] for p in pts])
        else:
            add_ribbon(bm_sidewalk, pts, 10.5, 0.22)
            add_ribbon(bm_road, pts, 7.5, 0.36)
            add_road_segs(pts, 10.0)
    elif "railway" in tags:
        # STRICTLY SKIP underground subways! Render real elevated JR/Monorail as 3D viaducts + register tree clearance!
        if is_underground(tags) or tags.get("railway") == "subway": continue
        if tags.get("bridge") == "yes" or get_layer(tags) > 0 or tags.get("railway") == "monorail":
            add_elevated_viaduct(bm_rail, bm_sidewalk, pts, 7.2, 7.2)
            add_road_segs(pts, 14.0)
    elif "building" in tags and len(pts) >= 4:
        if is_underground(tags): continue
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
        cx, cy = (minx + maxx) * 0.5, (miny + maxy) * 0.5
        if in_hero_zone(cx, cy, minx, maxx, miny, maxy): continue
        area = (maxx - minx) * (maxy - miny)
        if area < 20.0: continue
        if math.hypot(cx, cy) < 1050.0:
            bldg_aabbs.append((minx - 3.5, maxx + 3.5, miny - 3.5, maxy + 3.5))
        h = 0.0
        if "height" in tags:
            try: h = float(str(tags["height"]).replace("m", "").strip())
            except Exception: h = 0.0
        if h <= 1.0 and "building:levels" in tags:
            try: h = float(tags["building:levels"]) * 3.8
            except Exception: h = 0.0
        if h <= 1.0:
            r = ((w["id"] * 2654435761) & 0xFFFF) / 65535.0
            if area > 1800: h = 55.0 + r * 95.0
            elif area > 700: h = 32.0 + r * 52.0
            else: h = 11.0 + r * 24.0
        h = max(7.5, min(230.0, h))
        dist = math.hypot(cx, cy)
        score = (100000.0 if dist < 850.0 else 0.0) + area * 0.55 + h * 22.0 - dist * 0.35
        bldg_candidates.append((score, pts, h, w["id"], cx, cy, maxx - minx, maxy - miny))

# Load & Render Complete Local Minato-ku Streets, Alleys & Shiba Park Footpaths (strictly skipping tunnels!)
if os.path.exists(OSM_LOCAL_PATH):
    with open(OSM_LOCAL_PATH, "r", encoding="utf-8") as fl:
        osm_loc = json.load(fl)
    lnodes = {e["id"]: e for e in osm_loc["elements"] if e["type"] == "node"}
    local_road_cnt = 0
    for e in osm_loc["elements"]:
        if e["type"] != "way": continue
        tags = e.get("tags") or {}
        if is_underground(tags): continue
        pts = [gps2xy(lnodes[nid]["lat"], lnodes[nid]["lon"]) for nid in e.get("nodes", []) if nid in lnodes]
        if len(pts) < 2: continue
        hw = tags.get("highway")
        if hw in ("residential", "unclassified", "living_street"):
            add_ribbon(bm_sidewalk, pts, 8.2, 0.20)
            add_ribbon(bm_road, pts, 5.8, 0.34)
            add_road_segs(pts, 9.5)
            local_road_cnt += 1
        elif hw == "service":
            add_ribbon(bm_road, pts, 4.0, 0.31)
            add_road_segs(pts, 7.5)
            local_road_cnt += 1
        elif hw in ("footway", "pedestrian", "path"):
            add_ribbon(bm_plaza, pts, 2.4, 0.25)
            add_road_segs(pts, 5.5)
            local_road_cnt += 1
        elif tags.get("leisure") in ("park", "garden") or tags.get("natural") == "wood":
            if len(pts) >= 4:
                xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
                park_polys.append((min(xs), max(xs), min(ys), max(ys), pts[:-1] if pts[0]==pts[-1] else pts))
    print(f"LOCAL_STREETS_AND_PATHS_BUILT: {local_road_cnt} real Minato-ku local ways!")

with open(OUT_ROADS_JSON, "w", encoding="utf-8") as fr:
    json.dump(traffic_road_paths, fr)
print(f"EXPORTED_LIVE_TRAFFIC_PATHS: {len(traffic_road_paths)} avenues -> {OUT_ROADS_JSON}")

# Broad Tokyo Bay water plane extending cleanly to the SE horizon (zero cropped rectangular edge!)
bay_pts = [
    gps2xy(35.6760, 139.7635), gps2xy(35.6850, 139.9200),
    gps2xy(35.5100, 139.9200), gps2xy(35.5100, 139.7380),
    gps2xy(35.6350, 139.7500), gps2xy(35.6560, 139.7600),
]
add_polygon_flat(bm_water, bay_pts, 0.30)

# ============================================================================
# 1B. SCULPTED SOUTH APPROACH AVENUE (Sakurada-dori / Fudanotsuji — Photo 3!)
# ============================================================================
# 6-lane asphalt avenue straight north toward Tokyo Tower (x=0, y=-1060..-55)
add_box(bm_road, 0.0, -557.5, 0.25, 24.0, 1005.0, 0.45)
# Raised concrete sidewalks + curbs on both sides
add_box(bm_sidewalk, -15.5, -557.5, 0.42, 7.0, 1005.0, 0.55)
add_box(bm_sidewalk,  15.5, -557.5, 0.42, 7.0, 1005.0, 0.55)
# Center guardrail median strip
add_box(bm_lamp_pole, 0.0, -557.5, 0.85, 0.45, 960.0, 0.72)
# Crisp Japanese road markings: outer edge lines + dashed lane lines + crosswalks!
add_box(bm_marks, -11.2, -557.5, 0.50, 0.22, 995.0, 0.04)
add_box(bm_marks,  11.2, -557.5, 0.50, 0.22, 995.0, 0.04)
for lx in (-7.4, -3.7, 3.7, 7.4):
    for y_dash in range(-1030, -80, 16):
        add_box(bm_marks, lx, y_dash, 0.50, 0.20, 7.5, 0.04)
# Pedestrian Crosswalk Zebra Stripes at key intersections (Fudanotsuji, Mita, Shiba Park!)
for y_cross in (-910, -780, -610, -420, -240, -110):
    for x_bar in range(-10, 11, 2):
        add_box(bm_marks, x_bar, y_cross, 0.51, 0.85, 5.2, 0.04)
    # Stop line
    add_box(bm_marks, -6.0, y_cross - 5.5, 0.51, 10.5, 0.45, 0.04)
    add_box(bm_marks,  6.0, y_cross + 5.5, 0.51, 10.5, 0.45, 0.04)

# Warm Sodium Streetlamps lining both sides of Sakurada-dori + FootTown + Shiba Park!
def add_streetlamp(x, y, arm_dir=1.0, h=9.5):
    add_box(bm_lamp_pole, x, y, h * 0.5, 0.24, 0.24, h)
    add_box(bm_lamp_pole, x + arm_dir * 1.4, y, h - 0.15, 2.8, 0.18, 0.18)
    add_box(bm_sodium, x + arm_dir * 2.5, y, h - 0.35, 0.75, 0.42, 0.28)

for y_lamp in range(-1020, -90, 42):
    add_streetlamp(-12.6, y_lamp,  1.0, 9.8)
    add_streetlamp( 12.6, y_lamp, -1.0, 9.8)
# Ring of warm streetlamps around Tokyo Tower Plaza & Zojo-ji approach
for ang_deg in range(0, 360, 30):
    a = math.radians(ang_deg)
    add_streetlamp(math.cos(a) * 52.0, math.sin(a) * 52.0, -math.cos(a), 7.8)

# Japanese Traffic Lights (信号機), Blue Route-1 Highway Gantry Signs & Vertical Neon Signboards (看板)!
bm_sign_blue, bm_t_red, bm_t_grn = bmesh.new(), bmesh.new(), bmesh.new()
bm_neon_c, bm_neon_r = bmesh.new(), bmesh.new()

for idx_s, y_sig in enumerate((-905, -775, -605, -415, -235)):
    # Cantilevered horizontal Japanese traffic signal gantry on both sides
    for side in (-1, 1):
        add_box(bm_lamp_pole, side * 12.8, y_sig, 3.6, 0.32, 0.32, 7.2)
        add_box(bm_lamp_pole, side * 9.2,  y_sig, 6.8, 7.4,  0.22, 0.24)
        # Signal visor housing (horizontal 3-light box)
        add_box(bm_lamp_pole, side * 6.8,  y_sig, 6.75, 2.2, 0.45, 0.65)
        if (idx_s % 2 == 0):
            add_box(bm_t_red, side * 7.4, y_sig - 0.26, 6.75, 0.42, 0.12, 0.42)
            add_box(bm_t_grn, side * 6.2, y_sig + 0.26, 6.75, 0.42, 0.12, 0.42)
        else:
            add_box(bm_t_grn, side * 6.2, y_sig - 0.26, 6.75, 0.42, 0.12, 0.42)
            add_box(bm_t_red, side * 7.4, y_sig + 0.26, 6.75, 0.42, 0.12, 0.42)

# Overhead Blue Japanese Highway Direction Signs (国道1号 / 芝公園 / 東京タワー — matching Photo 3!)
for y_hw in (-825, -645, -365):
    add_box(bm_lamp_pole, -12.6, y_hw, 4.4, 0.38, 0.38, 8.8)
    add_box(bm_lamp_pole,  12.6, y_hw, 4.4, 0.38, 0.38, 8.8)
    add_box(bm_lamp_pole,   0.0, y_hw, 8.4, 25.6, 0.32, 0.36)
    add_box(bm_sign_blue,  -4.8, y_hw - 0.22, 8.2, 5.2, 0.18, 2.6)
    add_box(bm_marks,      -4.8, y_hw - 0.34, 8.5, 4.2, 0.06, 0.22)  # Crisp white route text bar
    add_box(bm_marks,      -4.8, y_hw - 0.34, 7.7, 3.2, 0.06, 0.22)
    add_box(bm_sign_blue,   5.0, y_hw - 0.22, 8.2, 4.4, 0.18, 2.4)
    add_box(bm_marks,       5.0, y_hw - 0.34, 8.2, 3.4, 0.06, 0.22)

# Vertical Japanese Storefront Neon & Lightbox Signboards (看板) along Sakurada-dori!
sign_spots = [
    (-20.2, -848, 12.0, 6.5, "c"), (-20.2, -812, 16.0, 8.0, "r"), (-20.2, -768, 11.0, 6.0, "w"),
    (-20.2, -715, 18.0, 7.5, "c"), (-20.2, -665, 13.0, 5.5, "r"), (-20.2, -590, 15.0, 7.0, "w"),
    ( 20.2, -752, 13.5, 6.8, "r"), ( 20.2, -708, 17.0, 7.5, "c"), ( 20.2, -648, 11.5, 6.0, "w"),
    ( 20.2, -575, 14.5, 7.2, "r"), ( 20.2, -525, 12.0, 5.8, "c"),
]
for sx, sy, sz, sh, scol in sign_spots:
    add_box(bm_lamp_pole, sx + (0.8 if sx < 0 else -0.8), sy, sz, 1.4, 0.3, 0.3)
    bm_sn = bm_neon_c if scol == "c" else (bm_neon_r if scol == "r" else bm_sodium)
    add_box(bm_sn, sx, sy, sz, 1.35, 0.55, sh)

# Extrude 14,500 Real Minato-ku OSM Buildings + Japanese Pitched House Roofs + High-Rise Spires/Crowns!
bldg_candidates.sort(key=lambda x: x[0], reverse=True)
selected_bldgs = bldg_candidates[:14500]
bm_cool, bm_warm, bm_mid, bm_roof_eq = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
bm_euro_cream, bm_euro_roof, bm_warm_win = bmesh.new(), bmesh.new(), bmesh.new()
rooftop_billboards = []

for _, pts, h, wid, cx, cy, bw, bd in selected_bldgs:
    if pts[0] == pts[-1]: pts = pts[:-1]
    if len(pts) < 3: continue
    dist = math.hypot(cx, cy)
    max_v = 24 if dist < 900.0 else 10
    if len(pts) > max_v:
        step = max(1, len(pts) // max_v)
        pts = pts[::step]
    bm = bm_cool if h > 42.0 else (bm_warm if (wid % 2 == 0) else bm_mid)
    add_extruded_poly(bm, pts, 0.0, h, wid)

    # 1. Authentic Japanese Pitched Slate Roof (切妻屋根) on low-rise houses (<14m) near Tokyo Tower!
    if dist < 680.0 and h < 14.0 and 30.0 < bw * bd < 260.0 and (wid % 2 == 0):
        add_cyl(bm_euro_roof, cx, cy, h + 1.3, min(bw, bd) * 0.56, 0.3, 2.6, segs=4, rot_z=math.pi / 4)

    # 2. Clean Original Setback Crown on Tall Towers (NO noisy white rooftop dots across the city!)
    elif dist < 1100.0 and h > 36.0 and bw > 13.0 and bd > 13.0:
        scale_c = 0.72 if h > 58.0 else 0.56
        crown_pts = [(cx + (x - cx) * scale_c, cy + (y - cy) * scale_c) for (x, y) in pts]
        crown_h = 3.6 if h > 58.0 else 2.4
        add_extruded_poly(bm_roof_eq, crown_pts, h, h + crown_h, wid)
        if h > 68.0:
            add_box(bm_lamp_pole, cx + bw * 0.12, cy, h + crown_h + 6.5, 0.45, 0.45, 13.0)
            add_box(bm_lamp_pole, cx - bw * 0.12, cy, h + crown_h + 4.5, 0.35, 0.35,  9.0)
        # Collect crisp rooftop corporate billboard spots mounted solidly on tall/mid-rise roofs!
        if 130.0 < dist < 880.0 and 28.0 < h < 95.0 and bw > 14.0 and bd > 12.0 and len(rooftop_billboards) < 24 and (wid % 5 == 0):
            ang_to_tt = math.atan2(-cy, -cx)
            rooftop_billboards.append({
                "type": "h", "x": round(cx, 1), "y": round(h + crown_h + 3.6, 1), "z": round(-cy, 1),
                "ry": round(ang_to_tt + math.pi * 0.5, 2), "w": round(min(18.0, max(10.0, bw * 0.52)), 1), "h": 5.4, "idx": wid % 6
            })

    # 3. ONLY the few large flat-roofed buildings RIGHT next to Tokyo Tower & Zojo-ji (dist < 360m & large footprint):
    #    Clean dark matte architectural penthouse + low parapet + subtle rooftop bay (ZERO bright white dots!)
    elif dist < 360.0 and h >= 14.0 and (bw * bd) > 750.0:
        ph_w = min(14.0, bw * 0.30)
        ph_d = min(11.0, bd * 0.28)
        add_box(bm_roof_eq, cx, cy, h + 1.5, ph_w, ph_d, 3.0)
        add_box(bm_roof_eq, cx + bw * 0.16, cy - bd * 0.12, h + 0.9, min(6.5, bw * 0.16), min(4.5, bd * 0.14), 1.8)
        add_box(bm_roof_eq, cx - bw * 0.16, cy + bd * 0.12, h + 0.8, min(5.5, bw * 0.14), min(4.0, bd * 0.12), 1.6)
        if (bw * bd) > 1400.0:
            # Subtle dark recessed rooftop emergency pad on the huge complex right beside Tokyo Tower
            add_cyl(bm_roof_eq, cx + (pts[0][0] - cx) * 0.24, cy + (pts[0][1] - cy) * 0.24, h + 0.22, 5.6, 5.6, 0.40, segs=16)

# Export ONLY High-Rise / Rooftop Corporate Billboards (屋上広告塔 — ZERO floating street-level vertical signs!)
all_billboards = list(rooftop_billboards)
with open(OUT_BILLS_JSON, "w", encoding="utf-8") as fb:
    json.dump(all_billboards, fb)
print(f"EXPORTED_ROOFTOP_BILLBOARDS_ONLY: {len(all_billboards)} rooftop corporate billboards")

# Hero Foreground Street Canyon Buildings (Photo 3 framing — Sakurada-dori!)
# Iconic European-style Corner Building on the right foreground ("RIVOLI ANTIQUES" in Photo 3!)
ex, ey = 28.0, -830.0
add_box(bm_euro_cream, ex, ey, 11.0, 18.0, 22.0, 22.0)
# Classical horizontal cornice ledges
add_box(bm_euro_cream, ex, ey, 8.2,  18.8, 22.8, 0.7)
add_box(bm_euro_cream, ex, ey, 15.0, 18.8, 22.8, 0.7)
add_box(bm_euro_cream, ex, ey, 22.0, 19.2, 23.2, 0.9)
# Pitched dark slate roof + central turret/dormer with glowing warm arched window!
add_cyl(bm_euro_roof, ex, ey, 25.5, 13.8, 5.5, 6.2, segs=4, rot_z=math.pi / 4)
add_box(bm_euro_cream, ex - 2.0, ey - 7.5, 26.8, 5.6, 5.6, 7.2)
add_cyl(bm_euro_roof,  ex - 2.0, ey - 7.5, 32.0, 4.2, 0.3, 3.6, segs=4, rot_z=math.pi / 4)
add_box(bm_warm_win,   ex - 2.0, ey - 10.4, 27.0, 1.8, 0.4, 3.8)  # Signature glowing dormer window!
# Framed classical windows on the south & west facades
for wz in (11.5, 18.2):
    for wx in (ex - 5.2, ex, ex + 5.2):
        add_box(bm_warm_win, wx, ey - 11.1, wz, 2.4, 0.3, 2.8)
    for wy in (ey - 6.0, ey, ey + 6.0):
        add_box(bm_warm_win, ex - 9.1, wy, wz, 0.3, 2.4, 2.8)

# Flanking Urban Mid-Rise Towers along Sakurada-dori to frame Tokyo Tower dead-center!
canyon_specs = [
    (-32, -845, 22, 34, 48), (-34, -770, 24, 38, 62), (-30, -680, 20, 36, 44), (-32, -570, 22, 42, 56),
    ( 34, -745, 22, 34, 58), ( 32, -650, 20, 36, 46), ( 34, -540, 24, 38, 52),
]
for bx, by, bw, bd, bh in canyon_specs:
    add_box(bm_mid, bx, by, bh * 0.5, bw, bd, bh)
    add_box(bm_roof_eq, bx, by, bh + 2.2, bw * 0.45, bd * 0.45, 4.4)
    # Warm glowing ground-floor storefront strip
    sx_edge = bx + (bw * 0.5 + 0.15) * (1 if bx < 0 else -1)
    add_box(bm_warm_win, sx_edge, by, 3.0, 0.25, bd * 0.78, 3.6)

finalize_bm(bm_cool,       "TT_CityCool",  MATS["city_cool"])
finalize_bm(bm_warm,       "TT_CityWarm",  MATS["city_warm"])
finalize_bm(bm_mid,        "TT_CityMid",   MATS["city_mid"])
finalize_bm(bm_roof_eq,    "TT_RoofEquip", MATS["roof_equip"])
finalize_bm(bm_euro_cream, "TT_EuroCream", MATS["euro_cream"])
finalize_bm(bm_euro_roof,  "TT_EuroRoof",  MATS["euro_roof"])
finalize_bm(bm_warm_win,   "TT_WarmWin",   MATS["warm_win"])
print(f"EXTRUDED_MINATO_BUILDINGS: {len(selected_bldgs)} (with high-craft rooftop detailing)")

# ============================================================================
# 2. HERO #1 — TOKYO TOWER 332.9M (MUSEUM-GRADE STRUCTURAL SCULPT!)
# ============================================================================
bm_tt_red   = bmesh.new()
bm_tt_white = bmesh.new()
bm_tt_core  = bmesh.new()
bm_tt_ft    = bmesh.new()
bm_tt_glass = bmesh.new()
bm_tt_neon  = bmesh.new()
bm_tt_beac  = bmesh.new()

def tt_half_width(z):
    """Exact hyperbolic Eiffel-style silhouette of Tokyo Tower: 42m half-span at base -> 11.2m at 150m -> 5.6m at 250m -> 1.1m at 332.9m"""
    if z <= 150.0:
        t = z / 150.0
        return 42.0 * ((1.0 - t) ** 1.72) + 11.2 * t
    elif z <= 250.0:
        t = (z - 150.0) / 100.0
        return 11.2 * (1.0 - t) + 5.6 * t
    else:
        t = min(1.0, (z - 250.0) / 82.9)
        return 5.6 * (1.0 - t) + 1.0 * t

def is_red_band(z_mid):
    # Official 7 alternating International Orange & Pure White aviation bands!
    if z_mid < 55.0:  return True
    if z_mid < 105.0: return False
    if z_mid < 150.0: return True
    if z_mid < 198.0: return False
    if z_mid < 248.0: return True
    if z_mid < 292.0: return False
    return True

# --- 2A. FootTown 4-Story Complex + Rooftop RF + Forecourt Plaza (0 -> 18.5m) ---
# Stepped stone & red-brick plaza base around the 4 massive concrete pier footings
add_box(bm_plaza, 0, 0, 0.55, 104.0, 104.0, 1.1)
add_box(bm_brick, 0, 0, 1.15,  94.0,  94.0, 0.25)
# 4 Massive Concrete Footing Pedestals anchored at the 4 corners!
for sx, sy in ((-1,-1), (1,-1), (1,1), (-1,1)):
    add_box(bm_tt_ft, sx * 42.0, sy * 42.0, 3.0, 11.5, 11.5, 6.0)
# Main 4-story FootTown Building tucked cleanly inside the 4 tower legs
add_box(bm_tt_ft, 0, 0, 8.6, 52.0, 52.0, 15.2)
# Stepped horizontal floor cornice ledges + recessed glazed storefront ribbons (1F-4F)
for fz in (4.2, 8.0, 11.8, 15.6):
    add_box(bm_tt_ft, 0, 0, fz, 53.6, 53.6, 0.65)
for fz in (2.6, 6.1, 9.9, 13.7):
    add_box(bm_tt_glass, 0, 0, fz, 52.4, 48.0, 2.2)
    add_box(bm_tt_glass, 0, 0, fz, 48.0, 52.4, 2.2)
# Rooftop RF terrace parapet + entrance canopy on East/SE plaza side
add_box(bm_tt_ft, 0, 0, 16.9, 53.0, 53.0, 1.3)
add_box(bm_tt_red, 29.5, 0, 5.4, 9.5, 24.0, 0.9)   # Signature International Orange Entrance Canopy!
add_box(bm_tt_white, 34.4, 0, 5.5, 0.35, 18.0, 1.1) # Illuminated TOKYO TOWER Entrance Marquee Facia!
# FootTown Ground Entrance Walkable Details: grand granite steps, ticket kiosk, planters & warm plaza bollards!
for st_i in range(4):
    add_box(bm_plaza, 34.0 + st_i * 1.4, 0, 0.35 + (3 - st_i) * 0.22, 2.2, 26.0, 0.45)
add_box(bm_tt_ft, 34.5, -16.5, 2.2, 5.2, 7.0, 4.4)  # Plaza Ticket Booth Kiosk
add_box(bm_tt_red, 34.5, -16.5, 4.6, 5.8, 7.6, 0.5)
for by_p in (-22, -16, -10, 10, 16, 22):
    add_box(bm_lamp_pole, 42.0, by_p, 0.65, 0.35, 0.35, 1.3)
    add_box(bm_sodium,    42.0, by_p, 1.35, 0.30, 0.30, 0.25)
add_box(bm_tt_ft, 0, 0, 18.2, 22.0, 22.0, 2.4)    # RF rooftop mechanical pavilion

# --- 2B. Sweeping 4-Legged Hyperboloid Steel Lattice (Blueprint-Slender Lacework 0 -> 308m) ---
Z_LEVELS = [
    0, 9, 18, 28, 38, 48, 58, 69, 80, 92, 105, 116, 128, 140, 150,
    162, 174, 186, 198, 210, 222, 234, 246, 258, 270, 282, 292, 302, 312
]
CORNERS = [(-1, -1), (1, -1), (1, 1), (-1, 1)]

for iz in range(len(Z_LEVELS) - 1):
    z0, z1 = Z_LEVELS[iz], Z_LEVELS[iz + 1]
    z_mid = (z0 + z1) * 0.5
    bm = bm_tt_red if is_red_band(z_mid) else bm_tt_white
    w0, w1 = tt_half_width(z0), tt_half_width(z1)
    # Blueprint-accurate slender steel girder radii (crisp Eiffel lacework, NOT chunky!)
    r_leg = 0.98 if z0 < 52 else (0.72 if z0 < 145 else (0.50 if z0 < 248 else 0.30))
    r_brace = r_leg * 0.44

    # 4 corner sweeping mega-legs (bundled 3D box-truss chord below 140m)
    for sx, sy in CORNERS:
        p0 = (sx * w0, sy * w0, z0)
        p1 = (sx * w1, sy * w1, z1)
        add_strut(bm, p0, p1, r_leg)
        if z0 < 140.0:
            off0 = 2.6 if z0 < 52 else 1.8
            off1 = 2.4 if z1 < 52 else 1.6
            q0 = (sx * (w0 - off0), sy * (w0 - off0), z0)
            q1 = (sx * (w1 - off1), sy * (w1 - off1), z1)
            add_strut(bm, q0, q1, r_leg * 0.56)
            add_strut(bm, p0, q1, r_brace * 0.68)
            add_strut(bm, q0, p1, r_brace * 0.68)

    # Above 38m: Multi-Bay K-Bracing & Diamond X-Bracing on all 4 faces!
    if z0 >= 38.0:
        n_bays = 4 if z0 < 78.0 else (3 if z0 < 116.0 else (2 if z0 < 150.0 else 1))
        for fi in range(4):
            cA, cB = CORNERS[fi], CORNERS[(fi + 1) % 4]
            A0 = Vector((cA[0] * w0, cA[1] * w0, z0))
            B0 = Vector((cB[0] * w0, cB[1] * w0, z0))
            A1 = Vector((cA[0] * w1, cA[1] * w1, z1))
            B1 = Vector((cB[0] * w1, cB[1] * w1, z1))
            add_strut(bm, A0, B0, r_brace * 1.02)
            add_strut(bm, A1, B1, r_brace * 1.02)
            for bi in range(n_bays):
                u0 = bi / n_bays
                u1 = (bi + 1) / n_bays
                p00 = A0.lerp(B0, u0); p10 = A0.lerp(B0, u1)
                p01 = A1.lerp(B1, u0); p11 = A1.lerp(B1, u1)
                add_strut(bm, p00, p11, r_brace * 0.80)
                add_strut(bm, p10, p01, r_brace * 0.80)
                if bi > 0:
                    add_strut(bm, p00, p01, r_brace * 0.65)

# Smooth 12-Segment Curved Parabolic Steel Arch Portals on all 4 faces (z=18 -> 38m)!
ARCH_SEGS = 12
w_arch_top = tt_half_width(38.0)
for fi in range(4):
    cA, cB = CORNERS[fi], CORNERS[(fi + 1) % 4]
    prev_pt = None
    for si in range(ARCH_SEGS + 1):
        u = si / ARCH_SEGS
        arch_z = 18.0 + 18.5 * (1.0 - (2.0 * u - 1.0) ** 2)
        w_cur = tt_half_width(arch_z)
        px = (cA[0] * (1.0 - u) + cB[0] * u) * w_cur
        py = (cA[1] * (1.0 - u) + cB[1] * u) * w_cur
        cur_pt = (px, py, arch_z)
        if prev_pt is not None:
            add_strut(bm_tt_red, prev_pt, cur_pt, 0.72)
        if 0 < si < ARCH_SEGS:
            top_pt = ((cA[0] * (1.0 - u) + cB[0] * u) * w_arch_top,
                      (cA[1] * (1.0 - u) + cB[1] * u) * w_arch_top, 38.0)
            add_strut(bm_tt_red, cur_pt, top_pt, 0.34)
        prev_pt = cur_pt

# Iconic 600-Step Open-Air Exterior Staircase Spine climbing SE face from FootTown RF (17m) -> 150m Main Deck!
for iz_s in range(18, 144, 7):
    ws0, ws1 = tt_half_width(iz_s) * 0.72, tt_half_width(iz_s + 7) * 0.72
    bm_st = bm_tt_red if is_red_band(iz_s + 3.5) else bm_tt_white
    add_strut(bm_st, (ws0, -ws0 * 0.35, iz_s), (ws1, -ws1 * 0.35, iz_s + 7), 0.52)

# Slender Open-Frame Interior Elevator Shaft (NOT a thick solid block — lets lacework silhouette breathe!)
add_box(bm_tt_core, 0, 0, 84.0,  4.8, 4.8, 134.0)
add_box(bm_tt_core, 0, 0, 200.0, 3.6, 3.6,  96.0)
for gz in range(36, 245, 16):
    hw_in = tt_half_width(gz) * 0.50
    for fi in range(4):
        cA, cB = CORNERS[fi], CORNERS[(fi + 1) % 4]
        add_strut(bm_tt_red, (cA[0]*hw_in, cA[1]*hw_in, gz), (cB[0]*hw_in, cB[1]*hw_in, gz), 0.32)

# Mounted Microwave Relay Dishes on upper lattice (visible in Photo 2!)
for dz, dang in ((176, 0.3), (188, 1.9), (204, 3.5), (218, 5.0), (232, 0.9)):
    dw = tt_half_width(dz) + 1.4
    dx, dy = math.cos(dang) * dw, math.sin(dang) * dw
    add_cyl(bm_tt_white, dx, dy, dz, 1.55, 1.55, 0.85, segs=10, rot_x=math.pi / 2, rot_z=dang)

# --- 2C. 150m MAIN DECK (Crisp 36-Mullion 2-Tier Panoramic Observation Hall + Tapered Under-Collar!) ---
# Lower flared steel support collar & 16 diagonal cantilever brackets (139 -> 145.5m)
w_col0, w_col1 = tt_half_width(139.0), 15.6
for fi in range(4):
    cA, cB = CORNERS[fi], CORNERS[(fi + 1) % 4]
    for u in (0.12, 0.37, 0.63, 0.88):
        p_bot = ((cA[0]*(1-u)+cB[0]*u)*w_col0, (cA[1]*(1-u)+cB[1]*u)*w_col0, 139.0)
        p_top = ((cA[0]*(1-u)+cB[0]*u)*w_col1, (cA[1]*(1-u)+cB[1]*u)*w_col1, 145.5)
        add_strut(bm_tt_red, p_bot, p_top, 0.42)
# Chamfered lower deck floor slab + tapered fascia
add_chamfered_prism(bm_tt_white, 0, 0, 145.0, 147.0, 16.2, 16.2, 3.4)
# Recessed dark panoramic glass curtain wall
add_chamfered_prism(bm_tt_glass, 0, 0, 147.0, 155.2, 17.0, 17.0, 3.5)
# 36 Fine Vertical Steel Window Mullions wrapping all 4 faces (crisp architectural scale!)
for side in (-1, 1):
    for m_off in (-12.5, -9.5, -6.5, -3.5, -0.5, 2.5, 5.5, 8.5, 11.5):
        add_box(bm_tt_white, m_off, side * 17.15, 151.1, 0.28, 0.36, 8.4)
        add_box(bm_tt_white, side * 17.15, m_off, 151.1, 0.36, 0.28, 8.4)
# Horizontal mid-deck spandrel + delicate thin ice-white LED perimeter rim
add_chamfered_prism(bm_tt_white, 0, 0, 150.7, 151.5, 17.4, 17.4, 3.6)
add_chamfered_prism(bm_tt_neon,  0, 0, 155.1, 155.8, 17.7, 17.7, 3.7)
# Overhanging crisp roof slab + fine parapet rail
add_chamfered_prism(bm_tt_white, 0, 0, 155.8, 157.8, 18.0, 18.0, 3.8)
add_chamfered_prism(bm_tt_core,  0, 0, 157.8, 158.6, 17.2, 17.2, 3.6)

# --- 2D. 250m TOP DECK (Sleek Chamfered Dark-Framed Observation Pod + Under-Collar!) ---
add_chamfered_prism(bm_tt_white, 0, 0, 245.2, 247.2, 8.2, 8.2, 2.0)
add_chamfered_prism(bm_tt_glass, 0, 0, 247.2, 253.6, 8.9, 8.9, 2.2)
for side in (-1, 1):
    for m_off in (-5.5, -2.8, 0.0, 2.8, 5.5):
        add_box(bm_tt_white, m_off, side * 9.0, 250.4, 0.26, 0.30, 6.5)
        add_box(bm_tt_white, side * 9.0, m_off, 250.4, 0.30, 0.26, 6.5)
add_chamfered_prism(bm_tt_white, 0, 0, 253.6, 255.8, 8.7, 8.7, 2.1)

# --- 2E. Detailed Multi-Stage Broadcast Antenna Mast, Equipment Rings & Beacon (256 -> 332.9m) ---
for rz_ring, rad_r in ((268.0, 5.2), (282.0, 4.2), (296.0, 3.2)):
    add_chamfered_prism(bm_tt_white, 0, 0, rz_ring, rz_ring + 1.2, rad_r, rad_r, 1.0)
add_cyl(bm_tt_red,   0, 0, 314.0, 1.25, 0.88, 12.0, segs=10)
add_cyl(bm_tt_white, 0, 0, 322.5, 0.85, 0.56,  6.5, segs=10)
add_cyl(bm_tt_red,   0, 0, 329.2, 0.52, 0.18,  7.4, segs=10)
bmesh.ops.create_uvsphere(bm_tt_beac, u_segments=10, v_segments=8, radius=1.6, matrix=Matrix.Translation((0, 0, 333.2)))

finalize_bm(bm_tt_red,   "TT_TowerRed",    MATS["tt_red"])
finalize_bm(bm_tt_white, "TT_TowerWhite",  MATS["tt_white"])
finalize_bm(bm_tt_core,  "TT_CoreDark",    MATS["tt_core"])
finalize_bm(bm_tt_ft,    "TT_FootTown",    MATS["tt_foottown"])
finalize_bm(bm_tt_glass, "TT_DeckGlass",   MATS["tt_glass"])
finalize_bm(bm_tt_neon,  "TT_DeckNeon",    MATS["tt_neon"])
finalize_bm(bm_tt_beac,  "TT_BeaconRed",   MATS["tt_beacon"], smooth=True)

# ============================================================================
# 3. HERO MINATO-KU SKYSCRAPERS (Azabudai 325m, Roppongi 238m, Toranomon 266m, Prince Park 104m!)
# ============================================================================
bm_hg, bm_hf, bm_hd, bm_hc = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()

# --- 3A. Azabudai Hills Mori JP Tower (325m — Pelli Clarke Lotus Petal Crown + Heatherwick Garden Podium!) ---
ax, ay = AZABUDAI_XY
# Tapering chamfered glass tower shaft (0 -> 304m)
add_chamfered_prism(bm_hg, ax, ay,   0.0, 120.0, 29.0, 26.0, 5.5)
add_chamfered_prism(bm_hg, ax, ay, 120.0, 230.0, 27.2, 24.4, 5.2)
add_chamfered_prism(bm_hg, ax, ay, 230.0, 304.0, 25.0, 22.4, 4.8)
# Central pearl-gray vertical louver fin spines on all 4 facades
for off in (-7.5, -2.5, 2.5, 7.5):
    add_box(bm_hf, ax + off, ay + 25.2, 152.0, 1.1, 1.4, 302.0)
    add_box(bm_hf, ax + off, ay - 25.2, 152.0, 1.1, 1.4, 302.0)
    add_box(bm_hf, ax + 27.6, ay + off, 152.0, 1.4, 1.1, 302.0)
    add_box(bm_hf, ax - 27.6, ay + off, 152.0, 1.4, 1.1, 302.0)
# Iconic 4 Curved Flaring Glass "Lotus Petals" Crown (296 -> 325.2m)!
add_chamfered_prism(bm_hc, ax, ay, 296.0, 316.0, 21.0, 19.0, 4.5)
for px_s, py_s, ang_z in ((0, 23.0, 0), (0, -23.0, math.pi), (25.2, 0, -math.pi/2), (-25.2, 0, math.pi/2)):
    add_box(bm_hf, ax + px_s, ay + py_s, 312.5, 32.0, 2.2, 24.0, rot_z=ang_z)
    add_box(bm_hf, ax + px_s * 0.92, ay + py_s * 0.92, 322.0, 22.0, 2.0, 6.5, rot_z=ang_z)
# Heatherwick undulating green-roofed garden podium at base
add_box(bm_hf, ax + 34.0, ay - 22.0, 9.0, 48.0, 34.0, 18.0)
add_box(bm_park, ax + 34.0, ay - 22.0, 18.4, 46.0, 32.0, 1.2)

# --- 3B. Roppongi Hills Mori Tower (238m — Exact Silhouette on Left of Photo 1!) ---
rx, ry = ROPPONGI_XY
add_chamfered_prism(bm_hg, rx, ry, 0.0, 218.0, 34.0, 29.0, 7.5)
# Horizontal mechanical belt louvers
for bz in (68.0, 142.0, 214.0):
    add_chamfered_prism(bm_hd, rx, ry, bz, bz + 4.8, 34.6, 29.6, 7.6)
# Iconic stepped dark crown + twin angled rooftop fins (exact silhouette in Photo 1!)
add_chamfered_prism(bm_hd, rx, ry, 218.0, 234.0, 28.5, 24.5, 6.0)
add_box(bm_hc, rx, ry, 224.0, 48.0, 40.0, 6.0)
add_box(bm_hd, rx - 21.0, ry, 236.5, 8.0, 38.0, 7.0)
add_box(bm_hd, rx + 21.0, ry, 236.5, 8.0, 38.0, 7.0)

# --- 3C. Toranomon Hills Station Tower (266m) ---
tx, ty = TORANOMON_XY
add_chamfered_prism(bm_hg, tx, ty,   0.0, 195.0, 24.5, 22.5, 3.0)
add_chamfered_prism(bm_hg, tx, ty, 195.0, 256.0, 22.0, 20.5, 2.8)
add_chamfered_prism(bm_hc, tx, ty, 256.0, 266.0, 21.5, 19.5, 2.8)

# --- 3D. The Prince Park Tower Tokyo (104.4m, Kenzo Tange — right beside Zojo-ji, ZERO Z-fighting!) ---
px, py = PRINCE_PARK_XY
add_chamfered_prism(bm_hg, px, py,  0.0,  98.0, 18.2, 14.4, 4.4)
add_chamfered_prism(bm_hf, px, py,  0.0,   4.2, 19.0, 15.2, 4.6)
add_chamfered_prism(bm_hf, px, py, 98.0, 104.4, 16.5, 12.8, 3.8)
add_box(bm_hd, px, py, 105.6, 12.0, 9.0, 2.4)  # Rooftop mechanical crown

# --- 3E. World Trade Center Building South Tower (197m — Right Mid-Ground Centerpiece in Reference Photo!) ---
wx, wy = WTC_SOUTH_XY
add_box(bm_hg, wx, wy, 88.0, 48.0, 66.0, 176.0)
# Signature crisp horizontal louvered mechanical top crown (176 -> 198m — exact horizontal stripe silhouette!)
add_box(bm_hd, wx, wy, 187.0, 47.0, 65.0, 22.0)
for lz in (178.0, 181.2, 184.4, 187.6, 190.8, 194.0, 197.2):
    add_box(bm_hf, wx, wy, lz, 48.8, 66.8, 1.1)

# --- 3F. Nihon Seimei Hamamatsucho Crea Tower (156m — Slender Dark Glass Tower beside WTC!) ---
crx, cry = CREA_TOWER_XY
add_chamfered_prism(bm_hg, crx, cry,   0.0, 148.0, 21.0, 19.0, 2.5)
add_chamfered_prism(bm_hd, crx, cry, 148.0, 156.0, 20.5, 18.5, 2.5)
add_box(bm_hc, crx, cry, 156.4, 38.0, 34.0, 1.2)

# --- 3G. Shiba Park Building ("Gunkan Building" 军舰大楼, 62m — Wide Horizontal Landmark behind Zojo-ji!) ---
sbx, sby = SHIBA_PARK_XY
add_box(bm_hg, sbx, sby, 29.0, 34.0, 88.0, 58.0)
add_box(bm_hd, sbx, sby, 60.0, 35.0, 89.0, 4.2)
for rib_y in (-34, -17, 0, 17, 34):
    add_box(bm_hf, sbx, sby + rib_y, 30.0, 36.2, 2.2, 60.0)
# Rooftop mechanical bays & twin HVAC chillers on Gunkan Building
add_box(bm_hd, sbx, sby - 18.0, 63.4, 18.0, 22.0, 3.0)
add_box(bm_hd, sbx, sby + 20.0, 63.2, 16.0, 18.0, 2.6)

# --- 3H. NEC Super Tower (180m — Famous Central Wind-Aperture Cutout Portal in Mita!) ---
nx, ny = NEC_TOWER_XY
# Lower broad base (0 -> 52m)
add_box(bm_hf, nx, ny, 26.0, 52.0, 44.0, 52.0)
add_box(bm_hg, nx, ny, 26.0, 53.0, 38.0, 48.0)
# Iconic open central wind-aperture portal (52 -> 72m): left & right side legs with empty center sky hole!
add_box(bm_hf, nx - 19.0, ny, 62.0, 12.0, 40.0, 20.0)
add_box(bm_hf, nx + 19.0, ny, 62.0, 12.0, 40.0, 20.0)
# Upper sleek stepped tower (72 -> 180m)
add_box(bm_hg, nx, ny, 122.0, 44.0, 32.0, 100.0)
add_box(bm_hf, nx, ny, 176.0, 40.0, 28.0, 8.0)

# --- 3I. Tokyo Prince Hotel (45m — Crisp Pale-Cream Modernist Slab left-behind Tokyo Tower + Rich Rooftop!) ---
tpx, tpy = TOKYO_PR_XY
add_box(bm_hf, tpx, tpy, 22.0, 24.0, 96.0, 44.0)
for flz in (7.0, 13.0, 19.0, 25.0, 31.0, 37.0):
    add_box(bm_hg, tpx, tpy, flz, 24.8, 92.0, 2.6)
# Perimeter parapet coping + twin mechanical penthouses + HVAC chillers + rooftop helipad!
add_box(bm_hd, tpx - 11.6, tpy, 44.7, 0.8, 96.0, 1.4)
add_box(bm_hd, tpx + 11.6, tpy, 44.7, 0.8, 96.0, 1.4)
add_box(bm_hd, tpx, tpy - 47.6, 44.7, 24.0, 0.8, 1.4)
add_box(bm_hd, tpx, tpy + 47.6, 44.7, 24.0, 0.8, 1.4)
add_box(bm_hf, tpx, tpy - 16.0, 46.0, 15.0, 24.0, 4.0)
add_box(bm_hd, tpx, tpy - 16.0, 48.4, 13.0, 20.0, 0.9)
add_box(bm_hd, tpx, tpy + 14.0, 45.6, 12.0, 14.0, 3.2)
for cy_ac in (-34.0, -30.0, 28.0, 33.0, 38.0):
    add_box(bm_hd, tpx - 4.0, tpy + cy_ac, 45.2, 4.2, 3.0, 2.2)
    add_box(bm_hf, tpx + 4.0, tpy + cy_ac, 45.0, 3.6, 2.8, 1.8)
add_cyl(bm_road,  tpx, tpy + 2.0, 44.2, 5.8, 5.8, 0.4, segs=16)
add_cyl(bm_hd,    tpx, tpy + 2.0, 44.45, 4.9, 4.9, 0.12, segs=16)
add_box(bm_marks, tpx - 1.4, tpy + 2.0, 44.55, 0.55, 4.0, 0.12)
add_box(bm_marks, tpx + 1.4, tpy + 2.0, 44.55, 0.55, 4.0, 0.12)
add_box(bm_marks, tpx,       tpy + 2.0, 44.55, 2.8,  0.55, 0.12)

# --- 3I-B. Foreground Azabudai Cultural Hall with Glass Dome & Warm Gallery (Bottom-Center of Reference Photo!) ---
chx, chy = -255.0, -95.0
add_box(bm_hf, chx, chy, 13.0, 52.0, 42.0, 26.0)
add_box(bm_hf, chx, chy, 28.0, 44.0, 34.0, 6.0)
add_cyl(bm_hg, chx, chy, 33.0, 14.5, 8.0, 6.5, segs=12)  # Signature greenish glass dome!
add_box(bm_hc, chx - 26.2, chy, 9.5, 0.5, 34.0, 8.0)     # Warm golden illuminated 2-story gallery windows!

# --- 3J. Holland Hills Mori Tower (106m — Stepped Glass Tower North of Tokyo Tower!) ---
hx, hy = HOLLAND_XY
add_chamfered_prism(bm_hg, hx, hy,  0.0,  78.0, 20.0, 18.0, 3.0)
add_chamfered_prism(bm_hg, hx, hy, 78.0, 103.0, 16.5, 15.0, 2.5)
add_chamfered_prism(bm_hd, hx, hy, 103.0, 106.5, 15.0, 13.5, 2.0)

# --- 3K. Atago Green Hills Mori Tower (187m — Iconic Tapering Lotus-Bud Silhouette in Right Red Box!) ---
agx, agy = ATAGO_MORI_XY
add_chamfered_prism(bm_hg, agx, agy,   0.0, 145.0, 23.0, 21.0, 5.5)
add_chamfered_prism(bm_hg, agx, agy, 145.0, 175.0, 19.5, 17.5, 5.0)
add_chamfered_prism(bm_hf, agx, agy, 175.0, 187.0, 15.0, 13.5, 4.0)
for rib_a in (-12, 0, 12):
    add_box(bm_hf, agx + rib_a, agy + 21.2, 88.0, 1.2, 1.2, 176.0)
    add_box(bm_hf, agx + rib_a, agy - 21.2, 88.0, 1.2, 1.2, 176.0)

# --- 3L. Kamiyacho Trust Tower (180m) & Azabudai Hills Residence A (237m) ---
kmx, kmy = KAMIYACHO_XY
add_chamfered_prism(bm_hg, kmx, kmy,   0.0, 170.0, 24.0, 20.0, 3.0)
add_chamfered_prism(bm_hd, kmx, kmy, 170.0, 180.0, 23.0, 19.0, 3.0)
add_box(bm_hc, kmx, kmy, 180.5, 42.0, 34.0, 1.4)

rax, ray = AZABU_RES_A_XY
add_chamfered_prism(bm_hg, rax, ray,   0.0, 224.0, 21.0, 20.0, 4.0)
add_chamfered_prism(bm_hf, rax, ray, 224.0, 237.0, 19.0, 18.0, 4.0)
add_box(bm_hc, rax, ray, 237.5, 34.0, 32.0, 1.4)

finalize_bm(bm_hg, "TT_HeroGlass", MATS["hero_glass"])
finalize_bm(bm_hf, "TT_HeroFin",   MATS["hero_fin"])
finalize_bm(bm_hd, "TT_HeroDark",  MATS["hero_dark"])
finalize_bm(bm_hc, "TT_HeroCrown", MATS["hero_gold"])

# ============================================================================
# 4. MUSEUM-GRADE ZOJO-JI TEMPLE COMPLEX (增上寺大殿 + 唐破风 + 大阶梯 + 参道石灯笼 + 三解脱门!)
# ============================================================================
bm_zr, bm_zw, bm_zrf, bm_zg, bm_z_glow = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
zx, zy = ZOJOJI_XY

# Refined Temple Precinct: dark-bordered gravel courtyard + raised granite Sando ceremonial path (NO bare giant slab!)
add_box(bm_sidewalk, zx + 24.0, zy, 0.45, 134.0, 96.0, 0.9)      # Pale raked gravel temple yard
add_box(bm_plaza,    zx + 62.0, zy - 3.0, 0.95, 92.0, 14.0, 0.25) # Central granite Sando walkway (参道)
# Stepping stone paving border strips along the Sando approach
add_box(bm_zrf, zx + 62.0, zy - 10.2, 1.02, 92.0, 0.65, 0.22)
add_box(bm_zrf, zx + 62.0, zy +  4.2, 1.02, 92.0, 0.65, 0.22)
# Low perimeter temple enclosure stone wall (築地塀) with tiled coping around north & south edges
add_box(bm_plaza, zx + 26.0, zy + 47.5, 1.8, 128.0, 1.2, 2.4)
add_box(bm_plaza, zx + 26.0, zy - 47.5, 1.8, 128.0, 1.2, 2.4)
add_box(bm_zrf,   zx + 26.0, zy + 47.5, 3.2, 129.0, 1.8, 0.5)
add_box(bm_zrf,   zx + 26.0, zy - 47.5, 3.2, 129.0, 1.8, 0.5)
# West sanctuary garden retaining wall behind Daikonden
add_box(bm_plaza, zx - 38.0, zy, 1.8, 1.2, 96.0, 2.4)
add_box(bm_zrf,   zx - 38.0, zy, 3.2, 1.8, 97.0, 0.5)

# 10 Carved Stone Lanterns (石灯籠) with warm candlelight lining the Sando approach!
for lx_off in (42.0, 56.0, 70.0, 84.0, 96.0):
    for ly_s in (-11.2, 5.2):
        lx, ly = zx + lx_off, zy + ly_s
        add_box(bm_plaza,  lx, ly, 1.2, 1.5, 1.5, 0.6)
        add_box(bm_plaza,  lx, ly, 2.1, 0.85, 0.85, 1.6)
        add_box(bm_sodium, lx, ly, 3.2, 0.72, 0.72, 0.78)  # Warm temple candle lantern box
        add_cyl(bm_zrf,    lx, ly, 3.95, 1.25, 0.18, 0.80, segs=4, rot_z=math.pi / 4)

# Central Bronze Incense Burner (常香炉) in front of Daikonden stairs
add_box(bm_plaza, zx + 38.0, zy - 3.0, 1.6, 4.4, 4.4, 1.3)
add_cyl(bm_zw,    zx + 38.0, zy - 3.0, 2.9, 1.5, 1.75, 1.45, segs=8)
add_box(bm_zg,    zx + 38.0, zy - 3.0, 3.7, 1.9, 1.9, 0.28)

def add_japanese_temple_roof(bm_r, bm_g, cx, cy, z_base, w, d, h, double_eave=True, with_karahafu=False, with_bells=True):
    """True smooth concave-curved lofted Japanese irimoya tiled roof + hip ridges + upturned eaves + wind-bells + golden shibi!"""
    def loft_curve(z0, w0, d0, hh, flare=1.24, add_bells=False):
        rings = []
        segs = 8
        for i in range(segs + 1):
            t = i / segs
            curve = (1.0 - t) ** 1.52
            rw = w0 * (0.24 + (flare - 0.24) * curve) * 0.5
            rd = d0 * (0.08 + (flare - 0.08) * curve) * 0.5
            rz = z0 + hh * t
            z_corner = rz + (1.05 if i == 0 else (0.45 if i == 1 else 0.0))
            ring = [
                bm_r.verts.new((cx - rw, cy - rd, z_corner)),
                bm_r.verts.new((cx + rw, cy - rd, z_corner)),
                bm_r.verts.new((cx + rw, cy + rd, z_corner)),
                bm_r.verts.new((cx - rw, cy + rd, z_corner)),
            ]
            rings.append(ring)
        for i in range(segs):
            r0, r1 = rings[i], rings[i + 1]
            for k in range(4):
                kn = (k + 1) % 4
                try: bm_r.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
                except ValueError: pass
        try: bm_r.faces.new(rings[-1])
        except ValueError: pass
        # Sculpted diagonal corner hip-ridge tiles (隅棟) & upturned corner finials + hanging bronze wind-bells (風鐸)!
        for k in range(4):
            for i in range(segs):
                add_strut(bm_r, rings[i][k].co, rings[i + 1][k].co, 0.36 if i < 2 else 0.28)
            if add_bells:
                c_pt = rings[0][k].co
                add_cyl(bm_g, c_pt.x, c_pt.y, c_pt.z - 0.85, 0.24, 0.14, 0.72, segs=6)

    if double_eave:
        loft_curve(z_base, w * 1.08, d * 1.08, 3.2, flare=1.26, add_bells=with_bells)
        z_up = z_base + 5.2
    else:
        z_up = z_base
    loft_curve(z_up, w, d, h, flare=1.26, add_bells=with_bells)
    # Main tiled ridge beam (大棟) + raised tile tiers + twin golden shibi ornaments + Tokugawa gold crest!
    add_box(bm_r, cx, cy, z_up + h + 0.65, w * 0.36, d * 0.11, 1.45)
    add_box(bm_r, cx, cy, z_up + h + 1.45, w * 0.34, d * 0.08, 0.55)
    add_box(bm_g, cx - w * 0.18, cy, z_up + h + 1.75, 1.15, 1.15, 2.45)
    add_box(bm_g, cx + w * 0.18, cy, z_up + h + 1.75, 1.15, 1.15, 2.45)
    add_box(bm_g, cx, cy, z_up + h + 1.75, 2.6, d * 0.12, 0.85)
    # Ornate front curved entrance gable porch (唐破風) on East side facing Sando!
    if with_karahafu:
        add_box(bm_zw, cx + w * 0.56, cy, z_base - 1.1, 7.6, 13.6, 2.4)
        loft_curve(z_base - 0.1, 8.8, 15.6, 4.4, flare=1.20, add_bells=False)
        add_box(bm_g, cx + w * 0.56 + 4.5, cy, z_base + 1.85, 0.55, 5.6, 1.25)
        add_box(bm_g, cx + w * 0.56 + 4.7, cy, z_base + 3.2, 0.45, 1.4, 1.6)  # Gilded Gekyo gable pendant (懸魚)

# --- Daikonden Main Hall (增上寺大殿 — Grand Stairs + 24 Pillars + Stone Bases + Veranda + Rafters + Lattice Shoji!) ---
add_box(bm_plaza, zx, zy, 2.6, 56.0, 40.0, 3.6)
for si in range(7):
    add_box(bm_plaza, zx + 28.0 + si * 1.15, zy, 0.8 + (6 - si) * 0.52, 1.3, 18.0, 0.55)
add_box(bm_plaza, zx + 31.5, zy - 9.4, 2.8, 8.5, 0.9, 1.8)
add_box(bm_plaza, zx + 31.5, zy + 9.4, 2.8, 8.5, 0.9, 1.8)
add_box(bm_zg,    zx + 35.4, zy - 9.4, 3.9, 0.65, 0.65, 0.7)
add_box(bm_zg,    zx + 35.4, zy + 9.4, 3.9, 0.65, 0.65, 0.7)
# Dark hinoki timber sanctuary core + warm backlit shoji lattice doors (障子) + gold inscription board
add_box(bm_zw,     zx, zy, 10.0, 44.0, 30.0, 11.6)
add_box(bm_z_glow, zx + 22.15, zy, 8.8, 0.35, 14.4, 6.2)
for gy_bar in (-6.0, -3.6, -1.2, 1.2, 3.6, 6.0):
    add_box(bm_zw, zx + 22.35, zy + gy_bar, 8.8, 0.24, 0.24, 6.4)
for gz_bar in (6.8, 8.8, 10.8):
    add_box(bm_zw, zx + 22.35, zy, gz_bar, 0.24, 14.6, 0.22)
add_box(bm_zg,     zx + 22.45, zy, 13.0, 0.38, 6.8, 1.7)
add_box(bm_zw,     zx + 22.58, zy, 13.0, 0.20, 5.8, 1.15)
# 24 Carved Vermilion Colonnade Pillars + Stone Pillar Bases (礎石) + Brackets (斗組) + Veranda Railings (高欄)!
for py_c in (-16.0, -10.5, -5.0, 0.0, 5.0, 10.5, 16.0):
    for sx_p in (24.5, -24.5):
        add_box(bm_plaza, zx + sx_p, zy + py_c, 4.55, 1.45, 1.45, 0.55)
        add_cyl(bm_zr,    zx + sx_p, zy + py_c, 10.2, 0.65, 0.58, 11.2, segs=10)
        add_box(bm_zw,    zx + sx_p, zy + py_c, 15.2, 1.85, 1.85, 1.15)  # Carved bracket capital (斗組)
for px_c in (-16.0, -8.0, 0.0, 8.0, 16.0):
    for sy_p in (16.5, -16.5):
        add_box(bm_plaza, zx + px_c, zy + sy_p, 4.55, 1.45, 1.45, 0.55)
        add_cyl(bm_zr,    zx + px_c, zy + sy_p, 10.2, 0.65, 0.58, 11.2, segs=10)
        add_box(bm_zw,    zx + px_c, zy + sy_p, 15.2, 1.85, 1.85, 1.15)
# Horizontal tie-beams (貫) + wrap-around vermilion veranda balustrade with golden giboshi posts!
add_box(bm_zr, zx + 24.5, zy, 13.8, 0.65, 33.5, 0.75)
add_box(bm_zr, zx - 24.5, zy, 13.8, 0.65, 33.5, 0.75)
add_box(bm_zr, zx, zy + 17.6, 5.4, 52.0, 0.48, 1.35)
add_box(bm_zr, zx, zy - 17.6, 5.4, 52.0, 0.48, 1.35)
for gx_g in (-24.5, -12.0, 0.0, 12.0, 24.5):
    add_box(bm_zg, zx + gx_g, zy + 17.6, 6.25, 0.52, 0.52, 0.55)
    add_box(bm_zg, zx + gx_g, zy - 17.6, 6.25, 0.52, 0.52, 0.55)
for ly_l in (-7.5, -2.5, 2.5, 7.5):
    add_cyl(bm_sodium, zx + 25.4, zy + ly_l, 12.2, 0.52, 0.52, 1.45, segs=8)
# Upper clerestory crimson bracket frieze + 44 exposed wooden rafter tails (垂木) + sweeping double-eave roof!
add_box(bm_zr, zx, zy, 15.6, 48.0, 34.0, 2.2)
for ry_t in range(-15, 16, 2):
    add_box(bm_zw, zx + 25.4, zy + ry_t, 15.2, 2.6, 0.36, 0.38)
    add_box(bm_zw, zx - 25.4, zy + ry_t, 15.2, 2.6, 0.36, 0.38)
for rx_t in range(-22, 23, 3):
    add_box(bm_zw, zx + rx_t, zy + 17.6, 15.2, 0.36, 2.6, 0.38)
    add_box(bm_zw, zx + rx_t, zy - 17.6, 15.2, 0.36, 2.6, 0.38)
add_japanese_temple_roof(bm_zrf, bm_zg, zx, zy, 15.4, 48.0, 34.0, 12.4, double_eave=True, with_karahafu=True, with_bells=True)

# Flanking Ankokuden (安国殿), Kyodo (経蔵), Bell Tower (鐘楼堂) & Chozuya (手水舎) framing the courtyard!
add_box(bm_plaza, zx - 4.0, zy - 40.0, 1.4, 26.0, 20.0, 1.4)
add_box(bm_zw,    zx - 4.0, zy - 40.0, 6.4, 23.0, 17.0, 8.8)
add_box(bm_z_glow, zx + 7.6, zy - 40.0, 5.8, 0.3, 6.4, 3.6)
add_box(bm_zr,    zx - 4.0, zy - 40.0, 9.6, 24.0, 18.0, 1.4)
add_japanese_temple_roof(bm_zrf, bm_zg, zx - 4.0, zy - 40.0, 10.4, 24.0, 18.0, 6.4, double_eave=False)

add_box(bm_plaza, zx + 4.0, zy + 40.0, 1.4, 24.0, 20.0, 1.4)
add_box(bm_zw,    zx + 4.0, zy + 40.0, 6.4, 21.0, 17.0, 8.8)
add_box(bm_z_glow, zx + 14.6, zy + 40.0, 5.8, 0.3, 6.0, 3.6)
add_box(bm_zr,    zx + 4.0, zy + 40.0, 9.6, 22.0, 18.0, 1.4)
add_japanese_temple_roof(bm_zrf, bm_zg, zx + 4.0, zy + 40.0, 10.4, 22.0, 18.0, 6.0, double_eave=False)

# Traditional Open Bell Tower (鐘楼堂) in SE corner of courtyard
bx_t, by_t = zx + 64.0, zy - 30.0
add_box(bm_plaza, bx_t, by_t, 1.6, 9.0, 9.0, 1.8)
for sx_b in (-3.2, 3.2):
    for sy_b in (-3.2, 3.2):
        add_cyl(bm_zw, bx_t + sx_b, by_t + sy_b, 5.2, 0.42, 0.38, 5.6, segs=6)
add_cyl(bm_zg, bx_t, by_t, 5.4, 1.35, 0.95, 2.6, segs=10)
add_japanese_temple_roof(bm_zrf, bm_zg, bx_t, by_t, 7.6, 9.5, 9.5, 4.2, double_eave=False)

# Traditional Water Purification Pavilion (手水舎 Chozuya) on NE side of Sando
cx_t, cy_t = zx + 66.0, zy + 22.0
add_box(bm_plaza, cx_t, cy_t, 1.2, 7.6, 5.8, 0.8)
add_box(bm_plaza, cx_t, cy_t, 2.2, 3.4, 1.8, 1.2)
for sx_c in (-2.6, 2.6):
    for sy_c in (-1.8, 1.8):
        add_cyl(bm_zw, cx_t + sx_c, cy_t + sy_c, 3.8, 0.28, 0.25, 4.2, segs=6)
add_japanese_temple_roof(bm_zrf, bm_zg, cx_t, cy_t, 5.6, 8.2, 6.4, 3.0, double_eave=False)

# --- MUSEUM-GRADE SANGEDATSUMON RED GATE (三解脱門 — 1622 Important Cultural Property!) ---
gx, gy = zx + 112.0, zy - 3.0
# Elevated granite gate terrace + 3-step entrance thresholds
add_box(bm_plaza, gx, gy, 0.95, 16.5, 31.0, 1.1)
add_box(bm_plaza, gx + 8.8, gy, 0.65, 1.4, 21.0, 0.55)
add_box(bm_plaza, gx - 8.8, gy, 0.65, 1.4, 21.0, 0.55)
# 1F: 12 massive fluted vermilion pillars + carved stone bases (礎石) + bracket capitals (斗組) + tie-beams (貫)!
for py_g in (-12.5, -4.5, 4.5, 12.5):
    for px_g in (-4.8, 0.0, 4.8):
        add_box(bm_plaza, gx + px_g, gy + py_g, 1.75, 1.55, 1.55, 0.55)
        add_cyl(bm_zr,    gx + px_g, gy + py_g, 5.2,  0.65, 0.58, 6.8, segs=10)
        add_box(bm_zw,    gx + px_g, gy + py_g, 8.5,  1.85, 1.85, 0.95)
# Horizontal beam lintels (虹梁) spanning the 3 open bays + dark timber side lattice panels
add_box(bm_zr, gx + 4.8, gy, 7.6, 0.72, 26.2, 0.85)
add_box(bm_zr, gx - 4.8, gy, 7.6, 0.72, 26.2, 0.85)
add_box(bm_zw, gx + 4.8, gy, 6.5, 0.45, 25.4, 0.42)
add_box(bm_zw, gx - 4.8, gy, 6.5, 0.45, 25.4, 0.42)
add_box(bm_zr, gx, gy - 12.5, 4.8, 10.2, 1.35, 6.6)
add_box(bm_zr, gx, gy + 12.5, 4.8, 10.2, 1.35, 6.6)
add_box(bm_zw, gx, gy - 12.5, 5.0,  7.4, 1.55, 3.8)
add_box(bm_zw, gx, gy + 12.5, 5.0,  7.4, 1.55, 3.8)
# Exposed wooden rafter tails (垂木) supporting the clean lower eave skirt (腰屋根, ZERO clipping!)
for ry_g in range(-13, 14, 2):
    add_box(bm_zw, gx + 6.4, gy + ry_g, 8.6, 3.2, 0.34, 0.36)
    add_box(bm_zw, gx - 6.4, gy + ry_g, 8.6, 3.2, 0.34, 0.36)
add_japanese_temple_roof(bm_zrf, bm_zg, gx, gy, 8.5, 15.2, 29.2, 2.7, double_eave=False, with_bells=True)

# 2F Upper Gallery Hall (11.2 -> 16.0m): Recessed Vermilion Pillars + Wrap-Around Balustrade (高欄) + Lattice Windows (連子窓)!
# Perimeter 2F veranda deck & ornate vermilion railing with golden giboshi posts!
add_box(bm_zw, gx, gy, 11.4, 12.6, 26.8, 0.55)
for sx_r in (-6.1, 6.1):
    add_box(bm_zr, gx + sx_r, gy, 12.35, 0.38, 26.8, 1.25)
    add_box(bm_zw, gx + sx_r, gy, 12.15, 0.44, 26.8, 0.25)
for sy_r in (-13.2, 13.2):
    add_box(bm_zr, gx, gy + sy_r, 12.35, 12.4, 0.38, 1.25)
for sy_p in (-13.2, -6.6, 0.0, 6.6, 13.2):
    add_box(bm_zg, gx + 6.1, gy + sy_p, 13.15, 0.48, 0.48, 0.52)
    add_box(bm_zg, gx - 6.1, gy + sy_p, 13.15, 0.48, 0.48, 0.52)
# 2F Recessed Sanctuary Hall with 10 vermilion pilasters + 5 framed lattice windows + warm central portal!
add_box(bm_zr, gx, gy, 13.8, 9.2, 23.2, 4.4)
for py_2 in (-11.2, -7.2, -3.2, 3.2, 7.2, 11.2):
    add_cyl(bm_zr, gx + 4.75, gy + py_2, 13.8, 0.45, 0.42, 4.6, segs=8)
    add_cyl(bm_zr, gx - 4.75, gy + py_2, 13.8, 0.45, 0.42, 4.6, segs=8)
# Traditional dark wooden lattice windows (連子窓) on East & West 2F facades
for wy_2 in (-9.2, -5.2, 5.2, 9.2):
    for sx_w in (4.72, -4.72):
        add_box(bm_zw, gx + sx_w, gy + wy_2, 13.8, 0.32, 2.6, 2.4)
        for mull in (-0.8, 0.0, 0.8):
            add_box(bm_zr, gx + sx_w + (0.14 if sx_w > 0 else -0.14), gy + wy_2 + mull, 13.8, 0.14, 0.14, 2.4)
# Central arched sanctuary balcony doorway + gilded framed "三縁山" temple plaque!
add_box(bm_zw,     gx + 4.72, gy, 13.6, 0.36, 4.4, 3.2)
add_box(bm_z_glow, gx + 4.86, gy, 13.4, 0.18, 2.6, 2.2)
add_box(bm_zg,     gx + 5.15, gy, 15.1, 0.35, 3.6, 2.5)  # Outer gilded plaque frame
add_box(bm_zw,     gx + 5.26, gy, 15.1, 0.22, 2.8, 1.8)  # Dark lacquered inner inscription board
add_box(bm_zg,     gx + 5.38, gy, 15.1, 0.12, 0.55, 1.35) # Vertical gold calligraphy glyph stroke
# Upper 2F bracket frieze + exposed rafter tails (垂木) + soaring curved upper irimoya roof!
add_box(bm_zw, gx, gy, 16.0, 10.6, 24.4, 0.85)
for ry_u in range(-12, 13, 2):
    add_box(bm_zw, gx + 6.0, gy + ry_u, 16.2, 2.8, 0.32, 0.34)
    add_box(bm_zw, gx - 6.0, gy + ry_u, 16.2, 2.8, 0.32, 0.34)
add_japanese_temple_roof(bm_zrf, bm_zg, gx, gy, 16.1, 13.8, 26.8, 7.6, double_eave=False, with_bells=True)

finalize_bm(bm_zr,     "TT_ZojoRed",     MATS["zojo_red"])
finalize_bm(bm_zw,     "TT_ZojoWood",    MATS["zojo_wood"])
finalize_bm(bm_zrf,    "TT_ZojoRoof",    MATS["zojo_roof"])
finalize_bm(bm_zg,     "TT_ZojoGold",    MATS["zojo_gold"])
finalize_bm(bm_z_glow, "TT_ZojoWarmWin", MATS["warm_win"])

# ============================================================================
# 5. 100% COLLISION-FREE PARK-ONLY TREE POSITIONS -> EXPORTED FOR HIGH-CRAFT THREE.JS TREES!
#    Checks ALL Hero Buildings (Tokyo Prince, Zojo-ji, Prince Park, Shiba Park Bldg...) + ALL 14,500 OSM Bldgs + ALL Roads/Viaducts!
# ============================================================================
def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]; xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi):
            inside = not inside
        j = i
    return inside

def point_to_seg_dist_sq(px, py, x0, y0, x1, y1):
    dx, dy = x1 - x0, y1 - y0
    l2 = dx * dx + dy * dy
    if l2 < 1e-6: return (px - x0) ** 2 + (py - y0) ** 2
    t = max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / l2))
    return (px - (x0 + t * dx)) ** 2 + (py - (y0 + t * dy)) ** 2

# Register ALL Hero Landmark Footprints (+8m margin) into bldg_aabbs so ZERO trees ever poke through Tokyo Prince Hotel or Zojo-ji!
hero_boxes = [
    (0.0, 0.0, 62.0, 62.0),
    (TOKYO_PR_XY[0], TOKYO_PR_XY[1], 24.0, 60.0),
    (ZOJOJI_XY[0] + 20.0, ZOJOJI_XY[1], 80.0, 62.0),
    (PRINCE_PARK_XY[0], PRINCE_PARK_XY[1], 32.0, 28.0),
    (SHIBA_PARK_XY[0], SHIBA_PARK_XY[1], 32.0, 56.0),
    (AZABUDAI_XY[0], AZABUDAI_XY[1], 56.0, 56.0),
    (WTC_SOUTH_XY[0], WTC_SOUTH_XY[1], 40.0, 48.0),
    (CREA_TOWER_XY[0], CREA_TOWER_XY[1], 32.0, 32.0),
    (NEC_TOWER_XY[0], NEC_TOWER_XY[1], 38.0, 34.0),
    (HOLLAND_XY[0], HOLLAND_XY[1], 30.0, 30.0),
    (ATAGO_MORI_XY[0], ATAGO_MORI_XY[1], 34.0, 34.0),
    (KAMIYACHO_XY[0], KAMIYACHO_XY[1], 34.0, 32.0),
    (AZABU_RES_A_XY[0], AZABU_RES_A_XY[1], 32.0, 32.0),
    (-255.0, -95.0, 36.0, 32.0),
]
for hcx, hcy, hhx, hhy in hero_boxes:
    bldg_aabbs.append((hcx - hhx, hcx + hhx, hcy - hhy, hcy + hhy))

road_grid = {}
for seg in road_segs:
    x0, y0, x1, y1, rad = seg
    gx0, gx1 = int((min(x0, x1) - rad) // 50), int((max(x0, x1) + rad) // 50)
    gy0, gy1 = int((min(y0, y1) - rad) // 50), int((max(y0, y1) + rad) // 50)
    for gx in range(gx0, gx1 + 1):
        for gy in range(gy0, gy1 + 1):
            road_grid.setdefault((gx, gy), []).append(seg)

bldg_grid = {}
for box in bldg_aabbs:
    # Expand OSM building AABB slightly (+3.5m already added -> add extra safety in grid check)
    gx0, gx1 = int((box[0] - 4.0) // 50), int((box[1] + 4.0) // 50)
    gy0, gy1 = int((box[2] - 4.0) // 50), int((box[3] + 4.0) // 50)
    for gx in range(gx0, gx1 + 1):
        for gy in range(gy0, gy1 + 1):
            bldg_grid.setdefault((gx, gy), []).append(box)

exported_trees = []
def try_place_tree(tx, ty, idx_seed):
    if abs(tx) < 28.0 and ty < -50.0: return
    cell = (int(tx // 50), int(ty // 50))
    for (bminx, bmaxx, bminy, bmaxy) in bldg_grid.get(cell, ()):
        if (bminx - 3.5) <= tx <= (bmaxx + 3.5) and (bminy - 3.5) <= ty <= (bmaxy + 3.5):
            return
    for (x0, y0, x1, y1, rad) in road_grid.get(cell, ()):
        if point_to_seg_dist_sq(tx, ty, x0, y0, x1, y1) < (rad * rad):
            return
    # Avoid trees overlapping each other too tightly
    for et in exported_trees[-80:]:
        if (tx - et[0]) ** 2 + (-ty - et[1]) ** 2 < 42.0:
            return
    r3 = abs(math.sin((idx_seed + 13) * 39.4257) * 43758.5453) % 1.0
    sc = round(0.75 + r3 * 0.65, 2)
    rot = round((idx_seed * 2.39996) % 6.283, 2)
    tone = idx_seed % 5  # 5 natural Japanese foliage shades (NO bright cartoon orange!)
    # Three.js coords: [x, z(=-y), scale, rotY, toneIdx]
    exported_trees.append([round(tx, 1), round(-ty, 1), sc, rot, tone])

p_seed = 1000
for (p_minx, p_maxx, p_miny, p_maxy, poly) in park_polys:
    pcx, pcy = (p_minx + p_maxx) * 0.5, (p_miny + p_maxy) * 0.5
    if math.hypot(pcx, pcy) > 950.0: continue
    pw, pd = p_maxx - p_minx, p_maxy - p_miny
    if pw < 10.0 or pd < 10.0: continue
    n_tries = min(180, max(16, int((pw * pd) / 150.0)))
    for k in range(n_tries):
        p_seed += 1
        rx_t = abs(math.sin(p_seed * 17.13) * 43758.5453) % 1.0
        ry_t = abs(math.sin(p_seed * 63.71) * 43758.5453) % 1.0
        tx = p_minx + rx_t * pw
        ty = p_miny + ry_t * pd
        if point_in_poly(tx, ty, poly):
            try_place_tree(tx, ty, p_seed)

with open(OUT_TREES_JSON, "w", encoding="utf-8") as ft:
    json.dump(exported_trees, ft)
print(f"STRICT_COLLISION_FREE_TREES_EXPORTED: {len(exported_trees)} -> {OUT_TREES_JSON}")

# High-craft branched Japanese trees are exported to tokyo_trees.json and rendered with detailed multi-tier canopies in Three.js!

# ============================================================================
# 6. RAINBOW BRIDGE (Suspension Pylons + Main Cables + Deck over Tokyo Bay!)
# ============================================================================
bm_rb = bmesh.new()
rb_l = gps2xy(35.6378, 139.7580)
rb_r = gps2xy(35.6352, 139.7685)
add_ribbon(bm_rb, [rb_l, rb_r], 28.0, 52.0)
p_towers = []
for frac in (0.28, 0.72):
    px_b = rb_l[0] + (rb_r[0] - rb_l[0]) * frac
    py_b = rb_l[1] + (rb_r[1] - rb_l[1]) * frac
    p_towers.append((px_b, py_b))
    for side in (-14.0, 14.0):
        add_box(bm_rb, px_b, py_b + side, 63.0, 5.5, 5.5, 126.0)
    add_box(bm_rb, px_b, py_b, 118.0, 5.0, 33.0, 5.5)
    add_box(bm_rb, px_b, py_b,  86.0, 4.5, 31.0, 4.5)
# Graceful catenary main suspension cables
for side in (-14.0, 14.0):
    c_pts = []
    for k in range(17):
        u = k / 16.0
        cx_b = p_towers[0][0] + (p_towers[1][0] - p_towers[0][0]) * u
        cy_b = p_towers[0][1] + (p_towers[1][1] - p_towers[0][1]) * u + side
        cz_b = 58.0 + 66.0 * ((2.0 * u - 1.0) ** 2)
        c_pts.append((cx_b, cy_b, cz_b))
    for k in range(len(c_pts) - 1):
        add_strut(bm_rb, c_pts[k], c_pts[k + 1], 0.85)
        if k % 2 == 1:
            add_strut(bm_rb, c_pts[k], (c_pts[k][0], c_pts[k][1], 52.0), 0.28)

finalize_bm(bm_rb,       "TT_RainbowBridge", MATS["bridge_w"])
finalize_bm(bm_water,    "TT_TokyoBay",      MATS["water"])
finalize_bm(bm_park,     "TT_ShibaPark",     MATS["park"])
finalize_bm(bm_plaza,    "TT_PlazaStone",    MATS["plaza"])
finalize_bm(bm_brick,    "TT_PlazaBrick",    MATS["brick"])
finalize_bm(bm_sidewalk, "TT_Sidewalk",      MATS["sidewalk"])
finalize_bm(bm_road,     "TT_RoadsMajor",    MATS["road_maj"])
finalize_bm(bm_marks,    "TT_RoadMarks",     MATS["road_mark"])
finalize_bm(bm_rail,     "TT_Railway",       MATS["rail"])
finalize_bm(bm_lamp_pole, "TT_LampPole",     MATS["lamp_pole"])
finalize_bm(bm_sodium,    "TT_SodiumGlow",   MATS["sodium_glow"])
finalize_bm(bm_sign_blue, "TT_SignBlue",     MATS["sign_blue"])
finalize_bm(bm_t_red,     "TT_TrafficRed",   MATS["traffic_red"])
finalize_bm(bm_t_grn,     "TT_TrafficGreen", MATS["traffic_grn"])
finalize_bm(bm_neon_c,    "TT_NeonCyan",     MATS["neon_cyan"])
finalize_bm(bm_neon_r,    "TT_NeonRed",      MATS["neon_red"])

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
bpy.ops.export_scene.gltf(
    filepath=OUT_GLB, export_format='GLB', export_yup=True,
    export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
    export_draco_position_quantization=14, export_draco_normal_quantization=10, export_draco_texcoord_quantization=12,
)
print("TOKYOTOWER_PHASE2_DRACO_GLB_READY:", OUT_GLB, f"{os.path.getsize(OUT_GLB)/1024/1024:.2f} MB")
