"""
Generate:
1. 5 clean studio SFX MP3s in web_viewer/audio/:
   - sfx_rain_loop.mp3 (seamless 16s stereo rainfall on high-altitude glass + soft wind)
   - sfx_thunder.mp3 (cinematic rolling distant thunderclap)
   - sfx_coffee_pour.mp3 (espresso steam + warm pour + porcelain cup set-down)
   - sfx_camera_shutter.mp3 (crisp mechanical shutter click)
   - sfx_ui_chime.mp3 (delicate glass/harp harmonic chime)
2. 4 bespoke luxury café drink artwork cards in web_viewer/tex/ (zero prices, pure editorial menu art!)
"""
import math, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AUDIO_DIR = r"D:\AI\gemini\shanghai_lujiazui_3towers\web_viewer\audio"
TEX_DIR   = r"D:\AI\gemini\shanghai_lujiazui_3towers\web_viewer\tex"
os.makedirs(AUDIO_DIR, exist_ok=True)
os.makedirs(TEX_DIR, exist_ok=True)

SR = 44100
rng = np.random.default_rng(546)

def save_mp3(name, L, R, bitrate="160k"):
    wav_p = os.path.join(AUDIO_DIR, name + ".wav")
    mp3_p = os.path.join(AUDIO_DIR, name + ".mp3")
    peak = max(np.max(np.abs(L)), np.max(np.abs(R)), 1e-6)
    L = (L / peak) * 0.88
    R = (R / peak) * 0.88
    pcm = (np.clip(np.stack([L, R], axis=1), -1.0, 1.0) * 32767.0).astype(np.int16)
    with wave.open(wav_p, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    subprocess.run(["ffmpeg", "-y", "-i", wav_p, "-codec:a", "libmp3lame", "-b:a", bitrate, "-ar", "44100", mp3_p],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.remove(wav_p)
    print(f"SFX: {name}.mp3 ({os.path.getsize(mp3_p)/1024:.1f} KB)")

def lowpass(x, alpha):
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += alpha * (x[i] - acc)
        y[i] = acc
    return y

# 1. Seamless 14s stereo rainfall on high-altitude glass + gentle squall wind
dur_r = 14.0
n_r = int(dur_r * SR)
t_r = np.arange(n_r) / SR
pink_L = lowpass(rng.standard_normal(n_r), 0.14)
pink_R = lowpass(rng.standard_normal(n_r), 0.14)
# Add fine glass droplet patter (high-passed random micro-impulses)
patter_L = np.zeros(n_r); patter_R = np.zeros(n_r)
for _ in range(900):
    idx = int(rng.integers(0, n_r - 200))
    amp = rng.uniform(0.08, 0.35)
    f = rng.uniform(1800, 4800)
    tt = np.arange(160) / SR
    drop = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 95.0) * amp
    if rng.random() < 0.5:
        patter_L[idx:idx+160] += drop
        patter_R[idx:idx+160] += drop * 0.35
    else:
        patter_R[idx:idx+160] += drop
        patter_L[idx:idx+160] += drop * 0.35
wind_mod = 0.78 + 0.22 * np.sin(2 * np.pi * t_r / dur_r)
save_mp3("sfx_rain_loop", (pink_L * 0.75 + patter_L * 0.45) * wind_mod, (pink_R * 0.75 + patter_R * 0.45) * wind_mod)

# 2. Deep cinematic rolling distant thunderclap (4.2s)
dur_t = 4.2
n_t = int(dur_t * SR)
t_t = np.arange(n_t) / SR
env_t = np.minimum(1.0, t_t / 0.06) * np.exp(-t_t * 0.85) * (0.65 + 0.35 * np.sin(t_t * 6.5) ** 2)
rumble_L = lowpass(lowpass(rng.standard_normal(n_t), 0.025), 0.04) * env_t
rumble_R = lowpass(lowpass(rng.standard_normal(n_t), 0.025), 0.04) * env_t
crack = lowpass(rng.standard_normal(n_t), 0.22) * np.exp(-t_t * 7.5) * 0.45
save_mp3("sfx_thunder", rumble_L + crack, rumble_R + crack * 0.85)

# 3. Espresso steam + pour + delicate porcelain cup clink (2.4s)
dur_c = 2.4
n_c = int(dur_c * SR)
t_c = np.arange(n_c) / SR
steam_env = np.minimum(1.0, t_c / 0.15) * np.exp(-np.maximum(0, t_c - 0.8) * 2.2)
steam = (rng.standard_normal(n_c) - lowpass(rng.standard_normal(n_c), 0.08)) * steam_env * 0.32
# Gentle porcelain cup clink at t=1.65s
clink = np.zeros(n_c)
i_cl = int(1.65 * SR)
tt = np.arange(n_c - i_cl) / SR
clink[i_cl:] = (
    np.sin(2 * np.pi * 2420 * tt) * np.exp(-tt * 28.0) * 0.45
    + np.sin(2 * np.pi * 4180 * tt) * np.exp(-tt * 42.0) * 0.28
)
save_mp3("sfx_coffee_pour", steam + clink, steam * 0.92 + clink * 0.95)

# 4. Crisp mechanical camera shutter click (0.35s)
dur_s = 0.35
n_s = int(dur_s * SR)
t_s = np.arange(n_s) / SR
c1 = rng.standard_normal(n_s) * np.exp(-t_s * 110.0)
c2 = rng.standard_normal(n_s) * np.exp(-np.maximum(0, t_s - 0.055) * 140.0) * (t_s >= 0.055)
shutter = c1 * 0.85 + c2 * 0.65
save_mp3("sfx_camera_shutter", shutter, shutter * 0.96)

# 5. Warm luxury champagne-glass UI chime (1.1s)
dur_u = 1.1
n_u = int(dur_u * SR)
t_u = np.arange(n_u) / SR
chime = (
    np.sin(2 * np.pi * 880.0 * t_u) * np.exp(-t_u * 4.2) * 0.55
    + np.sin(2 * np.pi * 1318.5 * t_u) * np.exp(-np.maximum(0, t_u - 0.05) * 4.8) * (t_u >= 0.05) * 0.45
    + np.sin(2 * np.pi * 1760.0 * t_u) * np.exp(-np.maximum(0, t_u - 0.10) * 5.5) * (t_u >= 0.10) * 0.30
)
save_mp3("sfx_ui_chime", chime, chime * 0.94)

# 6. 4 Bespoke Luxury Illustrated Drink Cards (512x320, Art-Deco warm editorial café style, ZERO prices!)
DRINKS = [
    ("cafe_drink_geisha",   (42, 24, 16),  (168, 92, 42),  (245, 206, 128), "pour"),
    ("cafe_drink_latte",    (52, 34, 24),  (214, 164, 108),(250, 234, 206), "latte"),
    ("cafe_drink_matcha",   (22, 42, 30),  (118, 168, 86), (242, 248, 232), "matcha"),
    ("cafe_drink_coldbrew", (46, 22, 26),  (204, 86, 48),  (252, 186, 112), "coldbrew"),
]
for fname, bg, mid, hi, kind in DRINKS:
    W, H = 512, 320
    img = Image.new("RGB", (W, H), bg)
    dr = ImageDraw.Draw(img)
    # Soft warm radial spotlight backdrop
    for r in range(240, 10, -6):
        f = 1.0 - r / 240.0
        col = tuple(int(bg[i] * (1 - f*0.65) + mid[i] * (f*0.65)) for i in range(3))
        dr.ellipse([W//2 - r, H//2 - r//1.2, W//2 + r, H//2 + r//1.2], fill=col)
    # Subtle Art-Deco geometric gold arch behind cup
    dr.arc([136, 24, 376, 286], 180, 360, fill=(224, 188, 112), width=2)
    dr.line([136, 155, 136, 270], fill=(224, 188, 112), width=2)
    dr.line([376, 155, 376, 270], fill=(224, 188, 112), width=2)
    # Marble coaster / tabletop reflection
    dr.ellipse([160, 246, 352, 282], fill=(26, 22, 20))
    dr.ellipse([172, 242, 340, 274], fill=(238, 232, 222), outline=(212, 178, 108), width=2)
    if kind in ("pour", "coldbrew"):
        # Crystal specialty glass with amber/crimson beverage & ice/crema glow
        dr.polygon([(204, 122), (308, 122), (292, 256), (220, 256)], fill=mid, outline=(245, 238, 224), width=3)
        dr.ellipse([204, 112, 308, 134], fill=hi, outline=(250, 245, 235), width=2)
        if kind == "coldbrew":
            # Blood orange slice & sparkling bubbles
            dr.pieslice([264, 96, 316, 148], 200, 20, fill=(236, 98, 46), outline=(255, 212, 148), width=2)
            for bx, by, br in [(232, 170, 5), (266, 194, 4), (248, 216, 6), (274, 160, 3)]:
                dr.ellipse([bx-br, by-br, bx+br, by+br], outline=(255, 236, 200), width=1)
        else:
            # Golden gooseneck steam ribbons
            for sx in [238, 256, 274]:
                dr.arc([sx-14, 52, sx+14, 110], 110, 260, fill=(255, 244, 220), width=2)
    else:
        # Luxury ceramic café cup + saucer + latte art / matcha cloud foam
        dr.arc([296, 148, 342, 216], 270, 90, fill=(244, 238, 228), width=9)
        dr.pieslice([192, 126, 320, 256], 0, 180, fill=(244, 238, 228))
        dr.rectangle([192, 126, 320, 195], fill=(244, 238, 228))
        dr.ellipse([192, 114, 320, 144], fill=mid, outline=(250, 246, 238), width=3)
        # Rosetta latte art / fluffy matcha cream cloud
        dr.ellipse([216, 119, 296, 139], fill=hi)
        dr.ellipse([238, 123, 274, 135], fill=mid)
        for sx in [236, 258, 280]:
            dr.arc([sx-12, 54, sx+12, 108], 100, 255, fill=(255, 248, 236), width=2)
    # Subtle warm vignette border
    dr.rectangle([10, 10, W-11, H-11], outline=(218, 182, 110), width=2)
    out_p = os.path.join(TEX_DIR, f"{fname}.jpg")
    img.save(out_p, quality=92)
    print(f"ART: {fname}.jpg")
