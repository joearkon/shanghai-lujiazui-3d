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
5. **Hero Vintage Red-White `OTARU` Mt. Tengu Ropeway (`天狗山复古红白缆车`, `OT_RopewayRed`, `OT_RopewayWhite`, `OT_RopewaySteel`, `OT_RopewayCable`)**:
   - Modeled directly from [`refs/user_ref_otaru_ropeway_film.jpg`](./refs/user_ref_otaru_ropeway_film.jpg)!
   - Vintage rounded-corner **crimson-red & cream-white cabin** with bold **`OTARU`** side lettering, multi-pane frosty glass windows, **thick snow pillow sitting on the cabin roof**, detailed steel A-frame hanger arm + multi-wheel pulley bogie gliding smoothly along twin steel haul/track cables high above the snowy ski slope, dark birch/pine hillside woods, and misty Otaru town + Ishikari Bay!
6. **Hero Telephoto Snow-Slope Street (`船见坂 / 雪国长焦坡道`, `OT_UtilityPoles`, `OT_PowerWires`, `OT_ShopSignsJP`, `OT_TaxiBody`)**:
   - Modeled directly from [`refs/user_ref_otaru_telephoto_street_film.jpg`](./refs/user_ref_otaru_telephoto_street_film.jpg)!
   - Steep snow-packed Japanese uphill avenue lined with concrete utility poles + crossbars + catenary overhead power wires + weathered vertical Japanese shop signs (`金子商店`, `珈琲`, `小樽食堂`) + detailed **classic Toyota Crown Comfort Japanese Taxis** with glowing warm halogen headlights (`2900K`), tiny roof lantern, and glowing red `空車` dashboard sign gliding slowly down the snowy slope!
7. **Hero Hokkaido JR Snowy Station Platform (`JR 雪国月台`, `OT_JRPlatform`, `OT_JRCanopy`, `OT_JRSign`, `OT_VendingMachine`)**:
   - Modeled directly from [`refs/user_ref_jr_station_film.jpg`](./refs/user_ref_jr_station_film.jpg)!
   - Authentic snowy Hokkaido JR station platform beside the town slope: dark-slate steel-truss canopy dusted with snow, brick-block platform apron, wooden snow barrier, iconic white-and-JR-green station nameplate (`おたる / 小樽` or `Otaru`) topped with a thick sculpted snow mound, glowing retro Japanese vending machine, and steep Nordic-style triangular gable snow houses + dark Hokkaido spruce trees behind!
8. **Distant Mount Tengu (`天狗山 532m`, SW ~2.4km) & Ishikari Bay (`石狩湾`, NE)** + **Surrounding Otaru Town (`OT_OSM_Town`, `OT_OSM_RoofSnow`)**:
   - 3,500–4,500 real OSM footprints with pitched snow-covered roofs (zero bright white flat rooftop clutter!).

### 2.3B Fujifilm Pro 400H / *Love Letter* 35mm Analog Film Color Science (CRITICAL!)
Match the exact photographic mood across [`refs/user_ref_jr_station_film.jpg`](./refs/user_ref_jr_station_film.jpg), [`refs/user_ref_otaru_ropeway_film.jpg`](./refs/user_ref_otaru_ropeway_film.jpg), and [`refs/user_ref_otaru_telephoto_street_film.jpg`](./refs/user_ref_otaru_telephoto_street_film.jpg):
- **Periwinkle-Blue Snow Shadows (NOT muddy grey!)**: Set `hemiLight.color` to cool icy sky blue (`0xa8ccf0`) and `hemiLight.groundColor` to luminous Fuji winter shadow blue (`0x6f8eb5`), so snow in shadow reads as delicate periwinkle-blue while sunlit snow reads crisp creamy ice-white (`0xf2f7ff`)!
- **Muted Cool-Teal Architecture & One Nostalgic Color Pop**: Keep surrounding concrete, timber, and pines subtly cool and understated so the **crimson `OTARU` ropeway**, **JR green stripe**, **warm amber gas lamps / halogen taxi headlights**, and **red `空車` sign** pop like real 35mm Japanese film!
- **Pastel Dusk Cloud Undersides**: In `sunset` / `blue` modes, tint sky clouds with delicate muted slate-blue (`0x7e96b2`) and faint rose-pink rims (`0xe2b8c0`) — never garish neon!
- **Zero-Loss 35mm Analog Film Grain Overlay (`#film-grain-layer`)**: Add a subtle fullscreen tiled noise grain layer (`pointer-events: none; mix-blend-mode: overlay; opacity: 0.055–0.09`, toggleable via right console `🎞️ 胶片颗粒` slider!) + soft vignette so every camera preset looks like a real 35mm Fujifilm / Kodak Portra photograph without touching Three.js ACES tone mapping!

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
All reference photos are bundled in `.agents/skills/skyline-city-builder/blueprints/refs/`. **Prioritize the 3 user-uploaded film north-star shots first!**
1. **Shot Card 1 — `otaru_ropeway` (`FOV 42°`, USER HERO SHOT!)** → Match [`refs/user_ref_otaru_ropeway_film.jpg`](./refs/user_ref_otaru_ropeway_film.jpg):
   - Elevated chase/overlook framing right alongside the **red-white `OTARU` Mt. Tengu Ropeway cabin** (snow piled on cabin roof, steel pulley bogie gripping twin dark cables), sweeping down over white ski-slope snow, dark birch/pine hillside woods, misty snowy Otaru town below, and pale slate-blue sky with delicate salmon-pink dusk clouds! Pair with `sunset` / `blue` + `love_letter` film filter + `35mm film grain`.
2. **Shot Card 2 — `telephoto_taxi_street` (`FOV 24°` 200mm Telephoto, USER HERO SHOT!)** → Match [`refs/user_ref_otaru_telephoto_street_film.jpg`](./refs/user_ref_otaru_telephoto_street_film.jpg):
   - Compressed Japanese 200mm telephoto looking straight up a steep snow-packed Otaru slope: concrete utility poles & crisscrossing overhead power wires framing retro Japanese shop signs, hillside school/houses rising steeply behind, and classic white Japanese taxis with warm halogen headlights & glowing red `空車` dashboard sign rolling toward camera! Pair with `day` / `blue` + `love_letter` or `powder_soft` + `35mm film grain`.
3. **Shot Card 3 — `jr_snow_station` (`FOV 40°`, USER HERO SHOT!)** → Match [`refs/user_ref_jr_station_film.jpg`](./refs/user_ref_jr_station_film.jpg):
   - Crisp Fuji-blue snow shadow framing at the snowy Hokkaido JR platform: snow-topped green-stripe station nameplate in foreground/midground, dark blue-steel platform canopy, glowing vending machine, snowdrifts, dark spruce trees, and steep triangular gable snow roofs under bright winter sky! Pair with `day` + `love_letter` (Fujifilm Pro 400H).
4. **Shot Card 4 — `asakusa_classic` (`FOV 42°`)** → Match [`refs/otaru_shot1_canal_night.jpg`](./refs/otaru_shot1_canal_night.jpg):
   - Elevated Asakusa Bridge framing: stone warehouses with icicles & warm glowing windows along the right curve, snowbanks dipping into black mirror canal water, warm golden gas lamps + ice-blue promenade LEDs reflecting vertically down the water! Pair with `blue` / `night` + `amber_film`.
5. **Shot Card 5 — `promenade_walk` (`FOV 46°`)** → Match [`refs/otaru_shot3_snow_story.jpg`](./refs/otaru_shot3_snow_story.jpg):
   - Eye-level snow-covered stone promenade beside twin-globe Victorian gas lamp draped in glowing cyan-blue LED garlands, drifting powder snow haloing the lamp glow! Pair with `blue` + `arctic_blue` + `🕯️ 雪灯之路` ON.

### 3.4 Right-Side Winter & Lighting Console
- `❄️ 飘雪强度 / Snowfall` (`0% – 200%`, default `100%`)
- `☃️ 积雪厚度 / Snow Cover` (`40% – 100%`, live `uSnowCover` uniform)
- `🎞️ 35mm 胶片颗粒 / Film Grain` (`0% – 150%`, default `75%` — zero-loss monochrome analog grain + subtle vignette)
- `🏮 煤气灯暖度 / Gas Lamp Glow` (`0% – 200%`)
- `🌊 运河倒影 / Mirror Reflect` (`0% – 200%`)
- `🌫️ 寒雾浓度 / Winter Mist` (`0% – 200%`)
- `💫 Bloom 泛光 / Bloom` & `📷 相机 ISO / Exposure`
- `🕯️ 雪灯之路限定 / Snow Light Path` ON/OFF toggle + `💙 蓝灯饰 / Blue Garlands` ON/OFF toggle
- `↺ 还原默认胶片雪景 / Reset Winter Film Defaults`

### 3.5 Nine Curated Camera Presets & Strict Anti-Clipping Bounds
- Default `controls.minDistance = 22`, `controls.maxDistance = 680` (relaxed to `1450` ONLY for `otaru_ropeway`, `harbor_aerial`, `topdown`).
- Clamp `camera.position.y >= 2.2` and `<= 520` (except `topdown`), and horizontal distance from origin `<= 950m` (normal views) so wheel zoom-out NEVER exposes any outer map edge.
- Presets:
  1. `otaru_ropeway` — 🚠 天狗山红白 OTARU 缆车 × 暮色雪坡（**USER HERO SHOT 1** · 复刻 `user_ref_otaru_ropeway_film.jpg`）
  2. `telephoto_taxi_street` — 🚕 200mm 长焦雪坡 × 电线杆 × 复古出租车（**USER HERO SHOT 2** · 复刻 `user_ref_otaru_telephoto_street_film.jpg`）
  3. `jr_snow_station` — 🚉 JR 雪国月台 × 富士蓝阴影 × 积雪站牌（**USER HERO SHOT 3** · 复刻 `user_ref_jr_station_film.jpg`）
  4. `asakusa_classic` — 📸 浅草桥经典雪夜运河（复刻 `otaru_shot1_canal_night.jpg`）
  5. `promenade_walk` — 🚶 石板步道煤气灯雪夜（复刻 `otaru_shot3_snow_story.jpg`）
  6. `snow_light_path` — 🕯️ 雪灯之路运河水面浮球特写
  7. `warehouse_icicles` — ❄️ 石造仓库冰柱与暖窗特写
  8. `harbor_aerial` — 🚁 小樽港与石狩湾高空雪国航拍
  9. `topdown` — 🧭 OSM 1:1 顶视地图核验

### 3.6 3D Floating Landmarks (ZH / EN)
- `🚠 天狗山红白缆车 OTARU` / `🚠 Mt. Tengu OTARU Ropeway`
- `🚕 船见坂 · 200mm 雪街` / `🚕 Funamizaka Snow Slope`
- `🚉 JR 小樽雪国月台` / `🚉 JR Otaru Snow Station`
- `🌉 浅草桥 · 经典机位` / `🌉 Asakusa Bridge`
- `🏮 小樽运河石造仓库群` / `🏮 Historic Stone Warehouses`
- `🕯️ 雪灯之路 · 运河主航道` / `🕯️ Snow Light Path Canal`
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
