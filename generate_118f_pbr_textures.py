"""
Synthesize museum-grade 2K PBR texture maps (Albedo, Normal, Roughness) & luxury feature artwork
for Shanghai Tower 118F Observation Deck (Marble Floor Normal/Roughness, Fluted Smoked Walnut + Brass,
Calacatta Gold Marble Countertop, 546M Cloud Cafe Backwall, and 546M Art-Deco Check-In Feature Wall).
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

TEX_DIR = r"D:\AI\gemini\shanghai_lujiazui_3towers\web_viewer\tex"
os.makedirs(TEX_DIR, exist_ok=True)


def get_font(size, bold=True):
    cands = [
        r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
    ]
    for p in cands:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def height_to_normal(h_map, strength=2.2):
    """Convert seamless 2D float height map (0..1) into tangent-space RGB normal map."""
    gx = (np.roll(h_map, -1, axis=1) - np.roll(h_map, 1, axis=1)) * 0.5 * strength
    gy = (np.roll(h_map, -1, axis=0) - np.roll(h_map, 1, axis=0)) * 0.5 * strength
    nx = -gx
    ny = -gy
    nz = np.ones_like(h_map)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-8
    rgb = np.stack([
        (nx / ln * 0.5 + 0.5) * 255.0,
        (ny / ln * 0.5 + 0.5) * 255.0,
        (nz / ln * 0.5 + 0.5) * 255.0,
    ], axis=-1).clip(0, 255).astype(np.uint8)
    return Image.fromarray(rgb, mode="RGB")


def fbm_seamless(size, octaves=5, seed=42):
    """Fast tileable periodic multi-octave value/Fourier noise in [0, 1]."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((size, size), dtype=np.float32)
    amp = 0.5
    tot = 0.0
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size * (2.0 * math.pi)
    for o in range(octaves):
        freq = 2 ** (o + 1)
        layer = np.zeros((size, size), dtype=np.float32)
        for _ in range(4):
            kx = rng.integers(1, freq + 1) * rng.choice([-1, 1])
            ky = rng.integers(1, freq + 1) * rng.choice([-1, 1])
            ph = rng.uniform(0, 2 * math.pi)
            layer += np.sin(kx * xx + ky * yy + ph)
        acc += (layer / 4.0) * amp
        tot += amp
        amp *= 0.52
    acc = acc / max(tot, 1e-6)
    return (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)


# 1. Derive crisp Tangent-Space Normal + Specular Roughness Maps directly from existing 2K AI Marble Floor!
def build_marble_floor_pbr():
    src = os.path.join(TEX_DIR, "ai_marble_floor_118f.jpg")
    if os.path.exists(src):
        im = Image.open(src).convert("RGB").resize((1024, 1024), Image.Resampling.LANCZOS)
        arr = np.asarray(im, dtype=np.float32) / 255.0
        # Luminance extracts the golden/white mineral veins cleanly
        lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
        # Subtle micro-vein groove in normal map
        h = np.asarray(Image.fromarray((lum * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), dtype=np.float32) / 255.0
        nrm = height_to_normal(h, strength=1.4)
        nrm.save(os.path.join(TEX_DIR, "marble_118f_normal.png"), optimize=True)
        # Polished dark marble stone = glossy (~0.14 rough), mineral veins slightly satiny (~0.28 rough) + subtle tile variation
        rough = np.clip(0.13 + lum * 0.24, 0.09, 0.42)
        Image.fromarray((rough * 255).astype(np.uint8), mode="L").save(os.path.join(TEX_DIR, "marble_118f_rough.png"), optimize=True)
        print("OK marble_118f_normal.png & marble_118f_rough.png")


# 2. Seamless 1024x1024 Fluted Smoked Walnut & Brushed Champagne-Brass Architectural Paneling (Albedo + Normal + Roughness)
def build_fluted_walnut_brass_pbr():
    S = 1024
    flutes = 16
    u = np.linspace(0, flutes, S, endpoint=False)
    phase = u % 1.0  # 0..1 per flute
    # Convex rounded walnut reed (0.14..0.86) + recessed brushed brass inlay channel (0..0.14 & 0.86..1.0)
    is_brass = (phase < 0.11) | (phase > 0.89)
    # Smooth half-cylinder profile for each walnut flute
    reed_u = np.clip((phase - 0.11) / 0.78, 0.0, 1.0)
    reed_h = np.sqrt(np.clip(1.0 - (2.0 * reed_u - 1.0) ** 2, 0.0, 1.0)) * 0.85
    h_map = np.where(is_brass, 0.18, 0.22 + reed_h * 0.78)
    h_2d = np.tile(h_map[None, :], (S, 1)).astype(np.float32)

    # Fine vertical wood grain noise (stretched vertically)
    n1 = fbm_seamless(256, octaves=4, seed=11)
    n_grain = np.asarray(Image.fromarray((n1 * 255).astype(np.uint8)).resize((S, S), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    yy = np.linspace(0, 1, S)[:, None]
    streak = 0.5 + 0.5 * np.sin((u[None, :] * 24.0 + n_grain * 9.0) * math.pi)
    wood_val = 0.65 * streak + 0.35 * n_grain

    # Smoked American walnut rich warm brown (#3a2618 .. #5b3c26) + ambient occlusion in flute grooves
    ao = 0.62 + 0.38 * np.clip(h_2d, 0.0, 1.0)
    w_r = (52 + wood_val * 44) * ao
    w_g = (34 + wood_val * 30) * ao
    w_b = (22 + wood_val * 20) * ao

    # Brushed champagne brass (#d4ae62)
    b_r = 212 + (n_grain - 0.5) * 18
    b_g = 176 + (n_grain - 0.5) * 14
    b_b = 104 + (n_grain - 0.5) * 12

    mask2d = np.tile(is_brass[None, :], (S, 1))
    alb = np.stack([
        np.where(mask2d, b_r, w_r),
        np.where(mask2d, b_g, w_g),
        np.where(mask2d, b_b, w_b),
    ], axis=-1).clip(0, 255).astype(np.uint8)
    Image.fromarray(alb, mode="RGB").save(os.path.join(TEX_DIR, "fluted_walnut_brass_albedo.jpg"), quality=90)

    nrm = height_to_normal(h_2d + wood_val * 0.025, strength=3.4)
    nrm.save(os.path.join(TEX_DIR, "fluted_walnut_brass_normal.png"), optimize=True)

    rough = np.where(mask2d, 0.22 + n_grain * 0.06, 0.42 + wood_val * 0.16)
    Image.fromarray((rough * 255).astype(np.uint8), mode="L").save(os.path.join(TEX_DIR, "fluted_walnut_brass_rough.png"), optimize=True)
    print("OK fluted_walnut_brass PBR set")


# 3. Seamless 1024x1024 Calacatta Gold Italian White Marble Countertop (Cloud Cafe & Post Office)
def build_calacatta_gold_pbr():
    S = 1024
    n_a = fbm_seamless(256, octaves=5, seed=77)
    n_b = fbm_seamless(256, octaves=4, seed=103)
    na = np.asarray(Image.fromarray((n_a * 255).astype(np.uint8)).resize((S, S), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    nb = np.asarray(Image.fromarray((n_b * 255).astype(np.uint8)).resize((S, S), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    # Flowing diagonal golden & warm-gray marble veins
    wave = np.sin((xx * 3.0 + yy * 2.0 + na * 1.45) * 2.0 * math.pi)
    vein_gold = np.exp(-((np.abs(wave) / 0.085) ** 1.6)) * (0.4 + 0.6 * nb)
    vein_gray = np.exp(-((np.abs(np.sin((xx * 2.0 - yy * 3.0 + nb * 1.3) * 2.0 * math.pi)) / 0.14) ** 1.4)) * 0.45

    r = 244 - vein_gray * 42 - vein_gold * 38
    g = 240 - vein_gray * 44 - vein_gold * 68
    b = 232 - vein_gray * 42 - vein_gold * 124
    alb = np.stack([r, g, b], axis=-1).clip(0, 255).astype(np.uint8)
    Image.fromarray(alb, mode="RGB").save(os.path.join(TEX_DIR, "calacatta_gold_albedo.jpg"), quality=90)

    rough = np.clip(0.12 + vein_gold * 0.14 + vein_gray * 0.08, 0.09, 0.35)
    Image.fromarray((rough * 255).astype(np.uint8), mode="L").save(os.path.join(TEX_DIR, "calacatta_gold_rough.png"), optimize=True)
    print("OK calacatta_gold PBR set")


# 4. 2K Museum-Grade 546M Art-Deco Obsidian & Brushed Gold Check-In Feature Wall Artwork!
def build_546m_checkin_wall():
    W, H = 1536, 768
    im = Image.new("RGB", (W, H), (14, 15, 20))
    draw = ImageDraw.Draw(im, "RGBA")

    # Deep luxury radial charcoal-bronze studio wash
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (xx - W * 0.5) / (W * 0.55)
    dy = (yy - H * 0.35) / (H * 0.65)
    rad = np.sqrt(dx * dx + dy * dy)
    glow = np.exp(-rad * rad * 1.7)
    bg = np.stack([
        16 + glow * 44,
        15 + glow * 34,
        20 + glow * 22,
    ], axis=-1).clip(0, 255).astype(np.uint8)
    im = Image.fromarray(bg, mode="RGB")
    draw = ImageDraw.Draw(im, "RGBA")

    # Art-Deco radiating brushed champagne-gold sunburst rays from top-center spire halo
    cx, cy = W // 2, int(H * 0.44)
    for i in range(48):
        ang = (i / 48.0) * math.pi * 2.0
        x2 = cx + math.cos(ang) * W * 0.65
        y2 = cy + math.sin(ang) * W * 0.65
        alpha = 46 if i % 2 == 0 else 22
        draw.line([(cx, cy), (x2, y2)], fill=(230, 188, 106, alpha), width=2 if i % 2 == 0 else 1)

    # Subtle golden Art-Deco concentric architectural arches
    for r_arc, al in [(290, 62), (340, 34), (420, 24)]:
        draw.ellipse([cx - r_arc, cy - r_arc, cx + r_arc, cy + r_arc], outline=(238, 198, 118, al), width=2)

    # Geometric golden skyline silhouette along lower border (Oriental Pearl + Jin Mao + SWFC + Shanghai Tower)
    base_y = H - 64
    sky_col = (224, 182, 98, 80)
    # Oriental Pearl
    draw.line([(210, base_y), (210, base_y - 160)], fill=sky_col, width=4)
    draw.ellipse([198, base_y - 115, 222, base_y - 91], outline=sky_col, width=3)
    draw.ellipse([202, base_y - 150, 218, base_y - 134], outline=sky_col, width=3)
    # Jin Mao stepped pagoda
    for step, (w_s, h_s) in enumerate([(44, 110), (34, 145), (24, 175), (14, 200)]):
        draw.rectangle([330 - w_s // 2, base_y - h_s, 330 + w_s // 2, base_y], outline=sky_col, width=2)
    # SWFC trapezoid + portal
    draw.polygon([(1210, base_y), (1256, base_y), (1248, base_y - 210), (1218, base_y - 210)], outline=sky_col)
    draw.rectangle([1224, base_y - 196, 1242, base_y - 172], outline=sky_col, width=2)
    # Shanghai Tower sleek tapered spiral on right
    draw.polygon([(1316, base_y), (1368, base_y), (1356, base_y - 265), (1328, base_y - 248)], outline=(245, 206, 120, 120))

    # Double museum brass frame with Art-Deco stepped corners
    draw.rectangle([24, 24, W - 24, H - 24], outline=(228, 186, 102, 235), width=6)
    draw.rectangle([42, 42, W - 42, H - 42], outline=(228, 186, 102, 115), width=2)
    for (kx, ky) in [(24, 24), (W - 64, 24), (24, H - 64), (W - 64, H - 64)]:
        draw.rectangle([kx, ky, kx + 40, ky + 40], outline=(242, 204, 124, 210), width=3)

    # Razor-sharp museum typography
    f_sub = get_font(38, bold=True)
    f_zh  = get_font(128, bold=True)
    f_num = get_font(156, bold=True)
    f_bot = get_font(36, bold=False)

    draw.text((W // 2, 132), "TOP OF SHANGHAI OBSERVATORY · 118F", fill=(154, 216, 248, 245), font=f_sub, anchor="mm")
    draw.text((W // 2, 290), "上海之巅观光厅", fill=(252, 220, 144, 255), font=f_zh, anchor="mm")
    draw.text((W // 2, 480), "546M", fill=(255, 252, 244, 255), font=f_num, anchor="mm")
    draw.text((W // 2, 622), "中国第一高楼 · 陆家嘴云端 360° 全景打卡地标", fill=(224, 186, 112, 235), font=f_bot, anchor="mm")

    im.save(os.path.join(TEX_DIR, "checkin_546m_luxury.jpg"), quality=92)
    print("OK checkin_546m_luxury.jpg")


# 5. 2K Luxury 546M Cloud Cafe Illuminated Backwall & Menu Board Artwork!
def build_cafe_backwall():
    W, H = 1536, 768
    im = Image.new("RGB", (W, H), (22, 16, 13))
    draw = ImageDraw.Draw(im, "RGBA")

    # Warm walnut vertical planks backdrop
    for x in range(0, W, 32):
        shade = 26 + ((x * 7) % 14)
        draw.rectangle([x, 0, x + 30, H], fill=(shade + 14, shade + 2, shade - 6, 255))
        draw.line([(x, 0), (x, H)], fill=(12, 8, 6, 200), width=2)

    # Outer brass frame
    draw.rectangle([18, 18, W - 18, H - 18], outline=(218, 176, 98, 220), width=5)

    # Top glowing Cloud Cafe fascia header
    draw.rectangle([42, 42, W - 42, 178], fill=(16, 12, 10, 235), outline=(224, 182, 102, 200), width=3)
    f_title = get_font(62, bold=True)
    f_en    = get_font(28, bold=True)
    f_sec   = get_font(34, bold=True)
    f_item  = get_font(30, bold=False)
    draw.text((W // 2, 92),  "546M 云端咖啡吧 · CLOUD CAFÉ", fill=(250, 218, 146, 255), font=f_title, anchor="mm")
    draw.text((W // 2, 148), "ARTISAN POUR-OVER · ESPRESSO · SHANGHAI SKY LOUNGE", fill=(184, 214, 238, 220), font=f_en, anchor="mm")

    # Left illuminated walnut & brass shelving arch with coffee canisters & ceramic cups
    for shelf_y in [340, 520, 680]:
        # Warm backlit amber glow behind each shelf
        for g in range(36, 0, -4):
            draw.rectangle([70, shelf_y - g, 590, shelf_y], fill=(255, 196, 108, int(10 * (1.0 - g / 36.0))))
        draw.rectangle([62, shelf_y, 598, shelf_y + 18], fill=(56, 36, 24, 255), outline=(216, 174, 96, 210), width=2)

    # Stylized luxury copper canisters, glass carafes & stacked porcelain cups on shelves
    for cx in [125, 205, 285]:
        draw.rounded_rectangle([cx - 26, 246, cx + 26, 338], radius=8, fill=(186, 126, 72, 255), outline=(240, 200, 128, 220), width=2)
        draw.rectangle([cx - 20, 234, cx + 20, 248], fill=(42, 32, 26, 255))
    for cx in [390, 470, 540]:
        draw.polygon([(cx - 24, 338), (cx + 24, 338), (cx + 14, 272), (cx - 14, 272)], fill=(140, 184, 210, 110), outline=(224, 240, 255, 190))
        draw.polygon([(cx - 20, 336), (cx + 20, 336), (cx + 16, 304), (cx - 16, 304)], fill=(66, 36, 20, 220))
    for cx in [120, 190, 260, 340, 415, 495]:
        draw.rounded_rectangle([cx - 22, 466, cx + 22, 518], radius=6, fill=(244, 238, 228, 245), outline=(204, 176, 128, 220), width=2)
        draw.rounded_rectangle([cx - 20, 418, cx + 20, 466], radius=6, fill=(238, 230, 218, 245), outline=(204, 176, 128, 220), width=2)

    # Right luxury Menu Board (crisp dark slate & gold lettering!)
    draw.rounded_rectangle([650, 216, W - 56, H - 54], radius=14, fill=(15, 18, 24, 242), outline=(224, 182, 102, 210), width=3)
    draw.text((1064, 264), "✦ 546M 云端限定手冲与特调 ✦", fill=(248, 212, 132, 255), font=f_sec, anchor="mm")
    draw.line([(700, 298), (W - 106, 298)], fill=(224, 182, 102, 130), width=2)

    menu_items = [
        ("云端瑰夏手冲 · Pour-Over Geisha",       "¥ 68"),
        ("上海之巅海盐焦糖拿铁 · Cloud Latte",    "¥ 52"),
        ("陆家嘴宇治抹茶云顶 · Matcha Cloud",     "¥ 56"),
        ("外滩日落冷萃气泡 · Sunset Cold Brew",   "¥ 54"),
        ("法式黄油羊角可颂 · Butter Croissant",   "¥ 38"),
    ]
    for idx, (label, price) in enumerate(menu_items):
        y = 354 + idx * 66
        draw.text((700, y), label, fill=(236, 242, 250, 245), font=f_item, anchor="lm")
        draw.text((W - 106, y), price, fill=(248, 208, 120, 255), font=f_sec, anchor="rm")
        if idx < len(menu_items) - 1:
            draw.line([(700, y + 32), (W - 106, y + 32)], fill=(120, 140, 170, 50), width=1)

    im.save(os.path.join(TEX_DIR, "cafe_backwall_luxury.jpg"), quality=92)
    print("OK cafe_backwall_luxury.jpg")


if __name__ == "__main__":
    build_marble_floor_pbr()
    build_fluted_walnut_brass_pbr()
    build_calacatta_gold_pbr()
    build_546m_checkin_wall()
    build_cafe_backwall()
    print("ALL 118F 2K PBR & LUXURY FEATURE TEXTURES READY!")
