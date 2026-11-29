"""
Synthesize a lush, warm, studio-quality Shanghai Evening Fingerstyle Acoustic Guitar BGM
using physical Karplus-Strong plucked nylon/steel-string synthesis + Pentatonic Shanghai
melody + soft warm electric-piano pad + stereo hall reverb -> seamless 72s MP3 loop.
"""
import os, subprocess, wave
import numpy as np

OUT_DIR = r"D:\AI\gemini\shanghai_lujiazui_3towers\web_viewer\audio"
os.makedirs(OUT_DIR, exist_ok=True)
WAV_PATH = os.path.join(OUT_DIR, "shanghai_guitar_bgm.wav")
MP3_PATH = os.path.join(OUT_DIR, "shanghai_guitar_bgm.mp3")

SR = 44100
BPM = 76.0
BEAT = 60.0 / BPM
BAR = BEAT * 4.0
NUM_BARS = 24  # ~75.8 seconds seamless loop!
DUR = NUM_BARS * BAR
N_TOTAL = int((DUR + 2.5) * SR)

rng = np.random.default_rng(2026)

def midi_to_hz(m):
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))

def pluck_guitar(freq, dur_s, vel=0.7, brightness=0.52):
    """Physical Karplus-Strong nylon/acoustic guitar string with warm wooden body resonance."""
    n_samples = int(dur_s * SR)
    period = max(2, int(round(SR / freq)))
    # Soft finger-plucked excitation (low-passed noise burst + gentle sine body thump)
    exc = rng.uniform(-1.0, 1.0, period)
    # Smooth excitation to sound like warm fingerstyle nylon/phosphor-bronze guitar (not harsh harpsichord)
    for _ in range(3):
        exc = 0.5 * (exc + np.roll(exc, 1))
    exc -= np.mean(exc)

    buf = np.zeros(n_samples, dtype=np.float64)
    buf[:period] = exc * vel

    # Frequency-dependent damping so bass rings long and trebles decay gently
    decay = 0.9968 - 0.0012 * min(1.0, freq / 600.0)
    b = brightness
    for i in range(period, n_samples):
        buf[i] = decay * (b * buf[i - period] + (1.0 - b) * buf[i - period + 1])

    # Warm guitar body fundamental boost + smooth attack/release envelope
    t = np.arange(n_samples) / SR
    att = np.minimum(1.0, t / 0.008)
    rel = np.minimum(1.0, (dur_s - t) / 0.06)
    body = np.sin(2.0 * np.pi * freq * t) * np.exp(-t * 2.8) * 0.14 * vel
    return (buf + body) * att * np.clip(rel, 0.0, 1.0)

def warm_rhodes_note(freq, dur_s, vel=0.16):
    """Subtle warm electric-piano shimmer underneath the fingerstyle guitar."""
    n = int(dur_s * SR)
    t = np.arange(n) / SR
    env = np.minimum(1.0, t / 0.04) * np.exp(-t * 0.65) * np.minimum(1.0, (dur_s - t) / 0.15)
    sig = (
        np.sin(2 * np.pi * freq * t)
        + 0.22 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 2.5)
        + 0.06 * np.sin(2 * np.pi * freq * 3.0 * t) * np.exp(-t * 4.5)
    )
    return sig * env * vel

L = np.zeros(N_TOTAL, dtype=np.float64)
R = np.zeros(N_TOTAL, dtype=np.float64)

def add_stereo(sig, t_sec, pan=0.0):
    i0 = max(0, int(t_sec * SR))
    i1 = min(N_TOTAL, i0 + len(sig))
    if i0 >= N_TOTAL or i1 <= i0:
        return
    s = sig[:i1 - i0]
    gL = np.sqrt(0.5 * (1.0 - pan))
    gR = np.sqrt(0.5 * (1.0 + pan))
    L[i0:i1] += s * gL
    R[i0:i1] += s * gR

# Lush Shanghai Bund evening chord progression (C major / A minor pentatonic warmth, jazz-folk voicings)
# Each bar: (bass_midi, [chord_midis], melody_notes [(beat_offset, midi, vel, dur)])
PROGRESSION = [
    # Phrase A (Bars 0-7): Warm sunset over Huangpu River
    (48, [55, 60, 64, 67, 71], [(0.0, 76, 0.55, 1.8), (1.5, 74, 0.45, 1.2), (2.5, 72, 0.52, 1.6)]),  # Cmaj7
    (45, [52, 57, 60, 64, 67], [(0.0, 71, 0.52, 1.6), (1.5, 69, 0.48, 1.5), (3.0, 72, 0.46, 1.2)]),  # Am7
    (41, [48, 53, 57, 60, 64], [(0.0, 74, 0.55, 1.8), (2.0, 72, 0.48, 1.2), (3.0, 69, 0.50, 1.3)]),  # Fmaj7
    (43, [50, 55, 59, 62, 67], [(0.0, 71, 0.50, 2.2), (2.5, 67, 0.44, 1.6)]),                        # G6
    (48, [55, 60, 64, 67, 71], [(0.0, 76, 0.58, 1.6), (1.5, 79, 0.54, 1.5), (3.0, 76, 0.50, 1.3)]),  # Cmaj7
    (40, [47, 52, 55, 59, 64], [(0.0, 74, 0.52, 1.8), (2.0, 71, 0.48, 1.8)]),                        # Em7
    (41, [48, 53, 57, 62, 64], [(0.0, 72, 0.54, 1.5), (1.5, 69, 0.46, 1.2), (2.5, 67, 0.50, 1.6)]),  # Fmaj9
    (43, [50, 55, 60, 62, 67], [(0.0, 69, 0.52, 1.6), (2.0, 67, 0.48, 2.0)]),                        # G9sus4
]

# Arpeggio fingerstyle pattern (in beats within a 4/4 bar)
ARP_BEATS = [
    (0.0,  "bass", 0.72),
    (0.5,  0,      0.44),
    (1.0,  1,      0.48),
    (1.5,  2,      0.46),
    (2.0,  3,      0.52),
    (2.5,  1,      0.42),
    (3.0,  2,      0.48),
    (3.5,  4,      0.44),
]

for bar in range(NUM_BARS):
    t_bar = bar * BAR
    bass_m, chord_ms, mel = PROGRESSION[bar % len(PROGRESSION)]
    section = bar // 8  # 0: intimate solo guitar, 1: guitar + warm rhodes, 2: airy upper-octave harmonics

    # 1. Fingerstyle acoustic guitar arpeggio
    for b_off, idx, vel in ARP_BEATS:
        # Subtle human rubato timing jitter (+/- 8ms)
        t_note = t_bar + b_off * BEAT + rng.uniform(-0.008, 0.008)
        t_note = max(0.0, t_note)
        if idx == "bass":
            sig = pluck_guitar(midi_to_hz(bass_m), 3.6, vel=vel * 0.92, brightness=0.45)
            add_stereo(sig, t_note, pan=-0.18)
        else:
            m = chord_ms[idx % len(chord_ms)]
            sig = pluck_guitar(midi_to_hz(m), 2.8, vel=vel * 0.72, brightness=0.52)
            pan = -0.25 + 0.12 * (idx % 5)
            add_stereo(sig, t_note, pan=pan)

    # 2. Expressive Shanghai pentatonic melody on high strings
    for b_off, m, vel, dur_b in mel:
        m_play = m + (12 if (section == 2 and b_off >= 2.0) else 0)
        t_note = t_bar + b_off * BEAT + rng.uniform(-0.006, 0.010)
        sig = pluck_guitar(midi_to_hz(m_play), dur_b * BEAT + 1.4, vel=vel * 0.82, brightness=0.58)
        add_stereo(sig, t_note, pan=0.16)

    # 3. Soft warm electric piano pad in sections 1 & 2 (subtle atmospheric warmth)
    if section >= 1:
        for j, m in enumerate([bass_m + 12, chord_ms[1], chord_ms[3]]):
            pad = warm_rhodes_note(midi_to_hz(m), BAR * 1.15, vel=0.065 if section == 1 else 0.085)
            add_stereo(pad, t_bar + j * 0.04, pan=-0.30 + j * 0.30)

# Trim exact loop length & fold tail seamlessly back into start for 100% click-free infinite loop!
N_LOOP = int(round(DUR * SR))
tail_L = L[N_LOOP:]
tail_R = R[N_LOOP:]
L = L[:N_LOOP]
R = R[:N_LOOP]
L[:len(tail_L)] += tail_L
R[:len(tail_R)] += tail_R

# Lush stereo Schroeder/comb evening hall reverb (gentle & spacious)
def add_reverb(x, delays_ms, gains):
    y = x.copy()
    for d_ms, g in zip(delays_ms, gains):
        d = int(SR * d_ms / 1000.0)
        y += np.roll(x, d) * g
    return y

L_wet = add_reverb(L, [29, 47, 73, 113, 167], [0.22, 0.18, 0.14, 0.10, 0.07])
R_wet = add_reverb(R, [31, 53, 79, 127, 179], [0.22, 0.18, 0.14, 0.10, 0.07])
L = L * 0.78 + L_wet * 0.22 + R_wet * 0.08
R = R * 0.78 + R_wet * 0.22 + L_wet * 0.08

# Normalize gently to -1.5 dBFS
peak = max(np.max(np.abs(L)), np.max(np.abs(R)), 1e-6)
L = (L / peak) * 0.84
R = (R / peak) * 0.84

stereo = np.stack([L, R], axis=1)
pcm = (np.clip(stereo, -1.0, 1.0) * 32767.0).astype(np.int16)

with wave.open(WAV_PATH, "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes(pcm.tobytes())

subprocess.run([
    "ffmpeg", "-y", "-i", WAV_PATH,
    "-codec:a", "libmp3lame", "-b:a", "192k", "-ar", "44100",
    MP3_PATH
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
os.remove(WAV_PATH)
print(f"GENERATED: {MP3_PATH} ({os.path.getsize(MP3_PATH)/1024:.1f} KB, {DUR:.1f}s seamless loop)")
