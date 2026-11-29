"""
Audit REAL WGS-84 OSM roads in D:\\AI\\gemini\\shanghai_lujiazui_3towers\\osm_lujiazui.json
and export 35-55 clean, continuous, multi-segment driving polylines to:
    D:\\AI\\gemini\\shanghai_lujiazui_3towers\\web_viewer\\road_paths.json

Strictly verifies EVERY exported lane segment (sampled every 3m) against:
  1. ALL OSM building footprints (ray-casting point-in-polygon + edge clearance)
  2. ALL hero tower footprints & Lujiazui Central Green Park
  3. Huangpu River channel (exact Catmull-Rom S-bend spline)
  4. Underground tunnels / underpasses (excluded by OSM name)

Coordinate convention:
  Blender (bx, by) -> Three.js (tx = bx, tz = -by)
"""
import json
import math
import os
from collections import defaultdict

BASE_DIR = r"D:\AI\gemini\shanghai_lujiazui_3towers"
OSM_PATH = os.path.join(BASE_DIR, "osm_lujiazui.json")
OUT_PATH = os.path.join(BASE_DIR, "web_viewer", "road_paths.json")

ORIGIN_LAT = 31.2345
ORIGIN_LON = 121.5064

HUANGPU_GPS = [
    (31.1420, 121.4580, 265.0),
    (31.1680, 121.4620, 255.0),
    (31.1860, 121.4710, 248.0),
    (31.1940, 121.4840, 242.0),
    (31.2035, 121.4985, 240.0),
    (31.2100, 121.5025, 240.0),
    (31.2165, 121.5005, 235.0),
    (31.2230, 121.4980, 230.0),
    (31.2285, 121.4960, 225.0),
    (31.2330, 121.4946, 225.0),
    (31.2368, 121.4942, 230.0),
    (31.2405, 121.4945, 235.0),
    (31.2442, 121.4968, 240.0),
    (31.2472, 121.5015, 235.0),
    (31.2495, 121.5090, 230.0),
    (31.2518, 121.5190, 230.0),
    (31.2565, 121.5360, 240.0),
    (31.2680, 121.5650, 255.0),
    (31.2900, 121.6100, 275.0),
    (31.3350, 121.6800, 310.0),
    (31.4000, 121.7700, 360.0),
]

TUNNEL_KEYWORDS = ("隧道", "地道", "tunnel", "Tunnel", "地下", "通道")

# Exact hero tower & park exclusions in Blender (bx, by, radius_m)
HERO_EXCLUSIONS = [
    ("Shanghai Tower",             -56.0, -102.2,  68.0),
    ("SWFC",                       104.6,   13.0,  52.0),
    ("Jin Mao Tower",              -48.6,   89.4,  48.0),
    ("Oriental Pearl",            -632.9,  605.5,  62.0),
    ("IFC North",                 -395.4,  294.3,  36.0),
    ("IFC South",                 -470.4,  199.3,  36.0),
    ("Aurora Plaza",              -631.5,    8.1,  35.0),
    ("Citigroup Tower",           -562.6,  -52.6,  34.0),
    ("Super Brand Mall",          -565.0,  355.0,  62.0),
    ("Lujiazui Central Green Park",-225.0, 125.0, 124.0),
]


def latlon_to_xy(lat, lon):
    r_lat = 111320.0
    r_lon = 111320.0 * math.cos(math.radians(ORIGIN_LAT))
    return (lon - ORIGIN_LON) * r_lon, (lat - ORIGIN_LAT) * r_lat


def sample_river_spline(subdivs=8):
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
    for rx, ry, hw in river_pts:
        dx, dy = x - rx, y - ry
        if dx * dx + dy * dy < (hw + pad) ** 2:
            return True
    return False


def point_in_poly(px, py, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / ((yj - yi) or 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def point_to_seg_dist_sq(px, py, x0, y0, x1, y1):
    dx, dy = x1 - x0, y1 - y0
    l2 = dx * dx + dy * dy
    if l2 < 1e-9:
        return (px - x0) ** 2 + (py - y0) ** 2
    t = max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / l2))
    qx, qy = x0 + t * dx, y0 + t * dy
    return (px - qx) ** 2 + (py - qy) ** 2


def point_to_poly_dist(px, py, poly):
    if point_in_poly(px, py, poly):
        return 0.0
    min_d2 = 1e18
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        d2 = point_to_seg_dist_sq(px, py, x0, y0, x1, y1)
        if d2 < min_d2:
            min_d2 = d2
    return math.sqrt(min_d2)


def build_building_grid(buildings, river_pts, cell_size=60.0):
    """Spatial grid index over ALL valid OSM building footprints inside R < 1900m."""
    grid = defaultdict(list)
    indexed = []
    for b in buildings:
        pts = b.get("pts", [])
        if len(pts) < 3:
            continue
        cx, cy = b["cx"], b["cy"]
        if math.hypot(cx, cy) > 1950.0:
            continue
        if is_in_huangpu_river(cx, cy, river_pts, pad=2.0):
            continue
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        minx, maxx = min(xs), max(xs)
        miny, maxy = min(ys), max(ys)
        entry = (minx, miny, maxx, maxy, pts)
        idx = len(indexed)
        indexed.append(entry)
        gx0, gx1 = int((minx - 10.0) // cell_size), int((maxx + 10.0) // cell_size)
        gy0, gy1 = int((miny - 10.0) // cell_size), int((maxy + 10.0) // cell_size)
        for gx in range(gx0, gx1 + 1):
            for gy in range(gy0, gy1 + 1):
                grid[(gx, gy)].append(idx)
    return indexed, grid, cell_size


def point_hits_any_building(px, py, indexed, grid, cell_size, clearance=2.5):
    gx, gy = int(px // cell_size), int(py // cell_size)
    cand = grid.get((gx, gy))
    if not cand:
        return False
    for idx in cand:
        minx, miny, maxx, maxy, poly = indexed[idx]
        if px < minx - clearance or px > maxx + clearance or py < miny - clearance or py > maxy + clearance:
            continue
        if point_to_poly_dist(px, py, poly) < clearance:
            return True
    return False


def point_hits_hero(px, py, pad=1.5):
    for _, ex, ey, er in HERO_EXCLUSIONS:
        if (px - ex) ** 2 + (py - ey) ** 2 < (er + pad) ** 2:
            return True
    return False


def segment_is_clean(p0, p1, river_pts, indexed, grid, cell_size, bldg_clear=2.6, river_pad=11.0, step=4.0):
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    if L < 1.5:
        return False
    mx, my = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    if math.hypot(mx, my) > 1600.0:
        return False
    n_steps = max(2, int(math.ceil(L / step)))
    for i in range(n_steps + 1):
        t = i / float(n_steps)
        px = x0 + dx * t
        py = y0 + dy * t
        if math.hypot(px, py) > 1620.0:
            return False
        if is_in_huangpu_river(px, py, river_pts, pad=river_pad):
            return False
        if point_hits_hero(px, py, pad=1.5):
            return False
        if point_hits_any_building(px, py, indexed, grid, cell_size, clearance=bldg_clear):
            return False
    return True


def poly_length(pts):
    return sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))


def road_width_for_hw(hw, name=""):
    if "世纪大道" in name:
        return 24.0
    if hw in ("motorway", "trunk"):
        return 22.0
    if hw == "primary":
        return 18.0
    if any(k in name for k in ("陆家嘴环路", "中山东", "中山南", "银城")):
        return 17.0
    return 14.5


def simplify_polyline(pts, tol=0.6):
    """Remove near-collinear / redundant vertices to keep exported JSON crisp & smooth."""
    if len(pts) <= 2:
        return pts
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        ax, ay = out[-1]
        bx, by = pts[i]
        cx, cy = pts[i + 1]
        if math.hypot(bx - ax, by - ay) < 3.0:
            continue
        # Perpendicular deviation of B from AC
        dx, dy = cx - ax, cy - ay
        L = math.hypot(dx, dy)
        if L < 1e-6:
            continue
        dev = abs((bx - ax) * dy - (by - ay) * dx) / L
        if dev > tol or math.hypot(bx - ax, by - ay) > 80.0:
            out.append((bx, by))
    if math.hypot(pts[-1][0] - out[-1][0], pts[-1][1] - out[-1][1]) >= 1.5:
        out.append(pts[-1])
    return out


def unit_dir(p0, p1):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1.0
    return dx / L, dy / L


def chain_polylines(chains):
    """
    Greedily stitch adjacent clean OSM polylines that share an endpoint (< 6m)
    and continue in a smooth forward heading (cos_angle > 0.72), preferring same road name.
    """
    active = [dict(c) for c in chains]
    merged = True
    while merged:
        merged = False
        best_pair = None
        best_score = -1e9
        n = len(active)
        for i in range(n):
            ci = active[i]
            pi = ci["pts"]
            if len(pi) < 2:
                continue
            si_start, si_end = pi[0], pi[-1]
            di_end = unit_dir(pi[-2], pi[-1])
            for j in range(n):
                if i == j:
                    continue
                cj = active[j]
                pj = cj["pts"]
                if len(pj) < 2:
                    continue
                # Check end(i) -> start(j)
                d_es = math.hypot(si_end[0] - pj[0][0], si_end[1] - pj[0][1])
                if d_es < 6.0:
                    dj_start = unit_dir(pj[0], pj[1])
                    cos_a = di_end[0] * dj_start[0] + di_end[1] * dj_start[1]
                    if cos_a > 0.72:
                        same_nm = (ci["name"] and ci["name"] == cj["name"])
                        score = cos_a * 2.0 + (3.0 if same_nm else 0.0) - d_es * 0.25
                        if score > best_score:
                            best_score = score
                            best_pair = (i, j, False)
                # Also check end(i) -> end(j) (reverse j)
                d_ee = math.hypot(si_end[0] - pj[-1][0], si_end[1] - pj[-1][1])
                if d_ee < 6.0:
                    dj_rev = unit_dir(pj[-1], pj[-2])
                    cos_a = di_end[0] * dj_rev[0] + di_end[1] * dj_rev[1]
                    if cos_a > 0.72:
                        same_nm = (ci["name"] and ci["name"] == cj["name"])
                        score = cos_a * 2.0 + (3.0 if same_nm else 0.0) - d_ee * 0.25
                        if score > best_score:
                            best_score = score
                            best_pair = (i, j, True)
        if best_pair is not None:
            i, j, rev_j = best_pair
            ci, cj = active[i], active[j]
            pj = list(reversed(cj["pts"])) if rev_j else cj["pts"]
            # Avoid sharp self-loop overlap
            if math.hypot(ci["pts"][0][0] - pj[-1][0], ci["pts"][0][1] - pj[-1][1]) < 4.0 and len(ci["pts"]) + len(pj) < 6:
                continue
            new_pts = ci["pts"] + pj[1:]
            # Keep lane lengths under ~1800m so cars circulate briskly across visible areas
            if poly_length(new_pts) <= 1850.0:
                ci["pts"] = new_pts
                ci["width"] = max(ci["width"], cj["width"])
                if not ci["name"] and cj["name"]:
                    ci["name"] = cj["name"]
                active.pop(j)
                merged = True
    return active


def classify_zone(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    if mx < -1150.0:
        return "puxi_bund"
    if my < -380.0:
        return "pudong_south"
    if math.hypot(mx + 120.0, my - 120.0) < 760.0:
        return "lujiazui_core"
    return "pudong_ring"


def polylines_too_close(pts_a, pts_b, thresh=6.5):
    """Detect duplicate/nearly identical overlapping traces while preserving true dual-carriageway lanes (>= 7m apart)."""
    la, lb = poly_length(pts_a), poly_length(pts_b)
    short, long_ = (pts_a, pts_b) if la <= lb else (pts_b, pts_a)
    hits = 0
    for px, py in short:
        min_d2 = 1e18
        for k in range(len(long_) - 1):
            d2 = point_to_seg_dist_sq(px, py, long_[k][0], long_[k][1], long_[k + 1][0], long_[k + 1][1])
            if d2 < min_d2:
                min_d2 = d2
        if min_d2 < thresh * thresh:
            hits += 1
    return hits >= max(2, int(len(short) * 0.72))


def main():
    with open(OSM_PATH, "r", encoding="utf-8") as f:
        osm = json.load(f)

    river_pts = sample_river_spline(subdivs=8)
    indexed, grid, cell_size = build_building_grid(osm["buildings"], river_pts)
    print(f"Indexed {len(indexed)} OSM building footprints inside R < 1950m (out of {len(osm['buildings'])} total).")

    # 1. Extract all clean sub-polylines from real OSM motorway/trunk/primary/secondary ways
    raw_chains = []
    skipped_tunnels = 0
    total_checked_segs = 0
    clean_segs = 0

    for rd in osm["roads"]:
        hw = rd.get("hw", "")
        if hw not in ("motorway", "trunk", "primary", "secondary"):
            continue
        name = (rd.get("name") or "").strip()
        if any(k in name for k in TUNNEL_KEYWORDS):
            skipped_tunnels += 1
            continue
        pts = rd.get("pts", [])
        if len(pts) < 2:
            continue

        cur = []
        for i in range(len(pts) - 1):
            p0 = (float(pts[i][0]), float(pts[i][1]))
            p1 = (float(pts[i + 1][0]), float(pts[i + 1][1]))
            mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
            if math.hypot(mx, my) > 1600.0:
                if len(cur) >= 2:
                    raw_chains.append({"pts": cur, "width": road_width_for_hw(hw, name), "name": name, "hw": hw})
                cur = []
                continue
            total_checked_segs += 1
            if segment_is_clean(p0, p1, river_pts, indexed, grid, cell_size, bldg_clear=2.6, river_pad=11.0, step=4.0):
                clean_segs += 1
                if not cur:
                    cur = [p0, p1]
                else:
                    cur.append(p1)
            else:
                if len(cur) >= 2:
                    raw_chains.append({"pts": cur, "width": road_width_for_hw(hw, name), "name": name, "hw": hw})
                cur = []
        if len(cur) >= 2:
            raw_chains.append({"pts": cur, "width": road_width_for_hw(hw, name), "name": name, "hw": hw})

    print(f"Skipped {skipped_tunnels} tunnel ways; checked {total_checked_segs} core segments -> {clean_segs} clean segments in {len(raw_chains)} raw chains.")

    # 2. Stitch adjacent clean chains into smooth continuous multi-segment driving polylines
    stitched = chain_polylines(raw_chains)

    # 3. Filter to meaningful continuous driving polylines (>= 130m) and score by zone & importance
    priority_names = ("世纪大道", "陆家嘴环路", "银城中路", "陆家嘴东路", "陆家嘴西路", "中山东一路", "中山东二路", "中山南路", "浦东南路", "浦明路", "张杨路", "东昌路", "延安东路", "浦东大道", "复兴东路", "人民路")
    candidates = []
    for c in stitched:
        pts = simplify_polyline(c["pts"], tol=0.55)
        L = poly_length(pts)
        if len(pts) < 2 or L < 130.0:
            continue
        # Re-verify simplified polyline didn't drift near any building or exclusion!
        ok = True
        for i in range(len(pts) - 1):
            if not segment_is_clean(pts[i], pts[i + 1], river_pts, indexed, grid, cell_size, bldg_clear=2.6, river_pad=11.0, step=3.0):
                ok = False
                break
        if not ok:
            # Fallback to unsimplified points
            pts = c["pts"]
            L = poly_length(pts)
            if L < 130.0:
                continue
        zone = classify_zone(pts)
        nm = c["name"] or "major"
        is_prio = any(pn in nm for pn in priority_names)
        score = L + (240.0 if is_prio else 0.0) + (120.0 if c["hw"] in ("trunk", "primary") else 0.0)
        candidates.append({
            "pts": pts,
            "width": c["width"],
            "name": nm,
            "hw": c["hw"],
            "zone": zone,
            "length": L,
            "score": score,
        })

    # Balanced selection of 46 clean continuous lanes across all 4 zones (target: 35-55 lanes!)
    zone_quotas = {
        "lujiazui_core": 16,
        "puxi_bund":     12,
        "pudong_south":  10,
        "pudong_ring":   10,
    }
    by_zone = defaultdict(list)
    for c in candidates:
        by_zone[c["zone"]].append(c)
    for z in by_zone:
        by_zone[z].sort(key=lambda x: x["score"], reverse=True)

    selected = []
    for z, quota in zone_quotas.items():
        picked = 0
        for c in by_zone[z]:
            if picked >= quota:
                break
            if any(polylines_too_close(c["pts"], s["pts"], thresh=6.5) for s in selected):
                continue
            selected.append(c)
            picked += 1

    # Top up if under 45 lanes from remaining best candidates
    if len(selected) < 46:
        rest = sorted(candidates, key=lambda x: x["score"], reverse=True)
        for c in rest:
            if len(selected) >= 48:
                break
            if c in selected:
                continue
            if any(polylines_too_close(c["pts"], s["pts"], thresh=6.5) for s in selected):
                continue
            selected.append(c)

    # 4. STRICT FINAL AUDIT on exact exported Three.js coordinates (bx = tx, by = -tz)
    export_lanes = []
    audit_bldg_hits = 0
    audit_hero_hits = 0
    audit_river_hits = 0
    audit_samples = 0
    total_len = 0.0

    for c in selected:
        txz_pts = [[round(p[0], 2), round(-p[1], 2)] for p in c["pts"]]
        # Audit converted coordinates directly!
        lane_ok = True
        for i in range(len(txz_pts) - 1):
            bx0, by0 = txz_pts[i][0], -txz_pts[i][1]
            bx1, by1 = txz_pts[i + 1][0], -txz_pts[i + 1][1]
            dx, dy = bx1 - bx0, by1 - by0
            L = math.hypot(dx, dy)
            n_st = max(2, int(math.ceil(L / 3.0)))
            for s in range(n_st + 1):
                t = s / float(n_st)
                px, py = bx0 + dx * t, by0 + dy * t
                audit_samples += 1
                if point_hits_any_building(px, py, indexed, grid, cell_size, clearance=2.2):
                    audit_bldg_hits += 1
                    lane_ok = False
                if point_hits_hero(px, py, pad=1.0):
                    audit_hero_hits += 1
                    lane_ok = False
                if is_in_huangpu_river(px, py, river_pts, pad=10.0):
                    audit_river_hits += 1
                    lane_ok = False
        if lane_ok:
            export_lanes.append({
                "pts": txz_pts,
                "width": round(c["width"], 1),
                "name": c["name"] if c["name"] else "major",
            })
            total_len += c["length"]

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump({"lanes": export_lanes}, f, ensure_ascii=False, indent=2)

    zone_counts = defaultdict(int)
    for c in selected:
        zone_counts[c["zone"]] += 1

    print("=" * 72)
    print(f"EXPORTED: {OUT_PATH}")
    print(f"Clean continuous OSM driving lanes: {len(export_lanes)} (target 35-55)")
    print(f"Zone breakdown: {dict(zone_counts)}")
    print(f"Total road centerline length: {total_len:.1f} m ({total_len/1000.0:.2f} km)")
    print(f"Final 3m-step audit samples: {audit_samples}")
    print(f"Building intersections: {audit_bldg_hits} | Hero/Park intersections: {audit_hero_hits} | River intersections: {audit_river_hits}")
    print("Sample exported lanes:")
    for ln in export_lanes[:10]:
        print(f"  - {ln['name']} (w={ln['width']}m, pts={len(ln['pts'])})")
    print("=" * 72)


if __name__ == "__main__":
    main()
