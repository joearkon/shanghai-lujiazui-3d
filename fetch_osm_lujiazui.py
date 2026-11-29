"""
Fetch real OpenStreetMap (Overpass API) data for Shanghai Lujiazui, Huangpu River,
and Puxi Bund so the 3D scene matches real-world coordinates, building footprints,
heights, roads, and river geometry (1 unit = 1 meter, origin = centroid of Three-Piece Suite).
"""
import json
import math
import os
import urllib.request
import urllib.parse

OUT_DIR = r"D:\AI\gemini\shanghai_lujiazui_3towers"
os.makedirs(OUT_DIR, exist_ok=True)
OUT_JSON = os.path.join(OUT_DIR, "osm_lujiazui.json")

# Local origin: center of the Three-Piece Suite triangle (Jin Mao / SWFC / Shanghai Tower)
ORIGIN_LAT = 31.2345
ORIGIN_LON = 121.5064

# Bounding box covering Lujiazui peninsula, Huangpu River bend, Puxi Bund & surrounding skyline (~3.6km x 3.6km)
SOUTH, WEST, NORTH, EAST = 31.2200, 121.4830, 31.2510, 121.5230

OVERPASS_URLS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]

QUERY = f"""
[out:json][timeout:90];
(
  way["building"]({SOUTH},{WEST},{NORTH},{EAST});
  way["building:part"]({SOUTH},{WEST},{NORTH},{EAST});
  way["highway"~"motorway|trunk|primary|secondary|tertiary"]({SOUTH},{WEST},{NORTH},{EAST});
  way["natural"="water"]({SOUTH},{WEST},{NORTH},{EAST});
  relation["natural"="water"]({SOUTH},{WEST},{NORTH},{EAST});
  way["waterway"="riverbank"]({SOUTH},{WEST},{NORTH},{EAST});
);
(._;>;);
out body;
"""

def latlon_to_xy(lat, lon):
    """Convert WGS84 lat/lon to local meters (+X = East, +Y = North)."""
    r_lat = 111320.0
    r_lon = 111320.0 * math.cos(math.radians(ORIGIN_LAT))
    x = (lon - ORIGIN_LON) * r_lon
    y = (lat - ORIGIN_LAT) * r_lat
    return round(x, 2), round(y, 2)

def parse_height(tags):
    for key in ("height", "building:height"):
        val = tags.get(key)
        if val:
            s = str(val).lower().replace("m", "").replace(" ", "").strip()
            try:
                h = float(s)
                if 3.0 <= h <= 700.0:
                    return h
            except ValueError:
                pass
    for key in ("building:levels", "levels"):
        val = tags.get(key)
        if val:
            try:
                lv = float(str(val).split(";")[0].strip())
                if 1 <= lv <= 150:
                    return lv * 3.8
            except ValueError:
                pass
    return None

def fetch():
    data = None
    last_err = None
    encoded = urllib.parse.urlencode({"data": QUERY}).encode("utf-8")
    for url in OVERPASS_URLS:
        print(f"Trying Overpass endpoint: {url} ...")
        try:
            req = urllib.request.Request(
                url,
                data=encoded,
                headers={"User-Agent": "AntigravityBlenderShanghai/1.0"},
            )
            with urllib.request.urlopen(req, timeout=95) as resp:
                raw = resp.read().decode("utf-8")
                data = json.loads(raw)
                print(f"Success! Elements received: {len(data.get('elements', []))}")
                break
        except Exception as e:
            print(f"Failed {url}: {e}")
            last_err = e
    if data is None:
        raise RuntimeError(f"All Overpass endpoints failed: {last_err}")

    nodes = {}
    for el in data["elements"]:
        if el["type"] == "node":
            nodes[el["id"]] = (el["lat"], el["lon"])

    buildings = []
    roads = []
    water_ways = []
    ways_by_id = {}

    for el in data["elements"]:
        if el["type"] != "way":
            continue
        nds = el.get("nodes", [])
        pts = [latlon_to_xy(*nodes[n]) for n in nds if n in nodes]
        if len(pts) < 2:
            continue
        ways_by_id[el["id"]] = pts
        tags = el.get("tags", {})

        if "building" in tags or "building:part" in tags:
            if len(pts) >= 4:
                if pts[0] == pts[-1]:
                    pts = pts[:-1]
                if len(pts) >= 3:
                    cx = sum(p[0] for p in pts) / len(pts)
                    cy = sum(p[1] for p in pts) / len(pts)
                    h = parse_height(tags)
                    name = tags.get("name:zh") or tags.get("name") or tags.get("name:en") or ""
                    buildings.append({
                        "id": el["id"],
                        "name": name,
                        "h": round(h, 1) if h else None,
                        "min_h": round(float(str(tags.get("min_height", "0")).replace("m", "").strip() or 0), 1)
                                 if str(tags.get("min_height", "0")).replace("m", "").replace(".", "").strip().isdigit() else 0.0,
                        "cx": round(cx, 1),
                        "cy": round(cy, 1),
                        "pts": pts,
                        "btype": tags.get("building", "yes"),
                        "is_part": "building:part" in tags,
                    })
        elif "highway" in tags:
            roads.append({
                "hw": tags["highway"],
                "name": tags.get("name", ""),
                "pts": pts,
            })
        elif tags.get("natural") == "water" or tags.get("waterway") == "riverbank":
            water_ways.append({
                "name": tags.get("name", ""),
                "pts": pts,
            })

    # Extract relation outer ways for Huangpu River if any
    for el in data["elements"]:
        if el["type"] == "relation":
            tags = el.get("tags", {})
            if tags.get("natural") == "water" or "黄浦江" in tags.get("name", ""):
                for mem in el.get("members", []):
                    if mem.get("type") == "way" and mem.get("role") in ("outer", "") and mem["ref"] in ways_by_id:
                        water_ways.append({
                            "name": tags.get("name", "Huangpu River"),
                            "pts": ways_by_id[mem["ref"]],
                        })

    # Key real-world GPS landmarks converted to exact local XY meters
    landmarks_gps = {
        "shanghai_tower":    (31.23355, 121.50550, 632.0),
        "jin_mao_tower":     (31.23532, 121.50592, 420.5),
        "swfc":              (31.23474, 121.50773, 492.0),
        "oriental_pearl":    (31.23970, 121.49980, 468.0),
        "ifc_south":         (31.23615, 121.50155, 250.0),
        "ifc_north":         (31.23705, 121.50205, 260.0),
        "aurora_plaza":      (31.23525, 121.49950, 185.0),
        "citigroup_tower":   (31.23350, 121.50070, 180.0),
        "boc_tower":         (31.23815, 121.50300, 226.0),
        "bocom_tower":       (31.23740, 121.50550, 265.0),
        "mirae_asset":       (31.23420, 121.50030, 180.0),
        "lujiazui_ring":     (31.23850, 121.50140, 10.0),
        "peace_hotel":       (31.24000, 121.49060, 77.0),
        "customs_house":     (31.23690, 121.49020, 79.0),
        "spdb_bund":         (31.23600, 121.49000, 52.0),
        "bund_center":       (31.23360, 121.48780, 198.0),
    }
    landmarks = {}
    for k, (la, lo, h) in landmarks_gps.items():
        x, y = latlon_to_xy(la, lo)
        landmarks[k] = {"x": x, "y": y, "h": h, "lat": la, "lon": lo}

    out = {
        "origin": {"lat": ORIGIN_LAT, "lon": ORIGIN_LON},
        "landmarks": landmarks,
        "buildings": buildings,
        "roads": roads,
        "water_ways": water_ways,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)

    print(f"Saved {OUT_JSON}:")
    print(f"  Buildings: {len(buildings)} (with height: {sum(1 for b in buildings if b['h'])})")
    print(f"  Roads:     {len(roads)}")
    print(f"  Water:     {len(water_ways)}")
    for k, v in landmarks.items():
        print(f"  Landmark {k:16s}: ({v['x']:7.1f}, {v['y']:7.1f}) h={v['h']}")

if __name__ == "__main__":
    fetch()
