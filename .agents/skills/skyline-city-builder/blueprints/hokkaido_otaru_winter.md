# Blueprint: Hokkaido · Otaru Canal Winter Snow Wonderland (`/otaru`)

> **Target Executor**: OpenAI Codex / Antigravity using `.agents/skills/skyline-city-builder/SKILL.md`
> **Design Positioning**: Pure Japanese Winter Snow Dreamscape (*Love Letter* / *Otaru Snow Light Path* aesthetic) — forming maximum stylistic contrast with Shanghai (vertical cyberpunk metropolis) and Tokyo (red-white tower + Mt. Fuji + April Sakura), and pairing naturally with the site's unified `CATHY (萨克斯纯享版)` saxophone soundtrack.

---

## 1. Identity, Route & Portal Registry

| Field | Value |
| :--- | :--- |
| **City ID** | `otaru` |
| **Direct HTML File** | `web_viewer/otaru.html` (serves direct `HTTP 200 OK` at `/otaru` on Cloudflare Pages) |
| **Main Draco GLB** | `web_viewer/otaru_1to1_draco.glb` (`target <= 2.4 MB`) |
| **Hero Tree GLB** | `web_viewer/snow_pine_hero.glb` (`<= 45 KB`, snow-laden Hokkaido spruce) |
| **JSON Data Files** | `web_viewer/otaru_canal_path.json`, `web_viewer/otaru_lamps.json`, `web_viewer/otaru_trees.json` |
| **WGS-84 Origin** | `LAT0 = 43.1977`, `LON0 = 141.0018` (Asakusa Bridge / 浅草桥) |
| **Airport / Code** | `iata: 'CTS'`, `code: 'OTR'`, `tzOffset: 9`, `tzLabel: 'UTC+9'` |
| **Accent Color** | `#7dd3fc` (Hokkaido winter ice-blue) |
| **Music Player Pos** | `musicPos: 'bottom-left'` (keep bottom-left open; right console sits at top-right) |

### Required `web_viewer/skyline_portal.js` Multi-City Upgrade
1. Insert `otaru` into `CITIES` right after `tokyo` with `available: true`:
   - `zh: { name: '北海道 · 小樽运河', sub: '冬日雪夜 × 63 盏煤气灯 × 雪灯之路', tag: '已开放' }`
   - `en: { name: 'Hokkaido · Otaru Canal', sub: 'Winter Snow Night × Gas Lamps × Snow Light Path', tag: 'LIVE' }`
2. Update `worldCount` dynamically to reflect `CITIES.filter(c => c.available).length` (`3 城已通航` / `3 CITIES LIVE`).
3. Upgrade the top-bar Hover Boarding Pass (`#sp-boarding-pass`) to support switching between **all live destinations** (e.g., compact destination tabs at the top of the boarding pass so from Shanghai you can pick **Tokyo** or **Hokkaido Otaru**, and from Otaru you can pick **Tokyo** or **Shanghai**!) with live Haversine distance & 3D Earth Great-Circle routing!
4. Bump `skyline_portal.js?v=5` across `index.html`, `fast.html`, `tokyo.html`, `tokyotower.html`, and `otaru.html`.
5. Register `/otaru` in `server.js` and add `/otaru/ /otaru 301` to `web_viewer/_redirects`.

---

## 2. Blender 5.3 Build Pipeline (`hokkaido_otaru/build_otaru.py` & `build_snow_pine.py`)

### 2.1 Real OSM Geographic Data (`±1,400m` around `43.1977, 141.0018`)
- Fetch OSM `building`, `waterway=canal`, `natural=coastline`, `highway` via Overpass API and cache to `hokkaido_otaru/osm_otaru.json`.
- Project strictly to local meters `(bx, by)` centered on Asakusa Bridge `(0, 0)`.

### 2.2 Museum-Grade Hero Architecture (Batch by Semantic Material)
1. **S-Curved Otaru Canal (`OT_CanalStoneWall`, `OT_CanalBed`, `OT_SnowPromenade`)**:
   - Authentic curved stone masonry walls rising `2.4m` above water (`z = -0.7m`), sloped snowbanks piled organically along the canal ledges (`+0.35m` puffy snow mounds), snow-dusted cobblestone promenade along the West bank, and iron chain bollards.
2. **Historic Otaru Stone & Red-Brick Warehouses (`OT_StoneWarehouse`, `OT_RedBrickWarehouse`, `OT_SnowRoof`, `OT_Icicles`, `OT_WarmWin`, `OT_DarkTimber`)**:
   - At least 16 detailed hero warehouses lining the East bank from Asakusa Bridge to North Canal:
     - Sapporo soft-stone masonry blocks with corner quoins, recessed multi-pane arched/rectangular windows glowing warm amber (`2600K–3000K`), green/dark-slate entrance awnings, gable roofs topped with **sculpted 0.45m overhanging pillowy snow blankets**, and **crystal icicle rows** hanging along every eave!
3. **63 Victorian Cast-Iron Gas Lamps (`OT_GasLampIron`, `OT_GasLampGlow`, `OT_WinterBlueLED`)**:
   - Spaced ~18m along the West promenade & bridges: fluted dark-iron pole, twin scroll arms, hexagonal glowing amber lanterns, tiny snow cap on top, plus draped **ice-blue Otaru Snow Story LED garlands** along the railings & lamp arms (toggleable in Three.js!).
4. **Asakusa Bridge (`浅草桥`, `0, 0`) & Chuo Bridge (`中央桥`)**:
   - Arched stone parapets, lamp pedestals, snow-covered coping stones, iron balustrade.
5. **Distant Mount Tengu (`天狗山 532m`, SW ~2.6km) & Ishikari Bay (`石狩湾`, NE)**:
   - Sculpted snow-mantled mountain backdrop with softly illuminated diagonal **ski-slope floodlight runs** and summit ropeway station light; distant Otaru Port breakwater & lighthouse beacon across the bay.
6. **Surrounding Otaru Town (`OT_OSM_Town`, `OT_OSM_RoofSnow`)**:
   - 3,500–4,500 real OSM footprints with pitched snow-covered roofs (zero bright white flat rooftop clutter!).

### 2.3 Standalone Snow-Laden Spruce Tree (`build_snow_pine.py` → `snow_pine_hero.glb`)
- Conical Hokkaido Yezo Spruce (`虾夷松`), tapered bark trunk + drooping tiered branch cards with photorealistic snow-dusted evergreen pine alpha texture (`web_viewer/tex/snow_pine_alpha.png`, chroma-despilled + 4px RGB mipmap bleed) and **outward-transferred spherical normals**. Export `<= 45 KB`.

---

## 3. Three.js Winter Shaders, Particles & Interactive Controls (`web_viewer/otaru.html`)

### 3.1 Canal Mirror Water & Reflection Shader
- Custom animated normal-rippled dark winter water shader combining:
  - Fresnel sky reflection (`day` icy teal-blue → `blue`/`night` deep obsidian navy)
  - Vertical elongated shimmering reflection streaks from the 63 warm amber gas lamps + ice-blue promenade LEDs + warehouse warm windows
  - Subtle floating snow slush / ice fringe along the canal stone edge!

### 3.2 Live Animated Elements
- **2,200 Swirling 3D Powder Snowflakes (`THREE.InstancedMesh`)**:
  - 900 camera-centered foreground flakes (wrapping in a `70×45×70m` box around camera so snow is lush in EVERY close-up and wide shot!) + 1,300 canal-wide drifting snow flurries with gentle sinusoidal wind gusts.
- **3 Heated Otaru Canal Cruise Boats**:
  - Detailed low-profile wooden/glass canopy boats with warm glowing cabin windows gliding slowly along `otaru_canal_path.json` with soft wake trails.
- **Signature Festival Toggle — `🕯️ 雪灯之路 (Snow Light Path)` (Default: ON)**:
  - Floats **180 gently bobbing glass-buoy candle lanterns (`浮き玉キャンドル`)** down the canal + illuminates the snow-bank candle alcoves + toggles the iconic Otaru Snow Story ice-blue railing garlands!

### 3.3 Four Winter 24H Atmosphere Presets & Five Zero-Loss Film Filters
- **TOD Buttons (`row4`)**:
  1. `❄️ 晴雪` (`day` — Bright crisp Hokkaido winter sun, pale cerulean sky, sparkling white snow)
  2. `🌅 粉霞` (`sunset` — Pastel pink-amber alpenglow across snowy roofs & Mt. Tengu, gas lamps glowing)
  3. `🌌 蓝调` (`blue` — **DEFAULT!** Iconic *Love Letter* sapphire twilight + warm gas lamps + ice-blue canal lights)
  4. `🌃 雪夜` (`night` — Deep velvety midnight snowstorm + mirror canal reflections + ski slope glow)
- **Zero-Loss CSS Film Filters (`row5`) — Exact Formulas**:
  - `none` (`原色 / Natural`): `filter: none`, tint opacity `0`
  - `love_letter` (`情书蓝 / Love Letter`): `filter: brightness(1.06) contrast(1.04) saturate(1.12) hue-rotate(6deg)` + soft screen veil `linear-gradient(180deg, rgba(165, 215, 255, 0.16), rgba(245, 248, 255, 0.10))` — dreamy Shunji Iwai pastel snow-blue!
  - `amber_film` (`暖灯胶片 / Amber Film`): `filter: brightness(1.04) contrast(1.12) saturate(1.18) sepia(0.10) hue-rotate(-4deg)` + radial warm glow `rgba(255, 216, 150, 0.14)` — rich Kodachrome contrast between 2700K gas lamps and dark blue canal!
  - `powder_soft` (`粉雪柔焦 / Powder Soft`): `filter: brightness(1.10) contrast(0.98) saturate(1.04)` + airy frosty veil `rgba(230, 244, 255, 0.16)` — delicate high-key Hokkaido snow mist!
  - `arctic_blue` (`极夜冷调 / Arctic Blue`): `filter: brightness(1.02) contrast(1.14) saturate(1.18) hue-rotate(12deg)` + deep sapphire top wash `rgba(80, 150, 255, 0.18)` — vivid Otaru Snow Story ice-blue illumination!
  - Strictly CSS `filter` on `#canvas-wrap` + soft screen overlay `<div>` — **NEVER raw `ShaderPass` after `UnrealBloomPass`!**

### 3.3B Iconic Signature Shot Cards (Codex MUST Visually Match These Reference Photos!)
All reference photos are bundled in `.agents/skills/skyline-city-builder/blueprints/refs/`:
1. **Shot Card A (`asakusa_classic`, FOV `42°`)** → Match [`refs/otaru_shot1_canal_night.jpg`](./refs/otaru_shot1_canal_night.jpg):
   - Elevated Asakusa Bridge framing: stone warehouses with icicles & warm glowing windows along the right curve, snowbanks dipping into black mirror canal water, warm golden gas lamps + ice-blue promenade LEDs reflecting vertically down the water! Pair with `blue` / `night` + `amber_film` or `arctic_blue`.
2. **Shot Card B (`funamizaka_slope`, FOV `34°` Telephoto!)** → Match [`refs/otaru_shot2_funamizaka.jpg`](./refs/otaru_shot2_funamizaka.jpg):
   - Iconic *Love Letter* steep 15% winter slope (`船見坂` + yellow `15%` road sign in foreground left!), snow-piled houses & power poles framing a wet-slush dark asphalt lane plunging straight down to Otaru Port and the pale winter horizon of Ishikari Bay! Pair with `day` + `love_letter` or `powder_soft`.
3. **Shot Card C (`promenade_walk`, FOV `46°`)** → Match [`refs/otaru_shot3_snow_story.jpg`](./refs/otaru_shot3_snow_story.jpg):
   - Eye-level snow-covered stone promenade beside twin-globe Victorian gas lamp draped in glowing cyan-blue LED garlands, drifting powder snow haloing the lamp glow, snowy warehouses curving into winter mist! Pair with `blue` + `arctic_blue` + `🕯️ 雪灯之路` ON.

### 3.4 Right-Side Winter & Lighting Console
- `❄️ 飘雪强度 / Snowfall` (`0% – 200%`, default `100%`)
- `☃️ 积雪厚度 / Snow Cover` (`40% – 100%`, live `uSnowCover` uniform)
- `🏮 煤气灯暖度 / Gas Lamp Glow` (`0% – 200%`)
- `🌊 运河倒影 / Mirror Reflect` (`0% – 200%`)
- `🌫️ 寒雾浓度 / Winter Mist` (`0% – 200%`)
- `💫 Bloom 泛光 / Bloom` & `📷 相机 ISO / Exposure`
- `🕯️ 雪灯之路限定 / Snow Light Path` ON/OFF toggle + `💙 蓝灯饰 / Blue Garlands` ON/OFF toggle
- `↺ 还原默认雪夜光影 / Reset Winter Defaults`

### 3.5 Eight Curated Camera Presets & Strict Anti-Clipping Bounds
- Default `controls.minDistance = 22`, `controls.maxDistance = 680` (relaxed to `1350` ONLY for `tengu_view`, `harbor_aerial`, `topdown`).
- Clamp `camera.position.y >= 2.2` and `<= 420` (except `topdown`), and horizontal distance from origin `<= 900m` (normal views) so wheel zoom-out NEVER exposes any outer map edge.
- Presets:
  1. `asakusa_classic` — 📸 浅草桥经典雪夜（Default Hero! Mirrors `otaru_canal_night.jpg`）
  2. `snow_light_path` — 🕯️ 雪灯之路运河水面特写
  3. `promenade_walk` — 🚶 石板步道煤气灯雪夜（Mirrors `otaru_snow_story.jpg`）
  4. `warehouse_icicles` — ❄️ 石造仓库冰柱与暖窗特写
  5. `chuo_bridge` — 🌉 中央桥俯瞰运河游船
  6. `tengu_view` — 🏔️ 远眺天狗山滑雪场夜场全景
  7. `harbor_aerial` — 🚁 小樽港与石狩湾雪国航拍
  8. `topdown` — 🧭 OSM 1:1 顶视地图核验

### 3.6 3D Floating Landmarks (ZH / EN)
- `🌉 浅草桥 · 经典机位` / `🌉 Asakusa Bridge`
- `🏮 小樽运河石造仓库群` / `🏮 Historic Stone Warehouses`
- `🕯️ 雪灯之路 · 运河主航道` / `🕯️ Snow Light Path Canal`
- `🌉 中央桥 · 游船码头` / `🌉 Chuo Bridge Pier`
- `🏮 堺町通历史街区` / `🏮 Sakaimachi Historic St.`
- `⚓ 小樽港 · 石狩湾` / `⚓ Otaru Port · Ishikari Bay`
- `🏔️ 天狗山 532m · 夜场雪道` / `🏔️ Mt. Tengu 532m Ski Slopes`

---

## 4. Mandatory Acceptance Gate (Before Handing Back to User)

1. Run local server (`node server.js`) and execute:
   ```bash
   python .agents/skills/skyline-city-builder/scripts/verify_city_chrome.py --slug otaru --port 8765 --out ./qa_otaru
   ```
2. Visually inspect ALL generated screenshots (`intro_zh`, `scene_zh`, `scene_en`, `max_zoomout`, `max_zoomin`) AND verify 3D Earth flight `Shanghai ↔ Tokyo ↔ Otaru` works cleanly with `ERRORS: 0 []`.
3. Only after user confirms visual satisfaction, deploy via:
   ```powershell
   powershell -ExecutionPolicy Bypass -File .agents/skills/skyline-city-builder/scripts/deploy_pages.ps1 -Slug otaru
   ```
