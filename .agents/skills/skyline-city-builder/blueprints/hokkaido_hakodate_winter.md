# Blueprint: Hokkaido · Hakodate Winter Double-Bay Million-Dollar Night View (`/hakodate`)

> **Target Executor**: OpenAI Codex / Antigravity using `.agents/skills/skyline-city-builder/SKILL.md`
> **Design Positioning**: World's Top 3 Night View in Winter — the iconic hourglass double-bay glowing city isthmus seen from snow-mantled Mount Hakodate (334m), paired with eye-level snow-covered **Hachiman-zaka Slope (八幡坂)** leading straight to Hakodate Port and **Kanemori Red Brick Warehouses (金森红砖仓库)** with the famous **Hakodate Winter Floating Giant Christmas Tree**!

---

## 1. Identity, Route & Portal Registry

| Field | Value |
| :--- | :--- |
| **City ID** | `hakodate` |
| **Direct HTML File** | `web_viewer/hakodate.html` (serves direct `HTTP 200 OK` at `/hakodate` on Cloudflare Pages) |
| **Main Draco GLB** | `web_viewer/hakodate_1to1_draco.glb` (`target <= 3.0 MB`) |
| **Hero Tree GLB** | Reuse `web_viewer/snow_pine_hero.glb` (or generate snow-mantled cedar/spruce) |
| **JSON Data Files** | `web_viewer/hakodate_roads.json`, `web_viewer/hakodate_boats.json`, `web_viewer/hakodate_trees.json` |
| **WGS-84 Origin** | `LAT0 = 41.7628`, `LON0 = 140.7160` (Motomachi / Kanemori Waterfront center, looking NE across the glowing double-bay isthmus from Mt. Hakodate summit at `41.7590°N, 140.7039°E`) |
| **Airport / Code** | `iata: 'HKD'`, `code: 'HKD'`, `tzOffset: 9`, `tzLabel: 'UTC+9'` |
| **Accent Color** | `#fbbf24` (Warm million-dollar winter harbor gold) |
| **Music Player Pos** | `musicPos: 'bottom-left'` |

### `web_viewer/skyline_portal.js` Registration
```js
{
  id: 'hakodate',
  iata: 'HKD',
  code: 'HKD',
  route: '/hakodate',
  lat: 41.7590,
  lon: 140.7039,
  tzOffset: 9,
  tzLabel: 'UTC+9',
  available: true,
  accent: '#fbbf24',
  zh: { name: '北海道 · 函馆双海湾', sub: '百万美元冬日夜景 × 八幡坂 × 红砖圣诞树', tag: '已开放' },
  en: { name: 'Hokkaido · Hakodate Bay', sub: 'Million-Dollar Snow Night × Hachiman-zaka × Red Brick', tag: 'LIVE' },
}
```
Also register `/hakodate` in `server.js` and `/hakodate/ /hakodate 301` in `web_viewer/_redirects`.

---

## 2. Blender 5.3 Build Pipeline (`hokkaido_hakodate/build_hakodate.py`)

### 2.1 Real OSM Double-Bay Coastline, Terrain & City (`±3,200m` around origin)
- Fetch real OSM `natural=coastline`, `building`, `highway`, `railway=tram` (Hakodate Streetcar / 函馆市电!) around the **Hakodate tombolo isthmus** (`41.750°–41.805°N, 140.695°–140.765°E`).
- Sculpt authentic 3D terrain mesh (`HK_TerrainSnow`):
  - **Mount Hakodate (函馆山 334m)** rising steeply in the SW (`bx ≈ -950, by ≈ -420, bz = 334m`) with snow-blanketed pine forest ridges and the **Summit Observatory Deck** overlooking the city!
  - **Motomachi Slopes (元町坂道 — Hachiman-zaka / 基坂)** descending smoothly at ~8–10° from `z = 65m` straight down to the harbor waterline (`z = 0m`)!
  - **Double-Bay Hourglass Isthmus**: Hakodate Bay (`函馆港`, NW curve) and Tsugaru Strait / Omori Beach (`津轻海峡 / 大森滨`, SE curve) pinching the glowing city into its world-famous hourglass waist!

### 2.2 Museum-Grade Hero Landmarks (Batch by Semantic Material)
1. **Mount Hakodate Summit Observatory & Ropeway (`HK_SummitObs`, `HK_RopewayCable`, `HK_RopewayCar`)**:
   - Concrete-and-glass cantilevered observation deck at `334m` + illuminated twin aerial ropeway cabins gliding between Motomachi Base Station and the Summit!
2. **Hachiman-zaka Slope (`八幡坂`, `HK_HachimanRoad`, `HK_SlopeLamps`, `HK_SnowCurbs`)**:
   - Iconic straight winter cobblestone avenue lined with warm illuminated roadside birch/spruce trees, snow-piled curbs, historic Western-style Motomachi facades, aiming straight down at the docked **Mashu Maru Memorial Ship (`摩周丸`)** in Hakodate Port!
3. **Kanemori Red Brick Warehouses (`金森红砖仓库群`, `HK_RedBrick`, `HK_SnowRoof`, `HK_WarmWin`)**:
   - 7 historic Meiji-era crimson brick harborfront warehouses along the bay canal with thick sculpted snow roofs, overhanging icicles, warm amber window glow, and golden waterfront string lights.
4. **Hakodate Winter Floating Giant Christmas Tree (`函馆圣诞奇幻巨型浮海圣诞树`, `HK_XmasTree`, `HK_XmasLED`)**:
   - 20m tall illuminated evergreen tree floating on a barge right off Kanemori Red Brick Warehouses, wrapped in 150,000 twinkling gold/crimson/warm-white LEDs + glowing summit star (toggleable via `🎄 圣诞浮海树` festival button!).
5. **Goryokaku Tower (`五棱郭塔 107m`, distant NNE landmark)** + **Mashu Maru Ferry (`摩周丸`)** + **Hakodate Streetcar (`函馆市电`)** + **Tsugaru Strait Squid-Fishing Boats (`渔火`)**:
   - Sparkling warm-white fishing boat lights scattered across the dark Tsugaru Strait horizon!
6. **10,000+ Real OSM Isthmus Buildings (`HK_OSM_City`, `HK_OSM_SnowRoofs`)**:
   - Dense shimmering jewel-box city grid filling the double-bay hourglass with warm amber avenue ribbons (`HK_AvenueGlow`), crisp emerald/gold/warm-white window shaders (using **continuous wall tangent projection**), and snow-dusted roofs (`uSnowCover`).

---

## 3. Three.js Winter Shaders, Fireworks & Interactive Controls (`web_viewer/hakodate.html`)

### 3.1 Four Winter 24H Atmosphere Moods
1. `❄️ 冬日晴港` (`day` — Crisp snow-covered Mt. Hakodate, cobalt-blue double bays, distant snow mountains across the harbor)
2. `🌅 津轻落霞` (`sunset` — Deep rose-coral twilight behind Hakodate Port as the million-dollar city lights ignite!)
3. `🌌 蓝调双湾` (`blue` — **DEFAULT!** Signature Hakodate Magic Hour: deep indigo sky + sparkling turquoise bays + blazing golden hourglass city!)
4. `🌃 百万雪夜` (`night` — Pure velvet winter night view from 334m summit + dancing Tsugaru Strait squid-fishing lights + falling powder snow!)

### 3.2 Five Zero-Loss CSS Film Filters
- `原色 (Natural)` / `函馆蓝 (Hakodate Blue)` / `冬日胶片 (Winter Film)` / `暖港 (Warm Harbor)` / `粉雪 (Soft Snow)`

### 3.3 Winter Festival Toggles & Animated Elements
- **2,400 Instanced 3D Swirling Snowflakes** (camera-centered foreground + harbor-wide drifting snow).
- **Animated Mount Hakodate Ropeway Cabin** gliding continuously up and down the illuminated steel cable.
- **Animated Hakodate Harbor Boats & Sparkling Tsugaru Strait Fishing Lights (`渔火`)**.
- **Signature Festival Toggles**:
  1. `🎄 函馆圣诞浮海树 (Floating Xmas Tree)` — Default ON! Twinkling gold/red harbor Christmas tree + warm waterfront reflection.
  2. `🎆 冬日海上花火 (Winter Bay Fireworks)` — Optional toggle! Launches tasteful golden/sakura/ice-blue 3D starburst fireworks over Hakodate Port reflecting in the bay water!

### 3.4 Eight Curated Camera Presets & Strict Anti-Clipping Bounds
- Default `controls.minDistance = 35`, `controls.maxDistance = 1650` (relaxed to `2800` ONLY for `summit_million` and `topdown`).
- Clamp `camera.position.y >= 3.0`, keep camera strictly within the double-bay basin so mouse-wheel zooming never exposes empty outer skirt edges.
- Presets:
  1. `summit_million` — ✨ 函馆山 334m 百万美元双海湾夜景（**DEFAULT HERO!** Mirrors `hakodate_night.jpg`）
  2. `hachimanzaka` — ❄️ 八幡坂雪道直望大海与摩周丸（Iconic winter postcard slope!）
  3. `kanemori_xmas` — 🎄 金森红砖仓库 × 浮海巨型圣诞树
  4. `ropeway_view` — 🚠 函馆山空中缆车俯瞰雪城
  5. `harbor_day` — ⚓ 函馆港与元町远山全景（Mirrors `hakodate_hachimanzaka.jpg`）
  6. `motomachi_snow` — ⛪ 元町教会群与积雪街区
  7. `strait_boats` — 🚢 津轻海峡渔火与双湾低空航拍
  8. `topdown` — 🧭 OSM 1:1 双海湾沙颈顶视核验

### 3.5 3D Floating Landmarks (ZH / EN)
- `🏔️ 函馆山展望台 334m` / `🏔️ Mt. Hakodate Summit 334m`
- `✨ 双海湾百万夜景蜂腰` / `✨ Double-Bay Hourglass Isthmus`
- `❄️ 八幡坂 · 直通大海` / `❄️ Hachiman-zaka Slope`
- `🧱 金森红砖仓库` / `🧱 Kanemori Red Brick Warehouses`
- `🎄 浮海巨型圣诞树` / `🎄 Floating Harbor Xmas Tree`
- `🚢 摩周丸 · 函馆港` / `🚢 Mashu Maru · Hakodate Port`
- `🗼 五棱郭塔 107m` / `🗼 Goryokaku Tower 107m`
- `🌊 津轻海峡 · 渔火` / `🌊 Tsugaru Strait`

---

## 4. Mandatory Acceptance Gate

1. Start local server (`node server.js`) and run:
   ```bash
   python .agents/skills/skyline-city-builder/scripts/verify_city_chrome.py --slug hakodate --port 8765 --out ./qa_hakodate
   ```
2. Visually inspect all screenshots (`intro_zh`, `scene_zh`, `scene_en`, `max_zoomout`, `max_zoomin`) and confirm `ERRORS: 0 []` + zero UI overlap + crisp double-bay silhouette.
3. Deploy only after user approval:
   ```powershell
   powershell -ExecutionPolicy Bypass -File .agents/skills/skyline-city-builder/scripts/deploy_pages.ps1 -Slug hakodate
   ```
