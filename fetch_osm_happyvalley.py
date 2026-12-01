import json, urllib.request, urllib.parse

# Real WGS-84 bounding box for Shanghai Happy Valley (上海欢乐谷, Sheshan, Songjiang)
# Center approx: 31.0975 N, 121.2145 E
S, W, N, E = 31.0910, 121.2055, 31.1045, 121.2235

query = f"""
[out:json][timeout:45];
(
  node({S},{W},{N},{E})["attraction"];
  way({S},{W},{N},{E})["attraction"];
  relation({S},{W},{N},{E})["attraction"];
  way({S},{W},{N},{E})["roller_coaster"];
  way({S},{W},{N},{E})["building"];
  way({S},{W},{N},{E})["natural"="water"];
  relation({S},{W},{N},{E})["natural"="water"];
  way({S},{W},{N},{E})["waterway"];
  way({S},{W},{N},{E})["highway"];
  way({S},{W},{N},{E})["leisure"];
  node({S},{W},{N},{E})["tourism"];
  way({S},{W},{N},{E})["tourism"];
);
out body;
>;
out skel qt;
"""

endpoints = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.openstreetmap.fr/api/interpreter",
]

data = None
for ep in endpoints:
    try:
        req = urllib.request.Request(
            ep,
            data=urllib.parse.urlencode({"data": query}).encode("utf-8"),
            headers={"User-Agent": "ShanghaiHappyValley1to1/1.0"},
        )
        with urllib.request.urlopen(req, timeout=45) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            print("FETCHED_FROM:", ep)
            break
    except Exception as e:
        print("FAILED:", ep, e)

if not data:
    raise SystemExit("ALL_OVERPASS_ENDPOINTS_FAILED")

out_path = r"D:\AI\gemini\shanghai_lujiazui_3towers\osm_happyvalley.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)

els = data.get("elements", [])
nodes = {e["id"]: e for e in els if e["type"] == "node"}
ways = [e for e in els if e["type"] == "way"]
rels = [e for e in els if e["type"] == "relation"]

attractions = []
coasters = []
buildings = 0
waters = 0
paths = 0

for e in els:
    tags = e.get("tags") or {}
    if not tags:
        continue
    if "attraction" in tags or "roller_coaster" in tags or tags.get("tourism") == "attraction":
        name = tags.get("name") or tags.get("name:zh") or tags.get("name:en") or "(unnamed)"
        kind = tags.get("attraction") or tags.get("roller_coaster") or tags.get("tourism")
        attractions.append((e["type"], e["id"], kind, name, len(e.get("nodes", []))))
        if kind == "roller_coaster" or "roller_coaster" in tags:
            coasters.append((name, e["id"], len(e.get("nodes", []))))
    if "building" in tags:
        buildings += 1
    if tags.get("natural") == "water" or "waterway" in tags:
        waters += 1
    if "highway" in tags:
        paths += 1

print(f"TOTAL_ELEMENTS: {len(els)} (nodes={len(nodes)}, ways={len(ways)}, rels={len(rels)})")
print(f"SUMMARY: buildings={buildings}, waters={waters}, paths/roads={paths}, attractions={len(attractions)}, coasters={len(coasters)}")
print("\n=== ATTRACTIONS & RIDES IN OSM ===")
for t, eid, kind, name, ncnt in sorted(attractions, key=lambda x: (x[2], x[3])):
    print(f"  [{t}:{eid}] {kind:18s} | pts={ncnt:3d} | {name}")
