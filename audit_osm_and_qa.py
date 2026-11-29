"""Audit OSM building footprints/heights vs placed hero landmarks in our 1:1 scene."""
import json
import math

OSM_PATH = r"D:\AI\gemini\shanghai_lujiazui_3towers\osm_lujiazui.json"
d = json.load(open(OSM_PATH, encoding="utf-8"))
lms = d["landmarks"]
bldgs = d["buildings"]

print(f"Total OSM buildings: {len(bldgs)} (with explicit height: {sum(1 for b in bldgs if b['h'])})")
print("\n=== OSM NAMED LANDMARK MATCHES ===")
for kw in ["上海中心", "环球金融", "金茂", "东方明珠", "国金", "震旦", "花旗", "中银", "交银", "未来资产", "和平饭店", "海关", "正大广场"]:
    ms = [b for b in bldgs if kw in b["name"]]
    if ms:
        best = max(ms, key=lambda x: (x["h"] or 0))
        print(f"  OSM {kw:6s} -> name={best['name']!r:20s} cx={best['cx']:7.1f} cy={best['cy']:7.1f} h={best['h']}")

print("\n=== PLACED HERO LANDMARKS vs NEAREST OSM BUILDING ===")
for k, v in lms.items():
    near = sorted(bldgs, key=lambda b: math.hypot(b["cx"] - v["x"], b["cy"] - v["y"]))[:3]
    best_tall = max(near, key=lambda b: (b["h"] or 0))
    dist = math.hypot(best_tall["cx"] - v["x"], best_tall["cy"] - v["y"])
    print(f"  {k:16s} placed=({v['x']:7.1f},{v['y']:7.1f}, h={v['h']:5.1f}) | OSM dist={dist:5.1f}m cx={best_tall['cx']:7.1f} cy={best_tall['cy']:7.1f} h={best_tall['h']} name={best_tall['name']!r}")
