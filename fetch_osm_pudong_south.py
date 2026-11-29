"""
Fetch REAL OpenStreetMap buildings, building:part & road network (including tertiary/residential)
for Pudong South / Lujiazui South / Riverside / Babai Ban / Weifang / Tangqiao:
  lat 31.2185 .. 31.2355, lon 121.4975 .. 121.5360
Merges cleanly (deduplicated by OSM way ID) into osm_lujiazui.json!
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

OVERPASS_URLS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]

BOXES = [
    ("PudongSouth_Riverside_Lujiazui", 31.2185, 121.4975, 31.2355, 121.5190),
    ("PudongSE_Babaiban_Weifang",      31.2185, 121.5190, 31.2355, 121.5360),
]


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

    existing_b = {b["id"] for b in osm["buildings"]}
    existing_r = {r.get("id") for r in osm["roads"] if "id" in r}
    total_ab, total_ar = 0, 0

    for label, s, w, n, e in BOXES:
        q = f"""
[out:json][timeout:55];
(
  way["building"]({s},{w},{n},{e});
  way["building:part"]({s},{w},{n},{e});
  way["highway"~"motorway|trunk|primary|secondary|tertiary|residential"]({s},{w},{n},{e});
);
(._;>;);
out body;
"""
        encoded = urllib.parse.urlencode({"data": q}).encode("utf-8")
        data = None
        for url in OVERPASS_URLS:
            print(f"[{label}] Querying {url} ...")
            try:
                req = urllib.request.Request(url, data=encoded, headers={"User-Agent": "AntigravityShanghai/2.2"})
                with urllib.request.urlopen(req, timeout=60) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    print(f"[{label}] Received {len(data.get('elements', []))} elements!")
                    break
            except Exception as exc:
                print(f"[{label}] Failed {url}: {exc}")
        if not data:
            continue

        nodes = {el["id"]: (el["lat"], el["lon"]) for el in data["elements"] if el["type"] == "node"}
        ab, ar = 0, 0
        for el in data["elements"]:
            if el["type"] != "way":
                continue
            pts = [latlon_to_xy(*nodes[nd]) for nd in el.get("nodes", []) if nd in nodes]
            if len(pts) < 2:
                continue
            tags = el.get("tags", {})
            wid = el["id"]
            if "building" in tags or "building:part" in tags:
                if wid in existing_b or len(pts) < 4:
                    continue
                if pts[0] == pts[-1]:
                    pts = pts[:-1]
                if len(pts) < 3:
                    continue
                cx = round(sum(p[0] for p in pts) / len(pts), 2)
                cy = round(sum(p[1] for p in pts) / len(pts), 2)
                osm["buildings"].append({
                    "id": wid, "name": tags.get("name", ""), "pts": pts,
                    "cx": cx, "cy": cy, "h": parse_height(tags), "min_h": 0.0,
                })
                existing_b.add(wid)
                ab += 1
            elif "highway" in tags:
                if wid in existing_r:
                    continue
                osm["roads"].append({"id": wid, "hw": tags["highway"], "pts": pts})
                existing_r.add(wid)
                ar += 1
        print(f"[{label}] Added +{ab} buildings, +{ar} roads.")
        total_ab += ab
        total_ar += ar

    with open(OSM_JSON, "w", encoding="utf-8") as f:
        json.dump(osm, f, ensure_ascii=False)
    print(f"DONE! Total added +{total_ab} buildings, +{total_ar} roads. Grand total: {len(osm['buildings'])} buildings, {len(osm['roads'])} roads.")


if __name__ == "__main__":
    main()
