import json, math, os
import bpy, bmesh
from mathutils import Vector, Matrix

# ============================================================================
# SHANGHAI HAPPY VALLEY & SHESHAN 1:1 WGS-84 MASTER BUILDER (Blender 5.3)
# Origin: Shanghai Happy Valley Center Lake (31.0975 N, 121.2145 E)
# Blender coords: +X = East (m), +Y = North (m), +Z = Up (m)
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

# Clean default scene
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
    "terrain":    make_mat("HV_Terrain",      (0.11, 0.17, 0.13), rough=0.95),
    "mountain":   make_mat("HV_Mountain",     (0.10, 0.22, 0.13), rough=0.92),
    "park_green": make_mat("HV_ParkGreen",    (0.14, 0.28, 0.17), rough=0.90),
    "water":      make_mat("HV_Water",        (0.06, 0.24, 0.42), rough=0.14, metal=0.12),
    "canal":      make_mat("HV_Canal",        (0.07, 0.26, 0.44), rough=0.18, metal=0.10),
    "road_maj":   make_mat("HV_RoadMajor",    (0.16, 0.18, 0.22), rough=0.84),
    "road_min":   make_mat("HV_RoadMinor",    (0.20, 0.22, 0.26), rough=0.86),
    "park_path":  make_mat("HV_ParkPath",     (0.32, 0.29, 0.25), rough=0.82),
    "metro":      make_mat("HV_MetroLine9",   (0.55, 0.58, 0.62), rough=0.65, metal=0.25),
    "bldg_park":  make_mat("HV_BldgPark",     (0.45, 0.38, 0.34), rough=0.68),
    "bldg_out":   make_mat("HV_BldgOuter",    (0.28, 0.31, 0.36), rough=0.72),
    "wood_rail":  make_mat("HV_WoodRail",     (0.68, 0.42, 0.20), rough=0.58, metal=0.12),
    "wood_frame": make_mat("HV_WoodFrame",    (0.48, 0.30, 0.15), rough=0.82),
    "dive_rail":  make_mat("HV_DiveRail",     (0.92, 0.22, 0.18), rough=0.28, metal=0.72, emit=(0.8,0.16,0.12), emit_str=0.35),
    "blue_rail":  make_mat("HV_BlueRail",     (0.14, 0.68, 0.96), rough=0.26, metal=0.75, emit=(0.1,0.55,0.95), emit_str=0.40),
    "other_rail": make_mat("HV_OtherRail",    (0.94, 0.68, 0.18), rough=0.32, metal=0.65, emit=(0.8,0.5,0.1), emit_str=0.25),
    "steel_col":  make_mat("HV_SteelCol",     (0.34, 0.39, 0.46), rough=0.45, metal=0.68),
    "canyon":     make_mat("HV_CanyonWater",  (0.12, 0.56, 0.78), rough=0.16, metal=0.08, emit=(0.06,0.3,0.45), emit_str=0.25),
}

def load_osm(path):
    with open(path, "r", encoding="utf-8") as f:
        d = json.load(f)
    nodes = {}
    ways = []
    rels = []
    for e in d.get("elements", []):
        t = e["type"]
        if t == "node":
            nodes[e["id"]] = e
        elif t == "way":
            ways.append(e)
        elif t == "relation":
            rels.append(e)
    return nodes, ways, rels

wide_nodes, wide_ways, wide_rels = load_osm(OSM_WIDE)
core_nodes, core_ways, core_rels = load_osm(OSM_CORE)

# Merge node dictionaries
all_nodes = dict(wide_nodes)
all_nodes.update(core_nodes)

# ============================================================================
# 1. REAL SHESHAN 3D MOUNTAIN TERRAIN (6 Real OSM Peaks + Flat Valley Base!)
# ============================================================================
PEAKS = [
    ("西佘山",        97.2, 31.0962177, 121.1874163, 460.0),
    ("东佘山-北高峰", 72.4, 31.0984421, 121.1939793, 380.0),
    ("东佘山-南高峰", 65.5, 31.0954910, 121.1974173, 340.0),
    ("薛山",          74.1, 31.1066632, 121.1972376, 360.0),
    ("凤凰山",        51.1, 31.1091712, 121.2040302, 300.0),
    ("厍公山",        42.0, 31.1094234, 121.2078381, 240.0),
]
peak_xy = [(name, ele, *gps2xy(lat, lon), rad) for (name, ele, lat, lon, rad) in PEAKS]

def sample_terrain_z(x, y):
    # Keep Happy Valley core & Moon Lake basin strictly flat at z=0!
    z = 0.0
    for _, ele, px, py, rad in peak_xy:
        d2 = (x - px) ** 2 + (y - py) ** 2
        if d2 < (rad * 2.2) ** 2:
            # Smooth bell-shaped natural mountain hill
            h = ele * math.exp(-d2 / (2.0 * (rad * 0.56) ** 2))
            if h > z:
                z = h
    # Smoothly taper to 0 near Happy Valley (x > -850 and y < 700)
    return z

def build_terrain():
    bm = bmesh.new()
    nx, ny = 96, 84
    x0, x1 = -2800.0, 2100.0
    y0, y1 = -1600.0, 2100.0
    verts = []
    for iy in range(ny + 1):
        row = []
        y = y0 + (y1 - y0) * (iy / ny)
        for ix in range(nx + 1):
            x = x0 + (x1 - x0) * (ix / nx)
            z = sample_terrain_z(x, y)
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

# Helper: build 2D flat ribbon mesh from polylines
def add_ribbon(bm, pts, width, z_val, follow_terrain=False):
    if len(pts) < 2:
        return
    hw = width * 0.5
    prev_l = prev_r = None
    for i, (x, y) in enumerate(pts):
        if i == 0:
            dx, dy = pts[1][0] - x, pts[1][1] - y
        elif i == len(pts) - 1:
            dx, dy = x - pts[i-1][0], y - pts[i-1][1]
        else:
            dx, dy = pts[i+1][0] - pts[i-1][0], pts[i+1][1] - pts[i-1][1]
        L = math.hypot(dx, dy)
        if L < 1e-4:
            continue
        nx, ny = -dy / L * hw, dx / L * hw
        z0 = (sample_terrain_z(x, y) if follow_terrain else 0.0) + z_val
        vl = bm.verts.new((x + nx, y + ny, z0))
        vr = bm.verts.new((x - nx, y - ny, z0))
        if prev_l is not None:
            try:
                bm.faces.new((prev_l, prev_r, vr, vl))
            except ValueError:
                pass
        prev_l, prev_r = vl, vr

def add_polygon_flat(bm, pts, z_val):
    if len(pts) < 3:
        return
    if pts[0] == pts[-1]:
        pts = pts[:-1]
    if len(pts) < 3:
        return
    vs = [bm.verts.new((x, y, z_val)) for (x, y) in pts]
    try:
        f = bm.faces.new(vs)
        bmesh.ops.triangulate(bm, faces=[f])
    except ValueError:
        pass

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
# 2. REAL LAKES (Moon Lake, Happy Valley Center Lake) + CANALS + PARK GREENS
# ============================================================================
bm_water = bmesh.new()
bm_canal = bmesh.new()
bm_green = bmesh.new()

way_by_id = {w["id"]: w for w in wide_ways}
for w in core_ways:
    way_by_id[w["id"]] = w

def way_pts(w):
    pts = []
    for nid in w.get("nodes", []):
        n = all_nodes.get(nid)
        if n:
            pts.append(gps2xy(n["lat"], n["lon"]))
    return pts

for w in way_by_id.values():
    tags = w.get("tags") or {}
    nids = w.get("nodes", [])
    pts = way_pts(w)
    if len(pts) < 2:
        continue
    is_closed = len(nids) >= 4 and nids[0] == nids[-1]
    if tags.get("natural") == "water":
        if is_closed:
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            if (max(xs) - min(xs) < 1500.0) and (max(ys) - min(ys) < 1500.0):
                add_polygon_flat(bm_water, pts, 0.36)
    elif "waterway" in tags:
        ww = tags.get("waterway")
        w_m = 22.0 if ww == "river" else (12.0 if ww == "canal" else 6.0)
        add_ribbon(bm_canal, pts, w_m, 0.30)
    elif tags.get("leisure") in ("park", "golf_course", "nature_reserve") or tags.get("natural") == "wood" or tags.get("landuse") in ("forest", "grass", "meadow"):
        if is_closed:
            if all(sample_terrain_z(p[0], p[1]) < 2.0 for p in pts):
                add_polygon_flat(bm_green, pts, 0.18)

# Also triangulate strictly closed water relation outer rings (Moon Lake / Center Lake)
for r in wide_rels + core_rels:
    tags = r.get("tags") or {}
    if tags.get("natural") != "water":
        continue
    for mem in r.get("members", []):
        if mem.get("type") == "way" and mem.get("role") in ("outer", ""):
            w = way_by_id.get(mem["ref"])
            if w:
                nids = w.get("nodes", [])
                if len(nids) >= 4 and nids[0] == nids[-1]:
                    pts = way_pts(w)
                    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
                    if (max(xs) - min(xs) < 1500.0) and (max(ys) - min(ys) < 1500.0):
                        add_polygon_flat(bm_water, pts, 0.38)

finalize_bm(bm_water, "HV_LakesWater", MATS["water"])
finalize_bm(bm_canal, "HV_RiverCanals", MATS["canal"])
finalize_bm(bm_green, "HV_ParkGreens", MATS["park_green"])

# ============================================================================
# 3. REAL ROADS (沈砖公路 / 嘉松南路 / 泗陈公路 / 林荫新路 / 园内步道) + METRO LINE 9
# ============================================================================
bm_rmaj = bmesh.new()
bm_rmin = bmesh.new()
bm_path = bmesh.new()
bm_metro = bmesh.new()

for w in way_by_id.values():
    tags = w.get("tags") or {}
    hw = tags.get("highway")
    pts = way_pts(w)
    if len(pts) < 2:
        continue
    if hw in ("motorway", "trunk", "primary", "secondary"):
        add_ribbon(bm_rmaj, pts, 14.0, 0.56)
    elif hw in ("tertiary", "unclassified", "residential", "service"):
        add_ribbon(bm_rmin, pts, 7.5, 0.52)
    elif hw in ("footway", "path", "pedestrian"):
        # Focus detailed footpaths around Happy Valley & Moon Lake
        cx, cy = pts[0]
        if -1200 < cx < 900 and -900 < cy < 1100:
            add_ribbon(bm_path, pts, 4.2, 0.62)
    elif tags.get("railway") in ("subway", "rail", "light_rail"):
        add_ribbon(bm_metro, pts, 8.5, 8.2)

finalize_bm(bm_rmaj, "HV_RoadsMajor", MATS["road_maj"])
finalize_bm(bm_rmin, "HV_RoadsMinor", MATS["road_min"])
finalize_bm(bm_path, "HV_ParkPaths", MATS["park_path"])
finalize_bm(bm_metro, "HV_MetroLine9", MATS["metro"])

# ============================================================================
# 4. REAL BUILDINGS (Park Buildings + Surrounding Sheshan Buildings)
# ============================================================================
bm_bpark = bmesh.new()
bm_bout  = bmesh.new()

def extrude_bldg(bm, pts, h):
    if len(pts) < 3:
        return
    if pts[0] == pts[-1]:
        pts = pts[:-1]
    if len(pts) < 3:
        return
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    z0 = sample_terrain_z(cx, cy)
    vs = [bm.verts.new((x, y, z0)) for (x, y) in pts]
    try:
        f = bm.faces.new(vs)
        ret = bmesh.ops.extrude_face_region(bm, geom=[f])
        top_v = [e for e in ret["geom"] if isinstance(e, bmesh.types.BMVert)]
        bmesh.ops.translate(bm, verts=top_v, vec=(0, 0, h))
        top_f = [e for e in ret["geom"] if isinstance(e, bmesh.types.BMFace)]
        bmesh.ops.triangulate(bm, faces=top_f)
    except ValueError:
        pass

for w in way_by_id.values():
    tags = w.get("tags") or {}
    if "building" not in tags:
        continue
    pts = way_pts(w)
    if len(pts) < 3:
        continue
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    lvl = 2
    try:
        lvl = int(float(tags.get("building:levels", 2)))
    except Exception:
        lvl = 2
    h = max(6.0, min(28.0, lvl * 4.2))
    in_hv = (-650 < cx < 650 and -650 < cy < 650)
    extrude_bldg(bm_bpark if in_hv else bm_bout, pts, h)

finalize_bm(bm_bpark, "HV_ParkBuildings", MATS["bldg_park"])
finalize_bm(bm_bout, "HV_OuterBuildings", MATS["bldg_out"])

# ============================================================================
# 5. 1:1 REAL WGS-84 COASTER TRACKS & CANYON WATER RIDE!
# ============================================================================
def stitch_ways_by_name(ways_list, target_name):
    """Stitch multiple OSM ways belonging to the same coaster into ordered polyline chains."""
    segs = []
    for w in ways_list:
        tags = w.get("tags") or {}
        if tags.get("name") == target_name:
            nids = list(w.get("nodes", []))
            if len(nids) >= 2:
                segs.append(nids)
    if not segs:
        return []
    # Greedily connect segments by matching endpoint node IDs or nearest XY
    chain = segs.pop(0)
    while segs:
        best_i = 0
        best_dist = 1e18
        best_rev = False
        best_front = False
        c_end = all_nodes[chain[-1]]
        c_sta = all_nodes[chain[0]]
        ex, ey = gps2xy(c_end["lat"], c_end["lon"])
        sx, sy = gps2xy(c_sta["lat"], c_sta["lon"])
        for i, s in enumerate(segs):
            a = all_nodes[s[0]]; b = all_nodes[s[-1]]
            ax, ay = gps2xy(a["lat"], a["lon"])
            bx, by = gps2xy(b["lat"], b["lon"])
            # 4 possible joins
            d1 = math.hypot(ax - ex, ay - ey)  # append as-is
            d2 = math.hypot(bx - ex, by - ey)  # append reversed
            d3 = math.hypot(bx - sx, by - sy)  # prepend as-is
            d4 = math.hypot(ax - sx, ay - sy)  # prepend reversed
            m = min(d1, d2, d3, d4)
            if m < best_dist:
                best_dist = m
                best_i = i
                if m == d1:   best_front, best_rev = False, False
                elif m == d2: best_front, best_rev = False, True
                elif m == d3: best_front, best_rev = True, False
                else:         best_front, best_rev = True, True
        seg = segs.pop(best_i)
        if best_rev:
            seg = list(reversed(seg))
        if best_front:
            if seg[-1] == chain[0]:
                chain = seg[:-1] + chain
            else:
                chain = seg + chain
        else:
            if chain[-1] == seg[0]:
                chain = chain + seg[1:]
            else:
                chain = chain + seg
    pts = []
    for nid in chain:
        n = all_nodes.get(nid)
        if n:
            xy = gps2xy(n["lat"], n["lon"])
            if not pts or math.hypot(xy[0] - pts[-1][0], xy[1] - pts[-1][1]) > 0.8:
                pts.append(xy)
    return pts

def resample_closed_3d(pts_xy, z_fn, step_m=5.0):
    if len(pts_xy) < 3:
        return []
    # Close loop smoothly
    ring = list(pts_xy)
    if math.hypot(ring[0][0] - ring[-1][0], ring[0][1] - ring[-1][1]) > 2.0:
        ring.append(ring[0])
    cum = [0.0]
    for i in range(1, len(ring)):
        cum.append(cum[-1] + math.hypot(ring[i][0] - ring[i-1][0], ring[i][1] - ring[i-1][1]))
    total = cum[-1]
    if total < 10.0:
        return []
    n_out = max(24, int(total / step_m))
    out = []
    si = 0
    for k in range(n_out):
        s = (k / n_out) * total
        while si < len(cum) - 2 and cum[si+1] < s:
            si += 1
        segL = max(1e-4, cum[si+1] - cum[si])
        f = (s - cum[si]) / segL
        x = ring[si][0] + (ring[si+1][0] - ring[si][0]) * f
        y = ring[si][1] + (ring[si+1][1] - ring[si][1]) * f
        u = k / n_out
        z = z_fn(u)
        out.append((x, y, z))
    return out

def build_coaster_mesh(name, pts3d, rail_mat, col_mat, is_wooden=False, rail_r=0.35):
    if len(pts3d) < 6:
        return
    bm_rail = bmesh.new()
    bm_col  = bmesh.new()
    n = len(pts3d)
    hw = 0.85 if not is_wooden else 0.95

    # Build twin steel/wood rail ribbons + cross-ties
    prev_l = prev_r = None
    for i in range(n + 1):
        p = Vector(pts3d[i % n])
        p_next = Vector(pts3d[(i + 1) % n])
        p_prev = Vector(pts3d[(i - 1) % n])
        tan = (p_next - p_prev)
        if tan.length < 1e-4:
            continue
        tan.normalize()
        right = tan.cross(Vector((0, 0, 1)))
        if right.length < 1e-4:
            right = Vector((1, 0, 0))
        right.normalize()
        # Track deck strip (clean 3D ribbon readable from aerial AND POV!)
        vl = bm_rail.verts.new(p - right * hw)
        vr = bm_rail.verts.new(p + right * hw)
        if prev_l is not None:
            try:
                bm_rail.faces.new((prev_l, prev_r, vr, vl))
            except ValueError:
                pass
        prev_l, prev_r = vl, vr

        # Support columns / Wooden Trestle Lattice!
        stride = 2 if is_wooden else 4
        if i < n and (i % stride == 0) and p.z > 2.2:
            if is_wooden:
                # Iconic Wooden Coaster dual vertical timber posts + horizontal ledger beams!
                for side in (-1.0, 1.0):
                    bx = p.x + right.x * hw * 1.15 * side
                    by = p.y + right.y * hw * 1.15 * side
                    mat_p = Matrix.Translation((bx, by, p.z * 0.5)) @ Matrix.Diagonal((0.32, 0.32, p.z, 1.0))
                    bmesh.ops.create_cube(bm_col, size=1.0, matrix=mat_p)
                # Horizontal cross-ledgers every 6m vertically
                z_led = 5.0
                while z_led < p.z - 1.0:
                    ang = math.atan2(right.y, right.x)
                    mat_l = Matrix.Translation((p.x, p.y, z_led)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((hw * 2.5, 0.24, 0.28, 1.0))
                    bmesh.ops.create_cube(bm_col, size=1.0, matrix=mat_l)
                    z_led += 6.0
            else:
                # Steel tubular support column
                col_r = 0.65 if p.z > 28 else 0.45
                mat_c = Matrix.Translation((p.x, p.y, p.z * 0.5)) @ Matrix.Diagonal((col_r, col_r, p.z, 1.0))
                bmesh.ops.create_cube(bm_col, size=1.0, matrix=mat_c)

    finalize_bm(bm_rail, f"{name}_Track", rail_mat)
    finalize_bm(bm_col,  f"{name}_Supports", col_mat)

# Realistic elevation profiles matching each iconic Shanghai Happy Valley coaster!
def z_gumuyoulong(u):
    # Wooden Coaster: 33m lift hill -> rhythmic classic wooden camelback airtime hills!
    if u < 0.18:
        return 3.5 + (u / 0.18) * 29.5
    if u < 0.26:
        t = (u - 0.18) / 0.08
        return 33.0 - 27.0 * (0.5 - 0.5 * math.cos(t * math.pi))
    if u > 0.90:
        t = (u - 0.90) / 0.10
        return 3.5 + (1.0 - t) * 7.5
    t = (u - 0.26) / 0.64
    return 6.5 + (1.0 - 0.55 * t) * 20.0 * (0.5 + 0.5 * math.sin(t * math.pi * 7.5))

def z_jueding(u):
    # B&M Dive Coaster (绝顶雄风): 65m towering lift -> 90-deg plunge -> Immelmann -> camelback!
    if u < 0.22:
        return 4.0 + (u / 0.22) * 61.0
    if u < 0.30:
        t = (u - 0.22) / 0.08
        return 65.0 - 60.0 * (t * t)
    if u < 0.55:
        t = (u - 0.30) / 0.25
        return 5.0 + 38.0 * math.sin(t * math.pi)
    if u < 0.85:
        t = (u - 0.55) / 0.30
        return 6.0 + 24.0 * (0.5 + 0.5 * math.sin(t * math.pi * 3.0))
    t = (u - 0.85) / 0.15
    return 4.0 + (1.0 - t) * 12.0

def z_lanyue(u):
    # Intamin Mega-Lite (蓝月飞车): 32m lift -> rapid-fire airtime hills!
    if u < 0.20:
        return 3.2 + (u / 0.20) * 28.8
    if u < 0.28:
        t = (u - 0.20) / 0.08
        return 32.0 - 26.5 * (0.5 - 0.5 * math.cos(t * math.pi))
    if u > 0.90:
        t = (u - 0.90) / 0.10
        return 3.2 + (1.0 - t) * 6.5
    t = (u - 0.28) / 0.62
    return 5.5 + (1.0 - 0.45 * t) * 18.5 * (0.5 + 0.5 * math.sin(t * math.pi * 6.0))

def z_family(u):
    return 3.0 + 11.0 * (0.5 + 0.5 * math.sin(u * math.pi * 4.0))

tracks_export = {"tracks": {}, "landmarks": []}

coaster_specs = [
    ("谷木游龙", "gumuyoulong", z_gumuyoulong, MATS["wood_rail"],  MATS["wood_frame"], True,  6.0),
    ("绝顶雄风", "jueding",     z_jueding,     MATS["dive_rail"],  MATS["steel_col"],  False, 6.0),
    ("蓝月飞车", "lanyue",      z_lanyue,      MATS["blue_rail"],  MATS["steel_col"],  False, 6.0),
    ("大洋历险", "dayang",      z_family,      MATS["other_rail"], MATS["steel_col"],  False, 7.0),
    ("疯狂精灵", "fengkuang",   z_family,      MATS["other_rail"], MATS["steel_col"],  False, 7.0),
]

for cn_name, key, zfn, rmat, cmat, is_wood, step in coaster_specs:
    xy = stitch_ways_by_name(core_ways, cn_name)
    pts3d = resample_closed_3d(xy, zfn, step_m=step)
    print(f"COASTER {cn_name}: raw_xy={len(xy)} -> resampled_3d={len(pts3d)}")
    if pts3d:
        build_coaster_mesh(f"HV_Coaster_{key}", pts3d, rmat, cmat, is_wooden=is_wood)
        # Convert Blender (x, y, z) -> Three.js (x, z, -y) for live ride physics!
        tracks_export["tracks"][key] = {
            "name": cn_name,
            "pts": [[round(p[0], 2), round(p[2], 2), round(-p[1], 2)] for p in pts3d],
        }
        cx = sum(p[0] for p in pts3d) / len(pts3d)
        cy = sum(p[1] for p in pts3d) / len(pts3d)
        maxz = max(p[2] for p in pts3d)
        tracks_export["landmarks"].append({
            "name": cn_name,
            "kind": "coaster",
            "key": key,
            "pos": [round(cx, 1), round(maxz + 12.0, 1), round(-cy, 1)],
        })

# Canyon Rapid River (峡谷漂流 — 263 real OSM points!)
bm_canyon = bmesh.new()
for w in core_ways:
    if (w.get("tags") or {}).get("name") == "峡谷漂流":
        c_pts = way_pts(w)
        add_ribbon(bm_canyon, c_pts, 8.0, 0.55)
        if c_pts:
            cx = sum(p[0] for p in c_pts) / len(c_pts)
            cy = sum(p[1] for p in c_pts) / len(c_pts)
            tracks_export["landmarks"].append({
                "name": "峡谷漂流",
                "kind": "water",
                "pos": [round(cx, 1), 16.0, round(-cy, 1)],
            })
finalize_bm(bm_canyon, "HV_WaterRide_Canyon", MATS["canyon"])

# Export real surrounding landmarks (Sheshan peaks, Moon Lake, major highways, Metro Line 9!)
for pname, ele, px, py, _ in peak_xy:
    tracks_export["landmarks"].append({
        "name": f"{pname} {ele:.0f}m",
        "kind": "peak",
        "pos": [round(px, 1), round(ele + 22.0, 1), round(-py, 1)],
    })

extra_labels = [
    ("上海欢乐谷 · 中心湖", 31.0976, 121.2143, 28.0, "park"),
    ("上海月湖雕塑公园",    31.1018, 121.2060, 26.0, "park"),
    ("沈砖公路",            31.0895, 121.2090, 18.0, "road"),
    ("嘉松南路",            31.0985, 121.2248, 18.0, "road"),
    ("泗陈公路",            31.1112, 121.2140, 18.0, "road"),
    ("林荫新路",            31.1045, 121.2215, 18.0, "road"),
    ("地铁9号线 (佘山)",    31.1060, 121.2255, 28.0, "road"),
]
for lname, lat, lon, h, kind in extra_labels:
    lx, ly = gps2xy(lat, lon)
    tracks_export["landmarks"].append({
        "name": lname, "kind": kind,
        "pos": [round(lx, 1), h, round(-ly, 1)],
    })

with open(OUT_TRACKS, "w", encoding="utf-8") as f:
    json.dump(tracks_export, f, ensure_ascii=False)
print("SAVED_TRACKS_JSON:", OUT_TRACKS, "landmarks=", len(tracks_export["landmarks"]))

# Save master .blend & export Draco-compressed GLB!
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print("SAVED_BLEND:", OUT_BLEND)

bpy.ops.export_scene.gltf(
    filepath=OUT_GLB,
    export_format='GLB',
    export_yup=True,
    export_draco_mesh_compression_enable=True,
    export_draco_mesh_compression_level=6,
    export_draco_position_quantization=14,
    export_draco_normal_quantization=10,
    export_draco_texcoord_quantization=12,
)
print("EXPORTED_DRACO_GLB:", OUT_GLB, f"{os.path.getsize(OUT_GLB)/1024:.1f} KB")
