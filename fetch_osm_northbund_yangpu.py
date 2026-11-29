"""
Fetch REAL OpenStreetMap buildings & major roads for Hongkou North Bund (虹口北外滩)
and Yangpu East Bund / Waterfront (杨浦东外滩) and merge cleanly into osm_lujiazui.json!
"""
import json
import math
import os
import urllib.parse
import urllib.request

DIR = r"D:\AI\gemini\shanghai_lujiazui_3towers"
OSM_JSON = os.path.join(DIR, "osm_lujiazui.json")
ORIGIN_LAT = 31.2345
ORIGIN_LON = 121.5064

# Hongkou North Bund + Yangpu East Bund (North of Huangpu River bend!)
SOUTH, WEST, NORTH, EAST = 31.2460, 121.4860, 31.2635, 121.5440

OVERPASS_URLS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]

QUERY = f"""
[out:json][timeout:60];
(
  way["building"]({SOUTH},{WEST},{NORTH},{EAST});
  way["building:part"]({SOUTH},{WEST},{NORTH},{EAST});
  way["highway"~"motorway|trunk|primary|secondary"]({SOUTH},{WEST},{NORTH},{EAST});
);
(._;>;);
out body;
"""


def latlon_to_xy(lat, lon):
    r_lat = 111320.0
    r_lon = 111320.0 * math.cos(math.radians(ORIGIN_LAT))
    return round((lon - ORIGIN_LON) * r_lon, 2), round((lat - ORIGIN_LAT) * r_lat, 2)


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


def main():
    with open(OSM_JSON, "r", encoding="utf-8") as f:
        osm = json.load(f)

    existing_b_ids = {b["id"] for b in osm["buildings"]}
    existing_r_ids = {r.get("id") for r in osm["roads"] if "id" in r}
    print(f"Existing OSM: {len(osm['buildings'])} buildings, {len(osm['roads'])} roads")

    data = None
    encoded = urllib.parse.urlencode({"data": QUERY}).encode("utf-8")
    for url in OVERPASS_URLS:
        print(f"Fetching Hongkou North Bund & Yangpu East Bund from {url} ...")
        try:
            req = urllib.request.Request(url, data=encoded, headers={"User-Agent": "AntigravityShanghai/2.0"})
            with urllib.request.urlopen(req, timeout=65) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                print(f"Success! Elements received: {len(data.get('elements', []))}")
                break
        except Exception as e:
            print(f"Failed {url}: {e}")

    if not data:
        print("OVERPASS_FAILED")
        return

    nodes = {el["id"]: (el["lat"], el["lon"]) for el in data["elements"] if el["type"] == "node"}
    added_b, added_r = 0, 0
    for el in data["elements"]:
        if el["type"] != "way":
            continue
        nds = el.get("nodes", [])
        pts = [latlon_to_xy(*nodes[n]) for n in nds if n in nodes]
        if len(pts) < 2:
            continue
        tags = el.get("tags", {})
        wid = el["id"]
        if "building" in tags or "building:part" in tags:
            if wid in existing_b_ids or len(pts) < 4:
                continue
            if pts[0] == pts[-1]:
                pts = pts[:-1]
            if len(pts) < 3:
                continue
            cx = round(sum(p[0] for p in pts) / len(pts), 2)
            cy = round(sum(p[1] for p in pts) / len(pts), 2)
            osm["buildings"].append({
                "id": wid,
                "name": tags.get("name", tags.get("name:en", "")),
                "pts": pts,
                "cx": cx,
                "cy": cy,
                "h": parse_height(tags),
                "min_h": 0.0,
            })
            existing_b_ids.add(wid)
            added_b += 1
        elif "highway" in tags:
            if wid in existing_r_ids:
                continue
            osm["roads"].append({"id": wid, "hw": tags["highway"], "pts": pts})
            existing_r_ids.add(wid)
            added_r += 1

    with open(OSM_JSON, "w", encoding="utf-8") as f:
        json.dump(osm, f, ensure_ascii=False)
    print(f"MERGED! Added +{added_b} North Bund / Yangpu OSM buildings & +{added_r} roads -> Total: {len(osm['buildings'])} buildings, {len(osm['roads'])} roads")


if __name__ == "__main__":
    main()
