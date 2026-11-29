import json
import os
import urllib.parse
import urllib.request

OUT_DIR = r"D:\AI\gemini\shanghai_lujiazui_3towers\ref_118f"
os.makedirs(OUT_DIR, exist_ok=True)
UA = {"User-Agent": "ShanghaiTowerLookdevBot/1.0 (https://example.org)"}

def fetch_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))

# Query exact known file + search for Shanghai Tower interior / observation deck JPGs on Wikimedia Commons
queries = [
    "https://commons.wikimedia.org/w/api.php?action=query&titles=File:View_on_the_observatory_level_of_Shanghai_Tower.jpg&prop=imageinfo&iiprop=url|mime|size&iiurlwidth=1280&format=json",
    "https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrnamespace=6&gsrsearch=intitle:Shanghai_Tower+filetype:bitmap&gsrlimit=25&prop=imageinfo&iiprop=url|mime|size&iiurlwidth=1280&format=json",
    "https://commons.wikimedia.org/w/api.php?action=query&generator=categorymembers&gcmtitle=Category:Interior_of_Shanghai_Tower&gcmtype=file&gcmlimit=25&prop=imageinfo&iiprop=url|mime|size&iiurlwidth=1280&format=json",
    "https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrnamespace=6&gsrsearch=%22Top+of+Shanghai%22+filetype:bitmap&gsrlimit=15&prop=imageinfo&iiprop=url|mime|size&iiurlwidth=1280&format=json",
]

found = {}
for q in queries:
    try:
        d = fetch_json(q)
        for p in d.get("query", {}).get("pages", {}).values():
            title = p.get("title", "")
            ii = p.get("imageinfo", [{}])[0]
            url = ii.get("thumburl") or ii.get("url")
            if url and title not in found:
                found[title] = url
    except Exception as e:
        print("Query err:", e)

print(f"Found {len(found)} Wikimedia Commons files:")
for t, u in list(found.items()):
    print(" ", t, "->", u)

# Download up to 6 most relevant interior / observation deck photos
keywords = ("observatory", "118", "top of shanghai", "interior", "deck", "view on", "post", "wish", "hall", "floor", "glass")
chosen = []
for t, u in found.items():
    tl = t.lower()
    if any(k in tl for k in keywords) and not tl.endswith(".svg") and not tl.endswith(".png"):
        chosen.append((t, u))

for idx, (t, u) in enumerate(chosen[:6]):
    fname = os.path.join(OUT_DIR, f"ref_{idx:02d}.jpg")
    try:
        req = urllib.request.Request(u, headers=UA)
        with urllib.request.urlopen(req, timeout=20) as r:
            data = r.read()
        with open(fname, "wb") as f:
            f.write(data)
        print(f"Saved {fname} ({len(data):,} bytes) <- {t}")
    except Exception as e:
        print(f"Failed {t}: {e}")
