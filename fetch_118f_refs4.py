import json
import os
import urllib.parse
import urllib.request

OUT_DIR = r"D:\AI\gemini\shanghai_lujiazui_3towers\ref_118f"
UA = {"User-Agent": "ShanghaiTowerLookdevBot/1.0 (https://example.org)"}

def search_commons(term, limit=25):
    q = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query",
        "generator": "search",
        "gsrnamespace": "6",
        "gsrsearch": term,
        "gsrlimit": str(limit),
        "prop": "imageinfo",
        "iiprop": "url|mime|size",
        "iiurlwidth": "1280",
        "format": "json",
    })
    d = json.loads(urllib.request.urlopen(urllib.request.Request(q, headers=UA), timeout=15).read().decode("utf-8"))
    out = {}
    for p in d.get("query", {}).get("pages", {}).values():
        t = p.get("title", "")
        ii = p.get("imageinfo", [{}])[0]
        u = ii.get("thumburl") or ii.get("url")
        if u and t.lower().endswith((".jpg", ".jpeg")):
            out[t] = u
    return out

found = {}
for term in ["上海之巅", "上海中心 观光厅", "Shanghai Tower 118th", "Shanghai Tower Top of Shanghai"]:
    try:
        found.update(search_commons(term, 15))
    except Exception as e:
        print("err:", term, e)

print(f"Found {len(found)} photos:")
for idx, (t, u) in enumerate(list(found.items())[:8], start=1):
    fn = os.path.join(OUT_DIR, f"deck_{idx:02d}.jpg")
    try:
        data = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20).read()
        with open(fn, "wb") as f:
            f.write(data)
        print(f"Saved {fn} ({len(data):,} bytes) <- {t}")
    except Exception as e:
        print(f"Fail {t}: {e}")
