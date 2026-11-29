import json, os, urllib.request

RAW_DIR = r"D:\AI\gemini\shanghai_lujiazui_3towers\avatars\raw"
TARGETS = [
    ("asian_female_pink",   "Adults", "Female_Adult_05"),
    ("asian_female_hoodie", "Adults", "Female_Adult_12"),
    ("asian_male_jacket",   "Adults", "Male_Adult_10"),
    ("asian_male_shirt",    "Adults", "Male_Adult_08"),
]

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))

def dl(url, dst):
    if os.path.exists(dst) and os.path.getsize(dst) > 100:
        return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=45) as r, open(dst, "wb") as f:
        f.write(r.read())

for slug, cat, name in TARGETS:
    out_dir = os.path.join(RAW_DIR, slug)
    tex_dir = os.path.join(out_dir, "Textures")
    os.makedirs(tex_dir, exist_ok=True)
    print(f"Downloading {name} -> {slug}...")
    items = fetch_json(f"https://api.github.com/repos/microsoft/Microsoft-Rocketbox/contents/Assets/Avatars/{cat}/{name}")
    for it in items:
        if it["name"].lower().endswith(".fbx"):
            dl(it["download_url"], os.path.join(out_dir, f"{slug}.fbx"))
        elif it["type"] == "dir" and it["name"].lower() == "export":
            for ex in fetch_json(it["url"]):
                if ex["name"].lower().endswith(".fbx"):
                    dl(ex["download_url"], os.path.join(out_dir, f"{slug}.fbx"))
        elif it["type"] == "dir" and it["name"].lower() == "textures":
            tex_items = fetch_json(it["url"])
            for ti in tex_items:
                if ti["type"] == "file":
                    dl(ti["download_url"], os.path.join(tex_dir, ti["name"]))
    print(f"  Done {slug}: {len(os.listdir(tex_dir))} textures")
print("ALL_ASIAN_ROCKETBOX_DOWNLOADED")
