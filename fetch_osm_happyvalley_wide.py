import json, urllib.request, urllib.parse

# Wider 4.6km x 3.8km WGS-84 bounding box matching the user's Sheshan map:
# Covers: East/West Sheshan (佘山), Xue Shan (薛山), Moon Lake (月湖),
# Happy Valley (上海欢乐谷), Shenzhuan Hwy (沈砖公路), Jiasong South Rd (嘉松南路),
# Sichen Hwy (泗陈公路), Line 9, Linyin New Rd (林荫新路), rivers & surrounding buildings!
S, W, N, E = 31.0840, 121.1860, 31.1160, 121.2360

query = f"""
[out:json][timeout:60];
(
  node({S},{W},{N},{E})["natural"="peak"];
  way({S},{W},{N},{E})["natural"="water"];
  relation({S},{W},{N},{E})["natural"="water"];
  way({S},{W},{N},{E})["waterway"~"river|canal|stream"];
  way({S},{W},{N},{E})["highway"~"motorway|trunk|primary|secondary|tertiary|unclassified|residential|service|footway|path"];
  way({S},{W},{N},{E})["railway"];
  way({S},{W},{N},{E})["building"];
  way({S},{W},{N},{E})["leisure"~"park|golf_course|nature_reserve|theme_park"];
  way({S},{W},{N},{E})["landuse"~"forest|wood|meadow|grass"];
  way({S},{W},{N},{E})["natural"="wood"];
);
out body;
>;
out skel qt;
"""

endpoints = [
    "https://overpass.openstreetmap.fr/api/interpreter",
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]

data = None
for ep in endpoints:
    try:
        req = urllib.request.Request(
            ep,
            data=urllib.parse.urlencode({"data": query}).encode("utf-8"),
            headers={"User-Agent": "ShanghaiHappyValleyWide/1.0"},
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            print("FETCHED_WIDE_FROM:", ep)
            break
    except Exception as e:
        print("FAILED:", ep, e)

if not data:
    raise SystemExit("ALL_WIDE_ENDPOINTS_FAILED")

out_path = r"D:\AI\gemini\shanghai_lujiazui_3towers\osm_happyvalley_wide.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)

els = data.get("elements", [])
peaks = [(e.get("tags", {}).get("name", "?"), e.get("tags", {}).get("ele", "?"), e["lat"], e["lon"])
         for e in els if e["type"] == "node" and (e.get("tags") or {}).get("natural") == "peak"]
bldgs = sum(1 for e in els if e["type"] == "way" and "building" in (e.get("tags") or {}))
waters = sum(1 for e in els if e["type"] in ("way", "relation") and (e.get("tags") or {}).get("natural") == "water")
waterways = sum(1 for e in els if e["type"] == "way" and "waterway" in (e.get("tags") or {}))
roads = sum(1 for e in els if e["type"] == "way" and "highway" in (e.get("tags") or {}))
rails = sum(1 for e in els if e["type"] == "way" and "railway" in (e.get("tags") or {}))

print(f"WIDE_ELEMENTS: {len(els)} | bldgs={bldgs}, waters={waters}, waterways={waterways}, roads={roads}, rails={rails}")
print("PEAKS:", peaks)
