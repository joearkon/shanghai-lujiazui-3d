"""
Generate high-resolution architectural LED media-facade textures with realistic
horizontal LED louver scanlines & dot-pitch pixel structure for:
  1. led_sh_tower_crown.png  - Shanghai Tower slanted top crown ring LED
  2. led_tower_ilovesh.png   - Three-Piece Suite synchronized 'I ♥ SH' media facade
  3. led_aurora.png          - Aurora Plaza (震旦国际大楼) giant waterfront LED screen
  4. led_citigroup.png       - Citigroup Tower (花旗集团 citi) giant riverfront LED wall
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT_DIR = r"D:\AI\gemini\shanghai_lujiazui_3towers\textures"
os.makedirs(OUT_DIR, exist_ok=True)

FONT_ZH_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_ZH_HEI  = r"C:\Windows\Fonts\simhei.ttf"
FONT_EN_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_SEGOE   = r"C:\Windows\Fonts\segoeuib.ttf"

def load_font(paths, size):
    for p in paths:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()

def apply_led_louver_grid(img, row_pitch=6, col_pitch=4, min_gap=0.22):
    """Add authentic architectural LED louver scanlines & dot-pitch feel."""
    arr = np.asarray(img, dtype=np.float32)
    h, w = arr.shape[:2]
    y = np.arange(h)[:, None]
    x = np.arange(w)[None, :]
    row_mask = np.where((y % row_pitch) < max(1, row_pitch - 2), 1.0, min_gap)
    col_mask = np.where((x % col_pitch) < max(1, col_pitch - 1), 1.0, 0.72)
    grid = (row_mask * col_mask)[:, :, None]
    arr[:, :, :3] = np.clip(arr[:, :, :3] * grid, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), mode=img.mode)

def draw_heart(draw, cx, cy, r, fill, outline=None):
    """Draw a crisp symmetric vector heart centered at (cx, cy) with radius r."""
    pts = []
    for i in range(96):
        t = 2.0 * math.pi * i / 96.0
        hx = 16.0 * (math.sin(t) ** 3)
        hy = -(13.0 * math.cos(t) - 5.0 * math.cos(2*t) - 2.0 * math.cos(3*t) - math.cos(4*t))
        pts.append((cx + hx * (r / 16.5), cy + hy * (r / 16.5)))
    draw.polygon(pts, fill=fill, outline=outline)

def make_shanghai_tower_crown():
    """2048x256 seamless panoramic crown LED welcome marquee for Shanghai Tower top (deep dark-glass backdrop + crisp LED text!)."""
    W, H = 2048, 256
    img = Image.new("RGB", (W, H), (3, 7, 16))
    draw = ImageDraw.Draw(img)
    # Subtle thin architectural cyan/gold trim bars
    draw.rectangle([0, 12, W, 17], fill=(40, 145, 220))
    draw.rectangle([0, H - 17, W, H - 12], fill=(195, 148, 65))

    f_en = load_font([FONT_SEGOE, FONT_EN_BOLD], 76)
    f_zh = load_font([FONT_ZH_BOLD, FONT_ZH_HEI], 84)

    # Half 1: Welcome to Shanghai (Chinese + English)
    draw.text((34, 78), "欢迎来到上海", font=f_zh, fill=(248, 206, 102))
    draw.text((575, 84), "WELCOME", font=f_en, fill=(115, 210, 255))
    # Half 2: I ♥ SH • 魔都陆家嘴
    draw.text((1045, 80), "I", font=f_en, fill=(248, 242, 224))
    draw_heart(draw, 1142, 126, 38, fill=(240, 32, 72))
    draw.text((1205, 80), "SH", font=f_en, fill=(248, 242, 224))
    draw.text((1370, 78), "魔都陆家嘴", font=f_zh, fill=(248, 206, 102))
    draw.text((1825, 92), "2026", font=load_font([FONT_EN_BOLD], 62), fill=(105, 200, 250))

    glow = img.filter(ImageFilter.GaussianBlur(radius=3))
    img = Image.fromarray(np.clip(np.asarray(img, np.float32) * 0.90 + np.asarray(glow, np.float32) * 0.30, 0, 255).astype(np.uint8))
    img = apply_led_louver_grid(img, row_pitch=6, col_pitch=4, min_gap=0.14)
    out = os.path.join(OUT_DIR, "led_sh_tower_crown.png")
    img.save(out)
    print("Saved:", out)

def make_tower_ilovesh():
    """
    1024x2048 vertical architectural media-facade texture for the Three-Piece Suite.
    Features crisp bold 'I ♥ SH' + upward light-wave energy chevrons & horizontal LED ribs.
    Black background so it can be cleanly added/screened over glass curtain walls in Cycles!
    """
    W, H = 1024, 2048
    img = Image.new("RGB", (W, H), (0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Subtle vertical architectural light columns & horizontal energy bands
    for y_pos in range(40, H - 40, 28):
        # Energy gradient stronger toward middle-upper display zone
        alpha = 0.25 + 0.35 * math.sin(math.pi * y_pos / H)
        c = (int(45 * alpha), int(160 * alpha), int(255 * alpha))
        draw.rectangle([40, y_pos, W - 40, y_pos + 5], fill=c)

    # Upward decorative chevrons in lower-mid zone (giving upward motion feel!)
    for cy in (1680, 1540, 1400):
        pts = [(160, cy + 40), (W // 2, cy - 35), (W - 160, cy + 40),
               (W - 160, cy + 62), (W // 2, cy - 13), (160, cy + 62)]
        draw.polygon(pts, fill=(255, 195, 75))

    # Huge ultra-legible vertical stack:  I  /  ♥  /  S H  in prime visibility zone (30%..78% height)
    f_huge = load_font([FONT_EN_BOLD, FONT_SEGOE], 340)
    f_sh   = load_font([FONT_EN_BOLD, FONT_SEGOE], 300)
    f_sub  = load_font([FONT_ZH_BOLD, FONT_ZH_HEI], 140)

    # Centered "I"
    bbox = draw.textbbox((0, 0), "I", font=f_huge)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, 230), "I", font=f_huge, fill=(255, 245, 210))

    # Vivid glowing red-magenta Heart
    draw_heart(draw, W // 2, 760, 165, fill=(255, 28, 72))
    draw_heart(draw, W // 2, 760, 128, fill=(255, 75, 110))

    # Centered "SH"
    bbox = draw.textbbox((0, 0), "SH", font=f_sh)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, 980), "SH", font=f_sh, fill=(255, 245, 210))

    # Crisp gold Chinese accent below
    bbox = draw.textbbox((0, 0), "魔都", font=f_sub)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, 1780), "魔都", font=f_sub, fill=(255, 210, 90))

    # Soft bloom + horizontal LED louver lines
    glow = img.filter(ImageFilter.GaussianBlur(radius=10))
    img = Image.fromarray(np.clip(np.asarray(img, np.float32) * 0.92 + np.asarray(glow, np.float32) * 0.55, 0, 255).astype(np.uint8))
    img = apply_led_louver_grid(img, row_pitch=8, col_pitch=4, min_gap=0.14)
    out = os.path.join(OUT_DIR, "led_tower_ilovesh.png")
    img.save(out)
    print("Saved:", out)

def make_aurora_led():
    """1024x1024 iconic Aurora Plaza (震旦国际大楼) giant waterfront LED screen (rich deep backdrop, ZERO white blowout!)."""
    W, H = 1024, 1024
    arr = np.zeros((H, W, 3), dtype=np.float32)
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(0, 1, W)[None, :]
    wave = 0.5 + 0.5 * np.sin((x * 5.0 - y * 3.0) * math.pi)
    arr[:, :, 0] = 18 + 65 * (1.0 - y) * 0.55 + 22 * wave
    arr[:, :, 1] = 8  + 28 * (1.0 - y) * 0.40 + 12 * wave
    arr[:, :, 2] = 28 + 58 * y + 18 * (1.0 - wave)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, W, 175], fill=(16, 12, 8))
    draw.rectangle([0, 168, W, 178], fill=(230, 175, 55))
    f_top_zh = load_font([FONT_ZH_BOLD, FONT_ZH_HEI], 108)
    f_top_en = load_font([FONT_EN_BOLD], 62)
    draw.text((70, 28), "震旦", font=f_top_zh, fill=(245, 190, 58))
    draw.text((340, 56), "AURORA", font=f_top_en, fill=(240, 205, 110))

    f_main = load_font([FONT_EN_BOLD, FONT_SEGOE], 220)
    draw.text((80, 265), "I", font=f_main, fill=(245, 240, 225))
    draw_heart(draw, 355, 400, 105, fill=(235, 28, 62))
    draw.text((515, 265), "SH", font=f_main, fill=(245, 240, 225))

    f_sub = load_font([FONT_ZH_BOLD, FONT_ZH_HEI], 160)
    bbox = draw.textbbox((0, 0), "璀璨魔都", font=f_sub)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, 615), "璀璨魔都", font=f_sub, fill=(245, 200, 78))

    draw.rectangle([0, 888, W, 900], fill=(65, 185, 225))
    draw.rectangle([0, 918, W, 930], fill=(230, 165, 55))

    glow = img.filter(ImageFilter.GaussianBlur(radius=4))
    img = Image.fromarray(np.clip(np.asarray(img, np.float32) * 0.90 + np.asarray(glow, np.float32) * 0.28, 0, 255).astype(np.uint8))
    img = apply_led_louver_grid(img, row_pitch=6, col_pitch=4, min_gap=0.14)
    out = os.path.join(OUT_DIR, "led_aurora.png")
    img.save(out)
    print("Saved:", out)

def make_citigroup_led():
    """1024x1600 Citigroup Tower (花旗集团 citi) iconic riverfront LED wall (deep dark emerald-navy like Photo 5!)."""
    W, H = 1024, 1600
    arr = np.zeros((H, W, 3), dtype=np.float32)
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(0, 1, W)[None, :]
    # Deep authentic dark-glass emerald-navy louver backdrop (matching Photo 5 — NO washed-out pale blue!)
    arr[:, :, 0] = 3 + 6 * np.sin(x * 6.0) ** 2
    arr[:, :, 1] = 16 + 34 * (1.0 - y * 0.65)
    arr[:, :, 2] = 32 + 52 * (0.4 + 0.6 * y)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, W, 210], fill=(6, 22, 48))
    draw.rectangle([0, 200, W, 212], fill=(55, 185, 225))
    f_zh = load_font([FONT_ZH_BOLD, FONT_ZH_HEI], 90)
    f_citi = load_font([FONT_SEGOE, FONT_EN_BOLD], 120)
    draw.text((55, 55), "花旗集团", font=f_zh, fill=(215, 238, 250))
    draw.text((690, 32), "citi", font=f_citi, fill=(240, 245, 250))
    draw.arc([735, 16, 865, 90], start=200, end=340, fill=(235, 38, 48), width=14)

    f_big_en = load_font([FONT_EN_BOLD], 205)
    f_big_zh = load_font([FONT_ZH_BOLD, FONT_ZH_HEI], 385)
    draw.text((150, 255), "I", font=f_big_en, fill=(245, 205, 225))
    draw_heart(draw, 445, 375, 96, fill=(240, 48, 105))
    draw.text((590, 255), "SH", font=f_big_en, fill=(245, 205, 225))

    for ch, ypos in [("魔", 550), ("都", 1040)]:
        bbox = draw.textbbox((0, 0), ch, font=f_big_zh)
        tw = bbox[2] - bbox[0]
        draw.text(((W - tw) // 2, ypos), ch, font=f_big_zh, fill=(245, 182, 208))

    glow = img.filter(ImageFilter.GaussianBlur(radius=5))
    img = Image.fromarray(np.clip(np.asarray(img, np.float32) * 0.90 + np.asarray(glow, np.float32) * 0.25, 0, 255).astype(np.uint8))
    img = apply_led_louver_grid(img, row_pitch=10, col_pitch=5, min_gap=0.10)
    out = os.path.join(OUT_DIR, "led_citigroup.png")
    img.save(out)
    print("Saved:", out)

if __name__ == "__main__":
    make_shanghai_tower_crown()
    # Keep wide-heart 1536x1536 led_tower_ilovesh.png generated by gen_arch_textures.py!
    make_aurora_led()
    make_citigroup_led()
    print("All LED facade textures generated successfully.")
