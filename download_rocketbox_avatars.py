"""
Download 3 selected Microsoft Rocketbox (MIT License) avatars + convert 12MB .tga textures
to crisp 1024x1024 JPG/PNG for lightweight WebGL GLB export!
Selected avatars for Shanghai Tower 118F Observation Deck:
  1. Professions/Business_Female_03 -> business_female
  2. Professions/Business_Male_02   -> business_male
  3. Adults/Female_Adult_09         -> casual_female
"""
import json
import os
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

BASE_DIR = r"D:\AI\gemini\shanghai_lujiazui_3towers\avatars\raw"
os.makedirs(BASE_DIR, exist_ok=True)

AVATARS = [
    ("Professions", "Business_Female_03", "business_female"),
    ("Professions", "Business_Male_02",   "business_male"),
    ("Adults",      "Female_Adult_09",    "casual_female"),
]


def gh_ls(path):
    url = f"https://api.github.com/repos/microsoft/Microsoft-Rocketbox/contents/{path}"
    req = urllib.request.Request(url, headers={"User-Agent": "AntigravityShanghai/2.3"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def download_file(url, dst):
    if os.path.exists(dst) and os.path.getsize(dst) > 1000:
        return dst
    req = urllib.request.Request(url, headers={"User-Agent": "AntigravityShanghai/2.3"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    with open(dst, "wb") as f:
        f.write(data)
    return dst


def main():
    tasks = []
    for cat, name, slug in AVATARS:
        av_dir = os.path.join(BASE_DIR, slug)
        tex_dir = os.path.join(av_dir, "Textures")
        os.makedirs(tex_dir, exist_ok=True)

        # Find FBX (prefer main lightweight .fbx, not _facial.fbx)
        exp_items = gh_ls(f"Assets/Avatars/{cat}/{name}/Export")
        fbx_item = next((x for x in exp_items if x["name"].lower() == f"{name.lower()}.fbx"), None)
        if not fbx_item:
            fbx_item = next(x for x in exp_items if x["name"].lower().endswith(".fbx"))
        tasks.append((fbx_item["download_url"], os.path.join(av_dir, f"{slug}.fbx"), False))

        # Find needed color, normal, opacity textures (skip huge wrinkle/specular maps to keep GLB lightweight!)
        tex_items = gh_ls(f"Assets/Avatars/{cat}/{name}/Textures")
        for x in tex_items:
            fn = x["name"].lower()
            if fn.endswith(".tga") or fn.endswith(".png") or fn.endswith(".jpg"):
                if "wrinkle" in fn or "specular" in fn:
                    continue
                tasks.append((x["download_url"], os.path.join(tex_dir, x["name"]), True))

    print(f"Downloading {len(tasks)} Rocketbox files in parallel...")
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(download_file, url, dst) for (url, dst, _) in tasks]
        for fut in futs:
            p = fut.result()
            print(f"  OK {os.path.basename(p)} ({os.path.getsize(p)//1024} KB)")

    # Convert 12MB .tga files to crisp 1024x1024 PNG/JPG (keeping alpha for opacity maps!)
    for cat, name, slug in AVATARS:
        tex_dir = os.path.join(BASE_DIR, slug, "Textures")
        for fn in os.listdir(tex_dir):
            if not fn.lower().endswith(".tga"):
                continue
            src = os.path.join(tex_dir, fn)
            im = Image.open(src)
            im.thumbnail((1024, 1024), Image.Resampling.LANCZOS)
            stem = os.path.splitext(fn)[0]
            if "opacity" in fn.lower() or im.mode == "RGBA":
                dst = os.path.join(tex_dir, stem + ".png")
                im.save(dst, optimize=True)
            else:
                dst = os.path.join(tex_dir, stem + ".jpg")
                im.convert("RGB").save(dst, quality=86)
            print(f"  Converted {slug}/{fn} -> {os.path.basename(dst)} ({os.path.getsize(dst)//1024} KB)")

    print("ALL 3 MICROSOFT ROCKETBOX AVATARS DOWNLOADED & OPTIMIZED!")


if __name__ == "__main__":
    main()
