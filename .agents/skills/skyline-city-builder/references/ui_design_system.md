# Skyline 3D Unified UI & Typography Design System

Every new city page (`<slug>.html`) MUST visually belong to the exact same cinema-grade design family as **Shanghai Lujiazui (`web_viewer/index.html`)** and **Tokyo Tower (`web_viewer/tokyo.html`)**. Do NOT invent mismatched plain dark boxes, default browser fonts, or oversized panels.

---

## 1. Typography (Mandatory Font Stack)

Load `Noto Sans SC` + `Noto Serif SC` from the China/Global fast mirror `fonts.loli.net` in `<head>`:
```html
<link rel="preconnect" href="https://fonts.loli.net" crossorigin />
<link href="https://fonts.loli.net/css2?family=Noto+Sans+SC:wght@300;400;500;600&family=Noto+Serif+SC:wght@400;600;700&display=swap" rel="stylesheet" />
```
- **Display / Hero Serif** (Intro `.intro-title`, Brand Card `h1`):
  `font-family: "Noto Serif SC", "Source Han Serif SC", "Songti SC", "STSong", serif;`
  - Intro title: `font-size: clamp(42px, 6vw, 76px); font-weight: 700; letter-spacing: 0.14em; color: #fff; text-shadow: 0 8px 34px rgba(0,0,0,0.55);`
  - Brand card `h1`: `font-size: 16–17px; font-weight: 600; letter-spacing: 2px; color: #fbf7ee;`
- **UI Body & Controls**:
  `font-family: "Noto Sans SC", "PingFang SC", "Hiragino Sans", "Microsoft YaHei", system-ui, sans-serif;`
- **Numeric Readouts** (ISO, angles, clocks, percentages):
  Always set `font-variant-numeric: tabular-nums;` so slider/telemetry numbers never jitter horizontally.
- **Eyebrow Overlines** (`.intro-en`, `.brand-eyebrow`):
  `font-size: 9.5–12px; letter-spacing: 0.28em–0.44em; text-transform: uppercase;` in the city's signature accent tint.

---

## 2. Obsidian Frosted Glass Surface Tokens

Use the unified translucent obsidian glass aesthetic (NEVER opaque flat `#1e293b` cards):
- **Primary Glass Card** (`.brand-card`, `.side-panel`, `.light-console`):
  ```css
  background: linear-gradient(155deg, rgba(255, 252, 245, 0.08) 0%, rgba(12, 18, 34, 0.72) 48%, rgba(8, 12, 24, 0.80) 100%);
  backdrop-filter: blur(16px) saturate(155%);
  -webkit-backdrop-filter: blur(16px) saturate(155%);
  border: 1px solid rgba(255, 255, 255, 0.13);
  border-top-color: rgba(255, 255, 255, 0.26);
  border-radius: 16px;
  box-shadow: 0 14px 38px rgba(0, 0, 0, 0.44), inset 0 1px 0 rgba(255, 255, 255, 0.16);
  ```
- **Brand Card Left Accent Bar**: `border-left: 2px solid var(--city-accent);` (gives instant editorial polish matching Shanghai!).
- **City Accent Color Palette** (swap `--city-accent` per city while keeping base obsidian `#060a14` identical):
  - **Shanghai**: Champagne Gold `#f5b942` / `#fde68a`
  - **Tokyo**: Sunset Coral-Orange `#fb923c` / `#fed7aa` (Sakura toggle: `#f472b6`)
  - **Hokkaido · Otaru Winter**: Fuji Ice-Blue `#7dd3fc` / `#bae6fd` + Gas-Lamp Warm Amber `#fbbf24`
  - **Hokkaido · Hakodate Winter**: Harbor Gold `#fbbf24` / `#fde68a` + Cobalt Twilight `#60a5fa`

---

## 3. Exact Spatial Layout & Viewport Budget (Zero Clutter, Zero Overflow)

Copy the exact layout proportions from `web_viewer/tokyo.html`:

1. **Editorial Split Intro Screen (`#intro`)**:
   - Fullscreen (`position: fixed; inset: 0; z-index: 60;`), soft directional vignette over live 3D scene (`backdrop-filter: blur(4px)`).
   - **Left side**: Grand serif city title + thin accent divider rule (`width: 140px; height: 1px`) + crisp subtitle (`max-width: 560px`) + glowing pill CTA button (`border-radius: 999px`).
   - **Right side**: Leave `padding-right: clamp(380px, 32vw, 460px)` cleanly open for the shared `SkylinePortal` **World 3D Destinations Panel** (`#sp-world-panel`).
   - **Top-right**: Reserved for shared `中 / EN` segmented pill.
2. **Top Bar (`.hud-top`)**:
   - `position: fixed; top: 14px; left: 16px; right: 16px; z-index: 24; display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; pointer-events: none;`
   - Left: `.brand-card` (eyebrow + serif `h1`, ~210–255px wide).
   - Center: Mounted automatically by `SkylinePortal` (Airline Capsule + `中 / EN` pill, ~340px wide).
   - Right: `.top-actions` — 3 compact pill buttons (`🎛️ 光影控制台`, `🏷️ 地标标注`, `👁️ 隐藏UI`, `border-radius: 999px; font-size: 12px;`).
3. **Left Control Panel (`.side-panel`)**:
   - `position: fixed; top: 82px; left: 16px; width: 248px; max-height: calc(100vh - 110px); overflow-y: auto;`
   - Uses compact `<select class="cam-select">` + `◀` / `▶` stepper + 3 quick-preset chips (`row3`), compact 4/5-column button grids (`row4` / `row5`) for TOD & Film Filters, and 1 full-width glowing seasonal feature toggle (e.g., `🌸 四月樱花季` / `🕯️ 小樽雪灯之路`).
   - Keep left panel height compact (`<= 440px` on 900p screens) so bottom-left stays completely clear for the shared `CATHY` Music Player (`musicPos: 'bottom-left'`)!
4. **Right Lighting Console (`.light-console`)**:
   - `position: fixed; top: 82px; right: 16px; width: 244px; max-height: calc(100vh - 110px); overflow-y: auto;`
   - Collapsible via top-right `🎛️ 光影控制台` pill.
   - Crisp `11px` slider headers (`label` left, `tabular-nums` golden value right) + slim `height: 4px` range sliders styled with `accent-color: var(--city-accent)` + subtle `↺ 还原默认光影` reset button at bottom.
5. **Bottom Hint Pill (`#bottom-hint`) & Clean-UI Mode (`KeyH`)**:
   - Centered frosted pill at `bottom: 14px` (`font-size: 11.5px; border-radius: 999px;`).
   - Pressing `H` or clicking `👁️ 隐藏UI` adds `body.clean-ui`, hiding `.hud-top`, `.side-panel`, `.light-console`, `#bottom-hint`, `#labels-layer`, and `.sp-music`, and showing only `#btn-restore-ui` (`👁️ 显示界面 (H)`) at top-right.

---

## 4. 3D Floating Landmark Badges (`.lbl-tag`)

Match the refined pill badges from `tokyo.html` & `index.html`:
```css
.lbl-tag {
  position: absolute; transform: translate(-50%, -100%);
  padding: 3px 10px; border-radius: 999px;
  background: rgba(10, 16, 30, 0.72); backdrop-filter: blur(8px);
  border: 1px solid rgba(255, 255, 255, 0.22);
  font-size: 11px; font-weight: 600; color: #f1f5f9; white-space: nowrap;
}
```
- Use semantic border/text color classes: `.hero` (accent gold/orange, `12px`), `.water`/`.bay` (ice-blue `#bae6fd`), `.historic` (warm amber/crimson `#fecaca`).
- Strictly keep `pointer-events: none` on `#labels-layer` (or only on clickable pins) so 3D orbit drag never snags on labels.
