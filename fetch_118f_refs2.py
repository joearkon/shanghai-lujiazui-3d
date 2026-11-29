import json
import os
import urllib.request

OUT_DIR = r"D:\AI\gemini\shanghai_lujiazui_3towers\ref_118f"
UA = {"User-Agent": "ShanghaiTowerLookdevBot/1.0 (https://example.org)"}

def fetch_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))

queries = [
    "https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrnamespace=6&gsrsearch=Shanghai+Tower+118&gsrlimit=20&prop=imageinfo&iiprop=url|mime|size&iiurlwidth=1280&format=json",
    "https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrnamespace=6&gsrsearch=Shanghai+Tower+observatory&gsrlimit=20&prop=imageinfo&iiprop=url|mime|size&iiurlwidth=1280&format=json",
    "https://commons.wikimedia.org/w/api.php?action=query&generator=categorymembers&gcmtitle=Category:Shanghai_Tower_interior&gcmtype=file&gcmlimit=25&prop=imageinfo&iiprop=url|mime|size&iiurlwidth=1280&format=json",
    "https://commons.wikimedia.org/w/api.php?action=query&generator=categorymembers&gcmtitle=Category:Top_of_Shanghai_Observatory&gcmtype=file&gcmlimit=25&prop=imageinfo&iiprop=url|mime|size&iiurlwidth=1280&format=json",
]

found = {}
for q in queries:
    try:
        d = fetch_json(q)
        for p in d.get("query", {}).get("pages", {}).values():
            title = p.get("title", "")
            ii = p.get("imageinfo", [{}])[0]
            url = ii.get("thumburl") or ii.get("url")
            if url and title not in found and title.lower().endswith((".jpg", ".jpeg")):
                found[title] = url
    except Exception as e:
        print("err:", e)

print(f"Found {len(found)} JPGs:")
for i, (t, u) in enumerate(found.items()):
    print(f" [{i}] {t}")

# Pick best interior ones
picks = []
for t, u in found.items():
    tl = t.lower()
    if any(k in tl for k in ("118", "interior", "observat", "top of shanghai", "post", "wish", "inside", "deck", "hall")):
        if "view on the observatory level" not in tl and "from shanghai tower" not in tl:
            picks.append((t, u))

for idx, (t, u) in enumerate(picks[:5], start=1):
    fn = os.path.join(OUT_DIR, f"interior_{idx:02d}.jpg")
    try:
        req = urllib.request.Request(u, headers=UA)
        data = urllib.request.urlopen(req, timeout=20).read()
        with open(fn, "wb") as f:
            f.write(data)
        print(f"Saved {fn} ({len(data):,} bytes) <- {t}")
    except Exception as e:
        print(f"Fail {t}: {e}")
