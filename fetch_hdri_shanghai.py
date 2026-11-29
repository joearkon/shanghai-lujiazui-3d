"""
Fetch real CC0 4K Night / Twilight City HDRI (.exr) from Poly Haven API
(specifically 'shanghai_bund' — a real 360 HDRI captured on the Shanghai Bund at night!
plus 'kiara_9_dusk' for authentic blue-hour -> deep-night HDR reflections).
"""
import json
import os
import urllib.request

HDRI_DIR = r"D:\AI\gemini\shanghai_lujiazui_3towers\hdri"
os.makedirs(HDRI_DIR, exist_ok=True)
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; capybala-blender-skill/1.0)"}

def get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))

def download_hdri(asset_id, res="4k"):
    out_path = os.path.join(HDRI_DIR, f"{asset_id}_{res}.exr")
    if os.path.exists(out_path) and os.path.getsize(out_path) > 100_000:
        print(f"Already cached: {out_path} ({os.path.getsize(out_path):,} bytes)")
        return out_path
    files = get_json(f"https://api.polyhaven.com/files/{asset_id}")
    hdri_map = files.get("hdri", {})
    if res not in hdri_map:
        res = "2k" if "2k" in hdri_map else list(hdri_map.keys())[0]
    fmt = "exr" if "exr" in hdri_map[res] else "hdr"
    url = hdri_map[res][fmt]["url"]
    out_path = os.path.join(HDRI_DIR, f"{asset_id}_{res}.{fmt}")
    print(f"Downloading {asset_id} ({res}.{fmt}) from {url} ...")
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=90) as resp, open(out_path, "wb") as f:
        f.write(resp.read())
    print(f"Saved: {out_path} ({os.path.getsize(out_path):,} bytes)")
    return out_path

if __name__ == "__main__":
    for aid in ("shanghai_bund", "kloppenheim_02_puresky"):
        try:
            download_hdri(aid, res="4k")
        except Exception as e:
            print(f"Failed {aid}: {e}")
