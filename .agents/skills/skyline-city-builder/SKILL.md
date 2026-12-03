---
name: skyline-city-builder
description: >-
  End-to-end 1:1 WGS-84 3D real-world city & landmark production pipeline for the
  Skyline 3D multi-city web showcase (Blender 5.3 headless modeling + Draco 14-bit export
  + Three.js WebGL 24H atmosphere/shaders + 3D Earth Great-Circle Flight Portal +
  single-track CATHY audio integration + full ZH/EN bilingual UI + headless Chrome QA +
  Cloudflare Pages deployment). Use whenever adding a new 3D city/region (e.g., Hokkaido
  Otaru Winter, Hong Kong, New York, Paris) or upgrading an existing city in this repository.
---

# Skyline 3D City Builder Skill

Build and integrate any new 1:1 real-world 3D city into the **Skyline 3D** multi-city platform (`Shanghai` / `Tokyo` / `Hokkaido` / future cities) with cinema-grade lighting, zero-error WebGL performance, 3D Earth flight connectivity, and full ZH/EN localization.

---

## Core Architecture & File Layout

All cities share one static web root (`web_viewer/`) deployed on Cloudflare Pages (`shanghai-lujiazui-3d`):

- `<city_dir>/build_<city>.py` — Headless Blender 5.3 Python builder (OSM + Hero Landmarks + Draco GLB export)
- `web_viewer/<slug>.html` — Direct root HTML route (`/<slug>` returns direct HTTP 200 on Cloudflare Pages — NEVER rely on `_redirects` rewriting to `.html`!)
- `web_viewer/<slug>_1to1_draco.glb` — Main 1:1 Draco-compressed scene (`target <= 3.5 MB`, hard CF Pages limit `< 24 MB`)
- `web_viewer/<slug>_*.json` — Lightweight road/boat/tree/sign placement arrays
- `web_viewer/skyline_portal.js` — Shared Global Destinations Panel, Airline Capsule, Hover Boarding Pass, 60FPS 3D Earth Great-Circle Flight Simulator, Unified `CATHY` Music Player, and ZH/EN Language Store
- `server.js` — Local dev server (must map `/<slug>` → `<slug>.html`)

---

## Mandatory 6-Stage Pipeline

Execute stages in strict order. Read the linked reference doc before starting each stage.

### Stage 1: Blueprint & Geographic Data
1. Define exact WGS-84 origin `(LAT0, LON0)`, bounding radius (`1.2–2.2 km`), terrain/water elevation model, hero landmarks, signature seasonal gimmick, and 8–12 camera presets.
   - For Hokkaido Winter scenes, follow [blueprints/hokkaido_otaru_winter.md](./blueprints/hokkaido_otaru_winter.md) (`/otaru`) or [blueprints/hokkaido_hakodate_winter.md](./blueprints/hokkaido_hakodate_winter.md) (`/hakodate`).
2. Fetch real OpenStreetMap footprints, roads, waterways, and coastlines via Overpass API and project strictly to local meters `(X = East, Y = North)` using `cos(LAT0)`.

### Stage 2: Headless Blender 5.3 Modeling & Draco Export
Read [references/blender_and_draco.md](./references/blender_and_draco.md) before writing Blender scripts.
1. Model hero landmarks to museum-grade architectural proportion (roofs, eaves, cornices, window frames, street lamps, bridges, railings — never bare boxes).
2. Keep OSM surrounding buildings clean and matte (no noisy white rooftop clutter).
3. Model botanical trees / seasonal hero assets as standalone GLBs with real alpha-cutout textures and outward-transferred spherical normals (never low-poly icosahedron balls).
4. Run Blender headless (`D:\Program Files\blender\blender.exe --background --python ...`) and export Draco 14-bit GLB (`<= 3.5 MB` target).

### Stage 3: Three.js Web Viewer, Unified UI Design, 24H Atmosphere & Shaders
Read [references/ui_design_system.md](./references/ui_design_system.md) AND [references/threejs_and_pitfalls.md](./references/threejs_and_pitfalls.md) before writing any HTML/CSS or WebGL code.
1. Match the exact **Skyline 3D UI & Typography Design System** (`Noto Serif SC` + `Noto Sans SC` via `fonts.loli.net`, obsidian frosted-glass cards, editorial split Intro, compact `248px` left / `244px` right consoles, pill buttons, `H` clean-UI mode, floating pill 3D landmark tags) so every city looks unmistakably part of the same studio product as Shanghai & Tokyo.
2. Use `WebGLRenderer({ antialias: true, logarithmicDepthBuffer: true })` + `ACESFilmicToneMapping` + `RenderPass` + `UnrealBloomPass` (**NEVER append a raw `ShaderPass` after `UnrealBloomPass` without `OutputPass`**).
2. Build 4–5 distinct Time-of-Day presets + non-destructive CSS film filters + custom signature seasonal toggle + live right-side lighting console.
3. Enforce strict anti-clipping camera bounds (`minDistance`, `maxDistance`, horizontal radius clamp, altitude ceiling, ground floor `y >= 2.5`) so mouse-wheel zooming NEVER exposes the outer map edge.

### Stage 4: Portal, 3D Earth Flight, Music & Full ZH/EN Integration
Read [references/portal_i18n_contract.md](./references/portal_i18n_contract.md).
1. Register the new city inside `CITIES` in `web_viewer/skyline_portal.js` (`id`, `iata`, `code`, `route`, `lat`, `lon`, `tzOffset`, `available: true`, `zh`/`en` copy).
2. Mount `SkylinePortal.init(...)` in `<slug>.html`:
   - Top HUD airline capsule + hover boarding pass + `中 / EN` pill
   - Editorial split Intro screen (grand title left + World Destinations Panel right)
   - Unified `CATHY (萨克斯纯享版)` music player positioned in a collision-free bottom corner (`bottom-left` or `bottom-right`) — do NOT add duplicate audio elements or other BGM tracks!
   - Inbound `?from=...&tod=...&lang=...` arrival handler (skip intro, sync TOD/language, smooth aerial swoop-in).
3. Implement 100% bilingual `apply<City>Lang(lang)` covering intro, HUD, sliders, dropdowns, dynamic status labels, and all 3D landmark tags.
4. Register `/<slug>` route in `server.js`.

### Stage 5: Mandatory Headless Chrome Visual QA Gate
Never declare a city finished without running automated Chrome verification:
```bash
python .agents/skills/skyline-city-builder/scripts/verify_city_chrome.py --slug <slug> --port 8765
```
Verify ALL of the following before shipping:
- `ERRORS: 0 []` (zero console errors, zero page errors, zero 404 assets)
- Intro split layout: zero overlap between left title and right World Destinations Panel
- Top bar bounding boxes: zero overlap between brand card, portal dock, and top-right actions
- Full ZH and EN screenshots: zero untranslated strings, zero overflowing buttons
- 3D Earth flight click from/to another city lands cleanly with synced language & TOD
- Aggressive mouse-wheel zoom-out & zoom-in screenshots show zero exposed map edges or mesh clipping

### Stage 6: Safe Production Deployment & Git Release
Only run when the user explicitly requests publishing online:
```powershell
powershell -ExecutionPolicy Bypass -File .agents/skills/skyline-city-builder/scripts/deploy_pages.ps1 -Slug <slug>
```
Verify direct `HTTP 200 OK` (no `308` redirect) on `https://shanghai.kunkun1023.xyz/<slug>` and all `.glb` assets, then update `README.md` and push to GitHub.
