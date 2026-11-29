"""
Generate high-resolution (2048x2048) photorealistic architectural interior-office &
curtain-wall facade texture atlases (Emission, Albedo, Roughness, Bump) + refined
proportional 'I ♥ SH' media facade texture so every skyscraper (Three-Piece Suite &
OSM cityscape) shows authentic multi-layered lit rooms, ceiling LED coves, blinds,
structural columns, dark spandrel slabs, and per-pane glass reflection variation.
"""
import math
import os
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

TEX_DIR = r"D:\AI\gemini\shanghai_lujiazui_3towers\textures"
os.makedirs(TEX_DIR, exist_ok=True)


def generate_skyscraper_atlas(
    prefix,
    n_floors=56,
    n_bays=44,
    lit_prob=0.34,
    warm_ratio=0.72,
    sky_lobby_floors=(),
    seed=2026,
):
    """
    Create a cohesive 2048x2048 PBR texture set:
      - {prefix}_emissive.png  : Multi-layered realistic interior office rooms (bright ceiling cove,
                                 vertical light falloff, silhouetted desks/partitions, blinds, room color temps)
      - {prefix}_albedo.png    : Dark architectural low-E curtain glass + aluminum mullion grid + spandrel bands
      - {prefix}_roughness.png : Per-pane slight roughness variation + rougher metallic mullions & spandrels
      - {prefix}_bump.png      : Crisp recessed glass panes + subtle per-pane glass pillowing/tilt!
    """
    W, H = 2048, 2048
    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)

    em = np.zeros((H, W, 3), dtype=np.float32)
    alb = np.zeros((H, W, 3), dtype=np.float32)
    rgh = np.full((H, W), 0.08, dtype=np.float32)   # Crisp glass base roughness
    bmp = np.full((H, W), 0.50, dtype=np.float32)   # Neutral height

    # Base tinted architectural curtain-wall glass (deep midnight steel-blue-grey)
    alb[:, :, 0] = 0.025
    alb[:, :, 1] = 0.038
    alb[:, :, 2] = 0.058

    fh = H / float(n_floors)
    bw = W / float(n_bays)

    # Real office color temperatures (RGB 0..1)
    palettes_warm = [
        (1.00, 0.72, 0.36),  # 2800K warm executive / hotel lounge
        (1.00, 0.80, 0.50),  # 3200K warm office LED
        (1.00, 0.65, 0.28),  # 2500K cozy amber lamp / lobby
        (0.98, 0.86, 0.68),  # 3800K neutral warm office
    ]
    palettes_cool = [
        (0.76, 0.88, 1.00),  # 5500K daylight fluorescent office
        (0.62, 0.82, 1.00),  # 6500K cool trading floor / conference
        (0.88, 0.94, 1.00),  # 4800K clean white office
    ]

    for fl in range(n_floors):
        y0 = int(round(fl * fh))
        y1 = int(round((fl + 1) * fh))
        h_px = max(4, y1 - y0)

        # Floor spandrel slab (opaque structural beam between floors: bottom 26% of each floor)
        spandrel_h = max(2, int(h_px * 0.28))
        y_win0 = y0 + spandrel_h
        y_win1 = y1 - max(1, int(h_px * 0.06))

        # Spandrel styling (darker, slightly rougher metallic/fritted glass)
        alb[y0:y_win0, :, :] = (0.015, 0.020, 0.030)
        rgh[y0:y_win0, :] = 0.24
        bmp[y0:y_win0, :] = 0.68  # Raised structural spandrel trim

        is_sky_lobby = fl in sky_lobby_floors
        # Realistic floor-level occupancy clustering (some whole suites are busy, others dark!)
        floor_busy = 0.92 if is_sky_lobby else (rng.uniform(0.08, 0.82) if rng.random() < 0.72 else 0.04)

        # Group bays into realistic multi-bay office suites (2 to 6 bays wide!)
        bay = 0
        while bay < n_bays:
            suite_len = rng.randint(2, 6) if not is_sky_lobby else n_bays
            suite_end = min(n_bays, bay + suite_len)
            suite_lit = is_sky_lobby or (rng.random() < lit_prob * (0.4 + 1.3 * floor_busy))

            if suite_lit:
                if is_sky_lobby:
                    base_col = np.array((1.0, 0.76, 0.38), dtype=np.float32)
                    suite_int = rng.uniform(0.85, 1.15)
                else:
                    pal = palettes_warm if (rng.random() < warm_ratio) else palettes_cool
                    base_col = np.array(rng.choice(pal), dtype=np.float32)
                    suite_int = rng.uniform(0.32, 0.98)
            else:
                base_col = None
                suite_int = 0.0

            for b in range(bay, suite_end):
                x0 = int(round(b * bw))
                x1 = int(round((b + 1) * bw))
                w_px = max(3, x1 - x0)

                # Vertical aluminum mullion bar (left/right edges of each bay)
                mull_w = max(1, int(w_px * 0.09))
                xm0 = x0 + mull_w
                xm1 = max(xm0 + 1, x1 - mull_w)

                # Mullion material
                alb[y0:y1, x0:xm0, :] = (0.02, 0.024, 0.032)
                alb[y0:y1, xm1:x1, :] = (0.02, 0.024, 0.032)
                rgh[y0:y1, x0:xm0] = 0.32
                rgh[y0:y1, xm1:x1] = 0.32
                bmp[y0:y1, x0:xm0] = 0.76
                bmp[y0:y1, xm1:x1] = 0.76

                # Subtle per-pane glass reflection roughness & gentle glass-pillowing bump!
                pane_rgh = float(np_rng.uniform(0.045, 0.105))
                rgh[y_win0:y_win1, xm0:xm1] = pane_rgh
                # Slight random tilt/pillow per glass unit so real HDRI reflections shimmer organically!
                wh = max(1, y_win1 - y_win0)
                ww = max(1, xm1 - xm0)
                gy = np.linspace(-1.0, 1.0, wh)[:, None]
                gx = np.linspace(-1.0, 1.0, ww)[None, :]
                tilt_x = float(np_rng.uniform(-0.08, 0.08))
                tilt_y = float(np_rng.uniform(-0.08, 0.08))
                pillow = -0.05 * (gx * gx + gy * gy)
                bmp[y_win0:y_win1, xm0:xm1] = np.clip(0.45 + tilt_x * gx + tilt_y * gy + pillow, 0.15, 0.85)

                if suite_lit and y_win1 > y_win0 and xm1 > xm0:
                    # Slight bay-to-bay variation inside same office suite
                    bay_mult = suite_int * rng.uniform(0.72, 1.12)
                    # Interior room vertical profile:
                    #   - Top 25% of window: bright recessed ceiling LED light cove (y near y_win1 in UV bottom-up = near y_win0 in top-down image!)
                    #   - Middle: warm interior room wall/ambient bounce
                    #   - Bottom 30%: darker silhouetted office desks/chairs/monitors!
                    v_norm = np.linspace(0.0, 1.0, wh)[:, None]  # 0 = ceiling top of room, 1 = floor bottom
                    # Bright ceiling fixture band + smooth downward falloff
                    ceiling_glow = np.exp(-((v_norm - 0.14) / 0.16) ** 2) * 1.15 + (1.0 - 0.52 * v_norm) * 0.58
                    # Horizontal ceiling troffer / column rhythm inside the room
                    u_norm = np.linspace(0.0, 1.0, ww)[None, :]
                    horz_fixture = 0.78 + 0.30 * np.sin(u_norm * math.pi)

                    room_luma = ceiling_glow * horz_fixture

                    # Random interior architectural details (silhouetted column, desk, blind slats!)
                    detail_roll = rng.random()
                    if detail_roll < 0.25:
                        # Partially lowered Venetian blinds on upper 35-55% of pane!
                        blind_cut = int(wh * rng.uniform(0.30, 0.55))
                        slats = np.where((np.arange(blind_cut) % 3) == 0, 0.32, 0.78)[:, None]
                        room_luma[:blind_cut, :] *= slats
                    elif detail_roll < 0.52:
                        # Silhouetted desk/monitor/furniture along lower 32% of room
                        desk_y = int(wh * rng.uniform(0.64, 0.76))
                        room_luma[desk_y:, :] *= rng.uniform(0.28, 0.52)
                        # Occasional bright desk lamp or monitor glow spot!
                        if rng.random() < 0.45 and ww >= 6:
                            mx = rng.randint(1, max(1, ww - 4))
                            room_luma[max(0, desk_y - 3):min(wh, desk_y + 2), mx:mx + 3] *= 1.55
                    elif detail_roll < 0.68:
                        # Internal dark partition wall dividing part of bay
                        px = int(ww * rng.uniform(0.25, 0.75))
                        room_luma[:, max(0, px - 1):min(ww, px + 2)] *= 0.22

                    # Flip vertically? Wait: in PIL image row 0 is TOP (V=1 in Blender UV!).
                    # So row y_win0 (smaller y) IS ceiling top of the floor! That's already right-side up!
                    em[y_win0:y_win1, xm0:xm1, :] = np.clip(
                        room_luma[:, :, None] * base_col[None, None, :] * bay_mult, 0.0, 1.8
                    )
                elif y_win1 > y_win0 and xm1 > xm0:
                    # Subtle dark-office residual glow (5% of unlit offices have dim night security light)
                    if rng.random() < 0.08:
                        em[y_win0:y_win1, xm0:xm1, :] = np.array((0.08, 0.11, 0.16), dtype=np.float32)

            bay = suite_end

    # Save all 4 maps cleanly
    em_img = Image.fromarray(np.clip(em * 255.0, 0, 255).astype(np.uint8), mode="RGB")
    # Tiny micro-bloom inside glass pane so ceiling coves feel optically soft
    em_soft = em_img.filter(ImageFilter.GaussianBlur(radius=1.2))
    em_final = Image.fromarray(
        np.clip(np.asarray(em_img, np.float32) * 0.82 + np.asarray(em_soft, np.float32) * 0.28, 0, 255).astype(np.uint8)
    )
    alb_img = Image.fromarray(np.clip(alb * 255.0, 0, 255).astype(np.uint8), mode="RGB")
    rgh_img = Image.fromarray(np.clip(rgh * 255.0, 0, 255).astype(np.uint8), mode="L")
    bmp_img = Image.fromarray(np.clip(bmp * 255.0, 0, 255).astype(np.uint8), mode="L")

    p_em  = os.path.join(TEX_DIR, f"{prefix}_emissive.png")
    p_alb = os.path.join(TEX_DIR, f"{prefix}_albedo.png")
    p_rgh = os.path.join(TEX_DIR, f"{prefix}_roughness.png")
    p_bmp = os.path.join(TEX_DIR, f"{prefix}_bump.png")
    em_final.save(p_em)
    alb_img.save(p_alb)
    rgh_img.save(p_rgh)
    bmp_img.save(p_bmp)
    print(f"Generated 4-map PBR interior atlas: {prefix} ({W}x{H})")


def make_refined_ilovesh_wide():
    """
    Refined 1536x1536 architectural LED media-facade texture for the Three-Piece Suite:
    Wider, fuller, perfectly proportioned Heart + crisp 'I ♥ SH' + upward energy waves
    on pure black background with fine horizontal LED louver scanlines so glass reflections
    & warm interior offices shine straight through between LED bars!
    """
    W, H = 1536, 1536
    img = Image.new("RGB", (W, H), (0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Fine cyan/gold architectural LED louver bars
    for yp in range(40, H - 40, 22):
        alpha = 0.16 + 0.22 * math.sin(math.pi * yp / H)
        draw.rectangle([60, yp, W - 60, yp + 4], fill=(int(22 * alpha), int(120 * alpha), int(235 * alpha)))

    # Upward golden light-wave chevrons (lower band)
    for cy in (1330, 1215, 1100):
        pts = [(260, cy + 36), (W // 2, cy - 32), (W - 260, cy + 36),
               (W - 260, cy + 54), (W // 2, cy - 14), (260, cy + 54)]
        draw.polygon(pts, fill=(255, 188, 62))

    # Crisp bold "I" / fuller wide Heart / "SH"
    f_en = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 270)
    f_sh = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 260)

    bbox = draw.textbbox((0, 0), "I", font=f_en)
    draw.text(((W - (bbox[2] - bbox[0])) // 2, 110), "I", font=f_en, fill=(255, 245, 218))

    # Extra-wide, plump, vivid ruby-crimson heart (compensates slightly for cylindrical tower curvature!)
    pts_outer, pts_inner = [], []
    for i in range(96):
        t = 2.0 * math.pi * i / 96.0
        hx = 16.0 * (math.sin(t) ** 3) * 1.24  # 1.24x wider for curved tower wrapping!
        hy = -(13.0 * math.cos(t) - 5.0 * math.cos(2*t) - 2.0 * math.cos(3*t) - math.cos(4*t))
        pts_outer.append((W // 2 + hx * 13.5, 565 + hy * 11.2))
        pts_inner.append((W // 2 + hx * 10.2, 565 + hy * 8.5))
    draw.polygon(pts_outer, fill=(255, 22, 62))
    draw.polygon(pts_inner, fill=(255, 70, 98))

    bbox = draw.textbbox((0, 0), "SH", font=f_sh)
    draw.text(((W - (bbox[2] - bbox[0])) // 2, 760), "SH", font=f_sh, fill=(255, 245, 218))

    glow = img.filter(ImageFilter.GaussianBlur(radius=8))
    arr = np.clip(np.asarray(img, np.float32) * 0.90 + np.asarray(glow, np.float32) * 0.45, 0, 255)
    # Crisp horizontal LED media-facade louvers (dark gaps let glass & interior offices show through!)
    y = np.arange(H)[:, None]
    x = np.arange(W)[None, :]
    row_m = np.where((y % 10) < 5, 1.0, 0.06)
    col_m = np.where((x % 5) < 4, 1.0, 0.72)
    arr *= (row_m * col_m)[:, :, None]
    out = os.path.join(TEX_DIR, "led_tower_ilovesh.png")
    Image.fromarray(arr.astype(np.uint8)).save(out)
    print("Saved refined wide-heart media facade:", out)


if __name__ == "__main__":
    # 1. Shanghai Tower inner structural core (9 zones -> bright sky-lobby atrium bands!)
    generate_skyscraper_atlas(
        "facade_sh_core",
        n_floors=64,
        n_bays=48,
        lit_prob=0.52,
        warm_ratio=0.82,
        sky_lobby_floors=(6, 13, 20, 27, 34, 41, 48, 55),
        seed=101,
    )
    # 2. Financial Super-Tall Tower facade (SWFC, Jin Mao, high-rise Lujiazui glass towers)
    generate_skyscraper_atlas(
        "facade_supertall",
        n_floors=56,
        n_bays=42,
        lit_prob=0.34,
        warm_ratio=0.72,
        sky_lobby_floors=(14, 28, 42),
        seed=202,
    )
    # 3. Urban Mid/High-Rise Surrounding Cityscape (lower occupancy -> rich moody dark-glass contrast!)
    generate_skyscraper_atlas(
        "facade_city_osm",
        n_floors=44,
        n_bays=36,
        lit_prob=0.26,
        warm_ratio=0.76,
        sky_lobby_floors=(),
        seed=303,
    )
    # 4. Refined proportional wide-heart I ♥ SH media facade
    make_refined_ilovesh_wide()
    print("All photorealistic 2K architectural interior & glass PBR atlases ready.")
