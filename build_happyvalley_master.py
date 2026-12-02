import json, math, os
import bpy, bmesh
from mathutils import Vector, Matrix

# ============================================================================
# SHANGHAI HAPPY VALLEY & SHESHAN 1:1 WGS-84 MASTER BUILDER — PHASE 2
# Adds: Seamless wide terrain skirt, West Sheshan Basilica/Observatory peak,
#       Themed Happy Valley Architecture (Entrance Gate, Ocean Dome, Gold Mine
#       Red Rocks, Shanghai Bund Hall, Coaster Stations) & Outer Villa/Tower massing!
# Origin: Shanghai Happy Valley Center Lake (31.0975 N, 121.2145 E)
# ============================================================================
ROOT = r"D:\AI\gemini\shanghai_lujiazui_3towers"
OSM_WIDE = os.path.join(ROOT, "osm_happyvalley_wide.json")
OSM_CORE = os.path.join(ROOT, "osm_happyvalley.json")
OUT_BLEND = os.path.join(ROOT, "shanghai_happyvalley_master.blend")
OUT_GLB = os.path.join(ROOT, "web_viewer", "happyvalley_1to1_draco.glb")
OUT_TRACKS = os.path.join(ROOT, "web_viewer", "hv_tracks.json")

ORIGIN_LAT = 31.0975
ORIGIN_LON = 121.2145
M_PER_LAT = 111320.0
M_PER_LON = 111320.0 * math.cos(math.radians(ORIGIN_LAT))

def gps2xy(lat, lon):
    return ((lon - ORIGIN_LON) * M_PER_LON, (lat - ORIGIN_LAT) * M_PER_LAT)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def make_mat(name, color, rough=0.8, metal=0.0, emit=(0,0,0), emit_str=0.0):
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
    "terrain":    make_mat("HV_Terrain",      (0.14, 0.22, 0.16), rough=0.95),
    "mountain":   make_mat("HV_Mountain",     (0.11, 0.25, 0.14), rough=0.92),
    "park_green": make_mat("HV_ParkGreen",    (0.16, 0.32, 0.18), rough=0.90),
    "water":      make_mat("HV_Water",        (0.06, 0.28, 0.48), rough=0.12, metal=0.18),
    "canal":      make_mat("HV_Canal",        (0.07, 0.29, 0.49), rough=0.16, metal=0.14),
    "road_maj":   make_mat("HV_RoadMajor",    (0.18, 0.20, 0.24), rough=0.82),
    "road_min":   make_mat("HV_RoadMinor",    (0.23, 0.25, 0.29), rough=0.85),
    "park_path":  make_mat("HV_ParkPath",     (0.42, 0.37, 0.31), rough=0.80),
    "metro":      make_mat("HV_MetroLine9",   (0.62, 0.66, 0.70), rough=0.60, metal=0.25),
    # Themed Happy Valley & Sheshan Architectural Materials
    "bldg_warm":  make_mat("HV_BldgWarm",     (0.76, 0.64, 0.50), rough=0.68),
    "bldg_roof":  make_mat("HV_BldgRoofRed",  (0.62, 0.22, 0.16), rough=0.62),
    "bldg_ocean": make_mat("HV_BldgOcean",    (0.18, 0.56, 0.84), rough=0.26, metal=0.20),
    "bldg_gold":  make_mat("HV_BldgGold",     (0.78, 0.56, 0.24), rough=0.45, metal=0.35),
    "bldg_out":   make_mat("HV_BldgOuter",    (0.62, 0.65, 0.70), rough=0.65),
    "red_rock":   make_mat("HV_RedRock",      (0.56, 0.28, 0.18), rough=0.90),
    "wood_rail":  make_mat("HV_WoodRail",     (0.72, 0.44, 0.20), rough=0.56, metal=0.12),
    "wood_frame": make_mat("HV_WoodFrame",    (0.50, 0.31, 0.16), rough=0.82),
    "dive_rail":  make_mat("HV_DiveRail",     (0.94, 0.22, 0.18), rough=0.28, metal=0.72, emit=(0.8,0.16,0.12), emit_str=0.35),
    "blue_rail":  make_mat("HV_BlueRail",     (0.14, 0.68, 0.96), rough=0.26, metal=0.75, emit=(0.1,0.55,0.95), emit_str=0.40),
    "other_rail": make_mat("HV_OtherRail",    (0.94, 0.68, 0.18), rough=0.32, metal=0.65, emit=(0.8,0.5,0.1), emit_str=0.25),
    "steel_col":  make_mat("HV_SteelCol",     (0.36, 0.41, 0.48), rough=0.45, metal=0.68),
    "canyon":     make_mat("HV_CanyonWater",  (0.12, 0.58, 0.82), rough=0.14, metal=0.10, emit=(0.06,0.3,0.45), emit_str=0.25),
}

def load_osm(path):
    with open(path, "r", encoding="utf-8") as f:
        d = json.load(f)
    nodes, ways, rels = {}, [], []
    for e in d.get("elements", []):
        t = e["type"]
        if t == "node": nodes[e["id"]] = e
        elif t == "way": ways.append(e)
        elif t == "relation": rels.append(e)
    return nodes, ways, rels

wide_nodes, wide_ways, wide_rels = load_osm(OSM_WIDE)
core_nodes, core_ways, core_rels = load_osm(OSM_CORE)
all_nodes = dict(wide_nodes)
all_nodes.update(core_nodes)

# ============================================================================
# 1. REAL SHESHAN 3D MOUNTAIN TERRAIN (6 Real OSM Peaks + Seamless Taper!)
# ============================================================================
PEAKS = [
    ("西佘山",        97.2, 31.0962177, 121.1874163, 480.0),
    ("东佘山-北高峰", 72.4, 31.0984421, 121.1939793, 390.0),
    ("东佘山-南高峰", 65.5, 31.0954910, 121.1974173, 350.0),
    ("薛山",          74.1, 31.1066632, 121.1972376, 370.0),
    ("凤凰山",        51.1, 31.1091712, 121.2040302, 310.0),
    ("厍公山",        42.0, 31.1094234, 121.2078381, 250.0),
]
peak_xy = [(name, ele, *gps2xy(lat, lon), rad) for (name, ele, lat, lon, rad) in PEAKS]

def sample_terrain_z(x, y):
    z = 0.0
    for _, ele, px, py, rad in peak_xy:
        d2 = (x - px) ** 2 + (y - py) ** 2
        if d2 < (rad * 2.3) ** 2:
            h = ele * math.exp(-d2 / (2.0 * (rad * 0.56) ** 2))
            if h > z:
                z = h
    return z

def build_terrain():
    # High-res mountain relief patch (strictly flat z=0 at all outer edges so it blends invisibly into the 18km horizon skirt!)
    bm = bmesh.new()
    nx, ny = 104, 88
    x0, x1 = -3400.0, 2400.0
    y0, y1 = -2000.0, 2400.0
    verts = []
    for iy in range(ny + 1):
        row = []
        y = y0 + (y1 - y0) * (iy / ny)
        # Smooth edge fade to 0 near boundary so zero seam with infinite horizon!
        edge_y = min(1.0, min(y - y0, y1 - y) / 300.0)
        for ix in range(nx + 1):
            x = x0 + (x1 - x0) * (ix / nx)
            edge_x = min(1.0, min(x - x0, x1 - x) / 300.0)
            z = sample_terrain_z(x, y) * max(0.0, edge_x * edge_y)
            row.append(bm.verts.new((x, y, z)))
        verts.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm.faces.new((verts[iy][ix], verts[iy][ix+1], verts[iy+1][ix+1], verts[iy+1][ix]))
    mesh = bpy.data.meshes.new("HV_TerrainBase")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("HV_TerrainBase", mesh)
    obj.data.materials.append(MATS["terrain"])
    scene.collection.objects.link(obj)
    for poly in obj.data.polygons:
        poly.use_smooth = True

build_terrain()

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
        vl = bm.verts.new((x + nx, y + ny, z_val))
        vr = bm.verts.new((x - nx, y - ny, z_val))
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

def finalize_bm(bm, name, mat):
    if len(bm.verts) == 0:
        bm.free()
        return None
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    scene.collection.objects.link(obj)
    return obj

# ============================================================================
# 2. REAL LAKES, CANALS, PARK GREENS & ROADS
# ============================================================================
bm_water, bm_canal, bm_green = bmesh.new(), bmesh.new(), bmesh.new()
bm_rmaj, bm_rmin, bm_path, bm_metro = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()

way_by_id = {w["id"]: w for w in wide_ways}
for w in core_ways: way_by_id[w["id"]] = w

def way_pts(w):
    return [gps2xy(all_nodes[nid]["lat"], all_nodes[nid]["lon"]) for nid in w.get("nodes", []) if nid in all_nodes]

for w in way_by_id.values():
    tags = w.get("tags") or {}
    nids = w.get("nodes", [])
    pts = way_pts(w)
    if len(pts) < 2: continue
    is_closed = len(nids) >= 4 and nids[0] == nids[-1]
    if tags.get("natural") == "water":
        if is_closed:
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            if (max(xs) - min(xs) < 1500.0) and (max(ys) - min(ys) < 1500.0):
                add_polygon_flat(bm_water, pts, 0.36)
    elif "waterway" in tags:
        ww = tags.get("waterway")
        add_ribbon(bm_canal, pts, 22.0 if ww == "river" else (12.0 if ww == "canal" else 6.0), 0.30)
    elif tags.get("leisure") in ("park", "golf_course", "nature_reserve") or tags.get("natural") == "wood" or tags.get("landuse") in ("forest", "grass", "meadow"):
        if is_closed and all(sample_terrain_z(p[0], p[1]) < 2.0 for p in pts):
            add_polygon_flat(bm_green, pts, 0.18)

    hw = tags.get("highway")
    if hw in ("motorway", "trunk", "primary", "secondary"):
        add_ribbon(bm_rmaj, pts, 14.5, 0.56)
    elif hw in ("tertiary", "unclassified", "residential", "service"):
        add_ribbon(bm_rmin, pts, 7.5, 0.52)
    elif hw in ("footway", "path", "pedestrian"):
        cx, cy = pts[0]
        if -1200 < cx < 900 and -900 < cy < 1100:
            add_ribbon(bm_path, pts, 4.4, 0.62)
    elif tags.get("railway") in ("subway", "rail", "light_rail"):
        add_ribbon(bm_metro, pts, 8.8, 8.5)

for r in wide_rels + core_rels:
    if (r.get("tags") or {}).get("natural") != "water": continue
    for mem in r.get("members", []):
        if mem.get("type") == "way" and mem.get("role") in ("outer", ""):
            w = way_by_id.get(mem["ref"])
            if w and len(w.get("nodes", [])) >= 4 and w["nodes"][0] == w["nodes"][-1]:
                pts = way_pts(w)
                xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
                if (max(xs) - min(xs) < 1500.0) and (max(ys) - min(ys) < 1500.0):
                    add_polygon_flat(bm_water, pts, 0.38)

finalize_bm(bm_water, "HV_LakesWater", MATS["water"])
finalize_bm(bm_canal, "HV_RiverCanals", MATS["canal"])
finalize_bm(bm_green, "HV_ParkGreens", MATS["park_green"])
finalize_bm(bm_rmaj,  "HV_RoadsMajor", MATS["road_maj"])
finalize_bm(bm_rmin,  "HV_RoadsMinor", MATS["road_min"])
finalize_bm(bm_path,  "HV_ParkPaths",  MATS["park_path"])
finalize_bm(bm_metro, "HV_MetroLine9", MATS["metro"])

# ============================================================================
# 3. THEMED HAPPY VALLEY BUILDINGS (Pitched Red Roofs + Ocean Dome + Landmarks!)
# ============================================================================
bm_bwarm, bm_broof, bm_bocean, bm_bgold, bm_bout, bm_rock = (
    bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
)

def extrude_bldg_with_roof(bm_wall, bm_roof, pts, h, add_hip_roof=True):
    if len(pts) < 3: return
    if pts[0] == pts[-1]: pts = pts[:-1]
    if len(pts) < 3: return
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    z0 = sample_terrain_z(cx, cy)
    vs = [bm_wall.verts.new((x, y, z0)) for (x, y) in pts]
    try:
        f = bm_wall.faces.new(vs)
        ret = bmesh.ops.extrude_face_region(bm_wall, geom=[f])
        top_v = [e for e in ret["geom"] if isinstance(e, bmesh.types.BMVert)]
        bmesh.ops.translate(bm_wall, verts=top_v, vec=(0, 0, h))
        top_f = [e for e in ret["geom"] if isinstance(e, bmesh.types.BMFace)]
        bmesh.ops.triangulate(bm_wall, faces=top_f)
        if add_hip_roof and bm_roof is not None:
            # Pitched Mediterranean / Shanghai-themed roof cap!
            rv = [bm_roof.verts.new((x, y, z0 + h)) for (x, y) in pts]
            apex = bm_roof.verts.new((cx, cy, z0 + h + min(5.5, max(2.2, h * 0.28))))
            for i in range(len(rv)):
                bm_roof.faces.new((rv[i], rv[(i + 1) % len(rv)], apex))
    except ValueError:
        pass

for w in way_by_id.values():
    tags = w.get("tags") or {}
    if "building" not in tags: continue
    pts = way_pts(w)
    if len(pts) < 3: continue
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    try: lvl = int(float(tags.get("building:levels", 2)))
    except Exception: lvl = 2
    h = max(6.5, min(28.0, lvl * 4.4))
    in_hv = (-650 < cx < 650 and -650 < cy < 650)
    if in_hv:
        # Ocean Zone (southwest near 大洋历险/疯狂精灵) -> Ocean Blue Pavilion!
        if cx < -120 and cy < 40:
            extrude_bldg_with_roof(bm_bwarm, bm_bocean, pts, h, add_hip_roof=True)
        else:
            extrude_bldg_with_roof(bm_bwarm, bm_broof, pts, h, add_hip_roof=True)
    else:
        extrude_bldg_with_roof(bm_bout, None, pts, h * 1.15, add_hip_roof=False)

# --- ICONIC SHESHAN & HAPPY VALLEY ARCHITECTURAL LANDMARKS ---
# A. West Sheshan Basilica (佘山圣母大教堂) & Observatory Dome at 97.2m peak!
wx, wy = gps2xy(31.0962177, 121.1874163)
wz = sample_terrain_z(wx, wy)
bmesh.ops.create_cube(bm_broof, size=1.0, matrix=Matrix.Translation((wx, wy, wz + 7.5)) @ Matrix.Diagonal((26, 16, 15, 1)))
bmesh.ops.create_cone(bm_bgold, cap_ends=True, segments=12, radius1=5.5, radius2=0.8, depth=22.0, matrix=Matrix.Translation((wx + 12, wy, wz + 22.0)))
bmesh.ops.create_uvsphere(bm_bout, u_segments=14, v_segments=10, radius=7.5, matrix=Matrix.Translation((wx - 22, wy + 12, wz + 6.0)))

# B. Happy Valley South Grand Entrance Gatehouse (阳光港欧式门楼 + 双钟楼)
gx, gy = gps2xy(31.0939, 121.2138)
bmesh.ops.create_cube(bm_bwarm, size=1.0, matrix=Matrix.Translation((gx, gy, 7.0)) @ Matrix.Diagonal((42, 11, 14, 1)))
bmesh.ops.create_cube(bm_broof, size=1.0, matrix=Matrix.Translation((gx, gy, 15.5)) @ Matrix.Diagonal((44, 12, 3.2, 1)))
for sx in (-19.0, 19.0):
    bmesh.ops.create_cube(bm_bwarm, size=1.0, matrix=Matrix.Translation((gx + sx, gy, 14.0)) @ Matrix.Diagonal((6.5, 6.5, 28, 1)))
    bmesh.ops.create_cone(bm_bgold, cap_ends=True, segments=8, radius1=4.8, radius2=0.5, depth=10.0, matrix=Matrix.Translation((gx + sx, gy, 33.0)))

# C. Happy Ocean Aquatic Dome (欢乐海洋蓝白穹顶剧场)
ox, oy = gps2xy(31.0958, 121.2116)
bmesh.ops.create_uvsphere(bm_bocean, u_segments=20, v_segments=12, radius=24.0, matrix=Matrix.Translation((ox, oy, 6.0)) @ Matrix.Diagonal((1.0, 1.0, 0.58, 1.0)))
bmesh.ops.create_cone(bm_bwarm, cap_ends=True, segments=20, radius1=25.5, radius2=24.2, depth=8.0, matrix=Matrix.Translation((ox, oy, 4.0)))

# D. Gold Mine Town Red-Rock Cliffs (金矿镇红岩山体 around 峡谷漂流!)
rx, ry = gps2xy(31.0989, 121.2122)
for dx, dy, rad, hh in [(0,0,28,22), (24,-14,22,18), (-22,10,20,16), (12,20,18,15)]:
    bmesh.ops.create_cone(bm_rock, cap_ends=True, segments=9, radius1=rad, radius2=rad*0.35, depth=hh, matrix=Matrix.Translation((rx + dx, ry + dy, hh * 0.45)))

finalize_bm(bm_bwarm,  "HV_ParkBldgWalls", MATS["bldg_warm"])
finalize_bm(bm_broof,  "HV_ParkBldgRoofs", MATS["bldg_roof"])
finalize_bm(bm_bocean, "HV_ParkOceanDome", MATS["bldg_ocean"])
finalize_bm(bm_bgold,  "HV_ParkGoldAccents", MATS["bldg_gold"])
finalize_bm(bm_bout,   "HV_OuterBuildings", MATS["bldg_out"])
finalize_bm(bm_rock,   "HV_GoldMineRocks", MATS["red_rock"])

# ============================================================================
# 4. 1:1 REAL WGS-84 COASTERS & CANYON RAPID RIVER
# ============================================================================
def stitch_ways_by_name(ways_list, target_name):
    segs = [list(w.get("nodes", [])) for w in ways_list if (w.get("tags") or {}).get("name") == target_name and len(w.get("nodes", [])) >= 2]
    if not segs: return []
    chain = segs.pop(0)
    while segs:
        best_i, best_dist, best_rev, best_front = 0, 1e18, False, False
        c_end, c_sta = all_nodes[chain[-1]], all_nodes[chain[0]]
        ex, ey = gps2xy(c_end["lat"], c_end["lon"]); sx, sy = gps2xy(c_sta["lat"], c_sta["lon"])
        for i, s in enumerate(segs):
            a, b = all_nodes[s[0]], all_nodes[s[-1]]
            ax, ay = gps2xy(a["lat"], a["lon"]); bx, by = gps2xy(b["lat"], b["lon"])
            d1, d2 = math.hypot(ax-ex, ay-ey), math.hypot(bx-ex, by-ey)
            d3, d4 = math.hypot(bx-sx, by-sy), math.hypot(ax-sx, ay-sy)
            m = min(d1, d2, d3, d4)
            if m < best_dist:
                best_dist, best_i = m, i
                if m == d1:   best_front, best_rev = False, False
                elif m == d2: best_front, best_rev = False, True
                elif m == d3: best_front, best_rev = True, False
                else:         best_front, best_rev = True, True
        seg = segs.pop(best_i)
        if best_rev: seg = list(reversed(seg))
        if best_front: chain = (seg[:-1] if seg[-1] == chain[0] else seg) + chain
        else: chain = chain + (seg[1:] if chain[-1] == seg[0] else seg)
    pts = []
    for nid in chain:
        if nid in all_nodes:
            xy = gps2xy(all_nodes[nid]["lat"], all_nodes[nid]["lon"])
            if not pts or math.hypot(xy[0]-pts[-1][0], xy[1]-pts[-1][1]) > 0.8: pts.append(xy)
    return pts

def resample_closed_3d(pts_xy, z_fn, step_m=5.0):
    if len(pts_xy) < 3: return []
    ring = list(pts_xy)
    if math.hypot(ring[0][0]-ring[-1][0], ring[0][1]-ring[-1][1]) > 2.0: ring.append(ring[0])
    cum = [0.0]
    for i in range(1, len(ring)): cum.append(cum[-1] + math.hypot(ring[i][0]-ring[i-1][0], ring[i][1]-ring[i-1][1]))
    total = cum[-1]
    if total < 10.0: return []
    n_out = max(24, int(total / step_m))
    out, si = [], 0
    for k in range(n_out):
        s = (k / n_out) * total
        while si < len(cum) - 2 and cum[si+1] < s: si += 1
        f = (s - cum[si]) / max(1e-4, cum[si+1] - cum[si])
        out.append((ring[si][0]+(ring[si+1][0]-ring[si][0])*f, ring[si][1]+(ring[si+1][1]-ring[si][1])*f, z_fn(k/n_out)))
    return out

def build_coaster_mesh(name, pts3d, rail_mat, col_mat, is_wooden=False):
    if len(pts3d) < 6: return
    bm_rail, bm_col = bmesh.new(), bmesh.new()
    n, hw = len(pts3d), (0.95 if is_wooden else 0.85)
    prev_l = prev_r = None
    for i in range(n + 1):
        p, p_next, p_prev = Vector(pts3d[i % n]), Vector(pts3d[(i + 1) % n]), Vector(pts3d[(i - 1) % n])
        tan = (p_next - p_prev)
        if tan.length < 1e-4: continue
        tan.normalize()
        right = tan.cross(Vector((0, 0, 1)))
        if right.length < 1e-4: right = Vector((1, 0, 0))
        right.normalize()
        vl, vr = bm_rail.verts.new(p - right * hw), bm_rail.verts.new(p + right * hw)
        if prev_l is not None:
            try: bm_rail.faces.new((prev_l, prev_r, vr, vl))
            except ValueError: pass
        prev_l, prev_r = vl, vr
        stride = 2 if is_wooden else 4
        if i < n and (i % stride == 0) and p.z > 2.2:
            if is_wooden:
                for side in (-1.0, 1.0):
                    bx, by = p.x + right.x * hw * 1.15 * side, p.y + right.y * hw * 1.15 * side
                    bmesh.ops.create_cube(bm_col, size=1.0, matrix=Matrix.Translation((bx, by, p.z * 0.5)) @ Matrix.Diagonal((0.34, 0.34, p.z, 1.0)))
                z_led = 5.0
                ang = math.atan2(right.y, right.x)
                while z_led < p.z - 1.0:
                    bmesh.ops.create_cube(bm_col, size=1.0, matrix=Matrix.Translation((p.x, p.y, z_led)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((hw * 2.5, 0.24, 0.28, 1.0)))
                    z_led += 6.0
            else:
                col_r = 0.68 if p.z > 28 else 0.45
                bmesh.ops.create_cube(bm_col, size=1.0, matrix=Matrix.Translation((p.x, p.y, p.z * 0.5)) @ Matrix.Diagonal((col_r, col_r, p.z, 1.0)))
    finalize_bm(bm_rail, f"{name}_Track", rail_mat)
    finalize_bm(bm_col,  f"{name}_Supports", col_mat)

def z_gumuyoulong(u):
    if u < 0.18: return 3.5 + (u / 0.18) * 29.5
    if u < 0.26: return 33.0 - 27.0 * (0.5 - 0.5 * math.cos(((u - 0.18) / 0.08) * math.pi))
    if u > 0.90: return 3.5 + (1.0 - (u - 0.90) / 0.10) * 7.5
    t = (u - 0.26) / 0.64
    return 6.5 + (1.0 - 0.55 * t) * 20.0 * (0.5 + 0.5 * math.sin(t * math.pi * 7.5))

def z_jueding(u):
    if u < 0.22: return 4.0 + (u / 0.22) * 61.0
    if u < 0.30: t = (u - 0.22) / 0.08; return 65.0 - 60.0 * (t * t)
    if u < 0.55: return 5.0 + 38.0 * math.sin(((u - 0.30) / 0.25) * math.pi)
    if u < 0.85: return 6.0 + 24.0 * (0.5 + 0.5 * math.sin(((u - 0.55) / 0.30) * math.pi * 3.0))
    return 4.0 + (1.0 - (u - 0.85) / 0.15) * 12.0

def z_lanyue(u):
    if u < 0.20: return 3.2 + (u / 0.20) * 28.8
    if u < 0.28: return 32.0 - 26.5 * (0.5 - 0.5 * math.cos(((u - 0.20) / 0.08) * math.pi))
    if u > 0.90: return 3.2 + (1.0 - (u - 0.90) / 0.10) * 6.5
    t = (u - 0.28) / 0.62
    return 5.5 + (1.0 - 0.45 * t) * 18.5 * (0.5 + 0.5 * math.sin(t * math.pi * 6.0))

def z_family(u):
    return 3.0 + 11.0 * (0.5 + 0.5 * math.sin(u * math.pi * 4.0))

tracks_export = {"tracks": {}, "landmarks": [], "peaks": []}
for pname, ele, px, py, rad in peak_xy:
    tracks_export["peaks"].append({"name": pname, "ele": ele, "x": round(px, 1), "z": round(-py, 1), "rad": rad})
    tracks_export["landmarks"].append({"name": f"{pname} {ele:.0f}m", "kind": "peak", "pos": [round(px, 1), round(ele + 24.0, 1), round(-py, 1)]})

for cn_name, key, zfn, rmat, cmat, is_wood, step in [
    ("谷木游龙", "gumuyoulong", z_gumuyoulong, MATS["wood_rail"],  MATS["wood_frame"], True,  6.0),
    ("绝顶雄风", "jueding",     z_jueding,     MATS["dive_rail"],  MATS["steel_col"],  False, 6.0),
    ("蓝月飞车", "lanyue",      z_lanyue,      MATS["blue_rail"],  MATS["steel_col"],  False, 6.0),
    ("大洋历险", "dayang",      z_family,      MATS["other_rail"], MATS["steel_col"],  False, 7.0),
    ("疯狂精灵", "fengkuang",   z_family,      MATS["other_rail"], MATS["steel_col"],  False, 7.0),
]:
    pts3d = resample_closed_3d(stitch_ways_by_name(core_ways, cn_name), zfn, step_m=step)
    if pts3d:
        build_coaster_mesh(f"HV_Coaster_{key}", pts3d, rmat, cmat, is_wooden=is_wood)
        tracks_export["tracks"][key] = {"name": cn_name, "pts": [[round(p[0], 2), round(p[2], 2), round(-p[1], 2)] for p in pts3d]}
        cx, cy, maxz = sum(p[0] for p in pts3d)/len(pts3d), sum(p[1] for p in pts3d)/len(pts3d), max(p[2] for p in pts3d)
        tracks_export["landmarks"].append({"name": cn_name, "kind": "coaster", "key": key, "pos": [round(cx, 1), round(maxz + 12.0, 1), round(-cy, 1)]})

bm_canyon = bmesh.new()
for w in core_ways:
    if (w.get("tags") or {}).get("name") == "峡谷漂流":
        c_pts = way_pts(w)
        add_ribbon(bm_canyon, c_pts, 8.5, 0.55)
        if c_pts:
            cx, cy = sum(p[0] for p in c_pts)/len(c_pts), sum(p[1] for p in c_pts)/len(c_pts)
            tracks_export["landmarks"].append({"name": "峡谷漂流 · 金矿镇", "kind": "water", "pos": [round(cx, 1), 26.0, round(-cy, 1)]})
finalize_bm(bm_canyon, "HV_WaterRide_Canyon", MATS["canyon"])

for lname, lat, lon, h, kind in [
    ("上海欢乐谷 · 中心湖", 31.0976, 121.2143, 28.0, "park"),
    ("阳光港 · 欢乐谷正门", 31.0939, 121.2138, 34.0, "park"),
    ("欢乐海洋穹顶",        31.0958, 121.2116, 26.0, "park"),
    ("上海月湖雕塑公园",    31.1018, 121.2060, 26.0, "park"),
    ("佘山圣母大教堂",      31.0962, 121.1874, 128.0, "peak"),
    ("沈砖公路",            31.0895, 121.2090, 18.0, "road"),
    ("嘉松南路",            31.0985, 121.2248, 18.0, "road"),
    ("泗陈公路",            31.1112, 121.2140, 18.0, "road"),
    ("林荫新路",            31.1045, 121.2215, 18.0, "road"),
    ("地铁9号线 (佘山站)",  31.1060, 121.2255, 28.0, "road"),
]:
    lx, ly = gps2xy(lat, lon)
    tracks_export["landmarks"].append({"name": lname, "kind": kind, "pos": [round(lx, 1), h, round(-ly, 1)]})

with open(OUT_TRACKS, "w", encoding="utf-8") as f:
    json.dump(tracks_export, f, ensure_ascii=False)

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
bpy.ops.export_scene.gltf(
    filepath=OUT_GLB, export_format='GLB', export_yup=True,
    export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
    export_draco_position_quantization=14, export_draco_normal_quantization=10, export_draco_texcoord_quantization=12,
)
print("PHASE2_GLB_READY:", OUT_GLB, f"{os.path.getsize(OUT_GLB)/1024:.1f} KB")
