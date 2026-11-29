import json
import os
import urllib.request

OUT_DIR = r"D:\AI\gemini\shanghai_lujiazui_3towers\ref_118f"
UA = {"User-Agent": "ShanghaiTowerLookdevBot/1.0 (https://example.org)"}

def fetch_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))

urls_to_get = [
    "https://commons.wikimedia.org/w/api.php?action=query&titles=File:Shanghai_Tower_Aussichtsplattform.jpg&prop=imageinfo&iiprop=url|mime|size&iiurlwidth=1280&format=json",
    "https://commons.wikimedia.org/w/api.php?action=query&generator=categorymembers&gcmtitle=Category:Interior_of_the_Shanghai_Tower&gcmtype=file&gcmlimit=40&prop=imageinfo&iiprop=url|mime|size&iiurlwidth=1280&format=json",
    "https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrnamespace=6&gsrsearch=上海之巅+OR+上海中心+118&gsrlimit=20&prop=imageinfo&iiprop=url|mime|size&iiurlwidth=1280&format=json",
]

found = {}
for q in urls_to_get:
    try:
        d = fetch_json(q)
        for p in d.get("query", {}).get("pages", {}).values():
            title = p.get("title", "")
            ii = p.get("imageinfo", [{}])[0]
            u = ii.get("thumburl") or ii.get("url")
            if u and title.lower().endswith((".jpg", ".jpeg")):
                found[title] = u
    except Exception as e:
        print("err:", e)

print(f"Found {len(found)} interior photos:")
for idx, (t, u) in enumerate(list(found.items())[:8]):
    fn = os.path.join(OUT_DIR, f"deck_{idx:02d}.jpg")
    try:
        data = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20).read()
        with open(fn, "wb") as f:
            f.write(data)
        print(f"Saved {fn} ({len(data):,} bytes) <- {t}")
    except Exception as e:
        print(f"Fail {t}: {e}")
