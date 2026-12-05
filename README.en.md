# Wander Plan · 漫游计划

[简体中文](README.md) · **English** ｜ [Explore online](https://shanghai.kunkun1023.xyz/?lang=en)

[![Wander Plan · A rotating globe and an orbiting gold star](docs/media/wander_globe.gif)](https://shanghai.kunkun1023.xyz/?lang=en)

Visit the 118th floor of Shanghai Tower, walk beneath the cherry blossoms at Zōjō-ji in Tokyo, or cruise Otaru Canal on a snowy night. Choose a city, adjust the light and lens, and save a postcard.

## Why Wander Plan

So many places we dream of visiting stay just out of reach—separated by time, distance, seasons, or reality itself: Tokyo Tower framed by April cherry blossoms, a quiet snowy slope in Hokkaido straight out of *Love Letter*, midnight lights from 546 meters above the Huangpu River, or iconic worlds that exist only in **anime, film, and novels**.

With the help of AI, things that once felt impossible to build alone have suddenly become possible. **Wander Plan** began with a simple wish: **to let anyone step out and explore remarkable places right from a browser—without leaving home.**

- **Built for strolling and photography, not just viewing models**: Every destination is crafted around signature camera angles, seasonal light, film color grades, and ambient music. Features vary by city. In Shanghai, walk around the observation deck and adjust the weather. In Otaru, ride the ropeway or a canal boat, adjust the focal length and save a postcard.
- **From real-world landmarks to anime & literary worlds**: Scenes are built with Three.js, WebGL, and Blender 5.3 using WGS 84 coordinates for terrain and streets, with a target scale of 1:1 (with artistic touches for details, crowds, and schedules). Alongside real cities, the long-term vision is to bring beloved **anime pilgrimage spots** and **fictional worlds from novels** into interactive 3D.

Not many people may ever stumble across it, yet I'll do my best to keep updating this plan—**focusing first on Shanghai and more cities across Japan** before gradually expanding to other parts of the world and beloved anime or literary settings. I hope whoever finds it enjoys the journey—and **if you've ever been to one of these places in person, may a familiar street corner, a glowing lamp, or a quiet snowfall bring a knowing smile to your face.**

<p align="center">
  <img src="./docs/media/wander_plan_intro.gif" alt="City selection and live previews" width="100%" />
</p>

## 📸 Gallery

<table>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/media/shanghai_skyline.jpg" alt="Lujiazui, Shanghai · The three towers and the 546 m observation deck" width="100%" /><br />
      <sub>Lujiazui, Shanghai · The three towers and the 546 m observation deck</sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/media/tokyo_sakura_tower.jpg" alt="Tokyo Tower · Sunset over Zōjō-ji in cherry blossom season" width="100%" /><br />
      <sub>Tokyo Tower · Sunset over Zōjō-ji in cherry blossom season</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/media/otaru_snow_canal.jpg" alt="Otaru Canal · Blue hour at Asakusabashi and the stone warehouses" width="100%" /><br />
      <sub>Otaru Canal · Blue hour at Asakusabashi and the stone warehouses</sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/media/otaru_ropeway.jpg" alt="Mt. Tengu · View of Otaru Bay from the ropeway" width="100%" /><br />
      <sub>Mt. Tengu · View of Otaru Bay from the ropeway</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/media/otaru_funamizaka.jpg" alt="Funamizaka · A telephoto view down the hill to the harbor" width="100%" /><br />
      <sub>Funamizaka · A telephoto view down the hill to the harbor</sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/media/earth_flight.jpg" alt="Intercity flight · A great-circle route over the night globe" width="100%" /><br />
      <sub>Intercity flight · A great-circle route over the night globe</sub>
    </td>
  </tr>
</table>

## Explore online

| City | Where to start |
| --- | --- |
| [Shanghai](https://shanghai.kunkun1023.xyz/?lang=en) | The Lujiazui towers and the multiplayer deck at 546 m |
| [Tokyo](https://shanghai.kunkun1023.xyz/tokyo?lang=en) | Tokyo Tower, Zōjō-ji, April blossoms and views of Mt. Fuji |
| [Otaru, Hokkaido](https://shanghai.kunkun1023.xyz/otaru?lang=en) | Asakusabashi, Funamizaka, Mt. Tengu Ropeway and JR Otaru Station |

## Exploring and taking photos

### Framing a shot on your phone

Tap the city in the top left to change cities. Toggle landmarks or switch language in the top right. Tools sit along the bottom in portrait and on the right in landscape. Tap the active tool again or swipe the panel header to close it. In Otaru, **Lens** always opens at the bottom. Set the focal length and blur, choose **Pick** to focus by tapping the scene, then **Save** a postcard. Time of day, film palettes and canal lights are under **Light**.

### City selection, flights and music

- Hover over a city card for a full-screen preview and the local time. Filter by country or region, then click to depart. The boarding pass at the top also links to popular viewpoints. The choices come from the `CITIES` registry.
- When you change cities, the aircraft follows a great-circle route over a night globe. The display shows distance, altitude, coordinates and time zones. The time-of-day setting and language carry over on arrival. Switch between Chinese and English at any time.
- The live player plays Jellyrose and Ethereasonic’s *CATHY* followed by Kahoru Kohiruimaki’s *City Hunter 〜愛よ消えないで〜*. **Next** switches tracks. **Order** stops after both songs. Playlist loop, repeat and one-time playback are also available. Under **© Info**, you can substitute a local file and optionally save it in the browser. `web_viewer/audio/city_hunter.mp3` is deployed separately from Git.

### Otaru, Hokkaido

- Look across the canal from Asakusabashi for stone warehouses and reflections of gas lamps. Follow the promenade to Chūō Bridge, or switch between chase and onboard cruise views. The snow candles and blue lights have separate controls. Nearby Ironai and Sakaimachi include Denuki Kōji.
- The default view looks down Funamizaka. Frame the harbor with a long lens on Funamizaka, ride the red and white Mt. Tengu ropeway over the ski runs, or watch passengers board and leave a train at JR Otaru Station.
- Combine four winter light settings, from sunny snow to night, with five film palettes. Adjust focal length, focus, blur, wind, snowfall, snow cover, grain, lamp warmth, reflections, mist, bloom and ISO.

### Minato, Tokyo

- About 14,500 buildings and 5,700 OSM streets surround the 332.9 m Tokyo Tower. Look for Azabudai Hills, Roppongi Hills, Toranomon Hills, Rainbow Bridge and Mt. Fuji.
- Zōjō-ji features the Sangedatsumon gate, main hall, tiled roofs, timber brackets, wind bells and stone approach. April mode adds falling Yoshino cherry petals and pink tower lighting.
- Choose from five times of day, five filters and three tower lighting schemes. Adjust sunbeams, bloom, clouds around the tower and mist around Mt. Fuji.

### Lujiazui, Shanghai

- About 7,300 buildings include Shanghai Tower, the World Financial Center, Jin Mao Tower and the Oriental Pearl Tower. Traffic moves along the Bund and boats cruise the Huangpu River.
- Five light shows complement local time, Open-Meteo weather and layered clouds. By default, the skyline dims from midnight until 5:30 a.m.
- The 118th-floor deck features 19 visitors, a café, a wishing tree, a post office and telescopes. A helicopter view is also available. Use `WASD` to move, `R` to run and `V` to switch between first and third person. Cloudflare Workers and Durable Objects synchronize visitors at 15 Hz and support chat.
- The password-protected `/console` controls shared weather, time, cloud cover, overnight lighting and broadcasts.

## Roadmap

> Near-term updates will focus on **Shanghai** and **more cities in Japan**, before gradually expanding worldwide and into anime/literary worlds.

- [ ] **Hakodate, Japan**: Mt. Hakodate night view, Hachimanzaka and the Kanemori Red Brick Warehouses (blueprint included)
- [ ] **More districts & seasonal polish in Shanghai and Japan**: richer landmarks, viewpoints, and seasonal light
- [ ] Victoria Harbour and Victoria Peak, Hong Kong
- [ ] Manhattan and the Hudson River, New York
- [ ] Iconic anime pilgrimage spots and literary/fictional worlds
- [ ] On-demand models and lighter textures for mobile devices

## Build the Next Destination with Our Agent Skill

To make it easy to add new real-world cities, anime landmarks, or fictional worlds with consistent visual quality, this repository ships a reusable **Agent Skill**: [`.agents/skills/skyline-city-builder/`](.agents/skills/skyline-city-builder/SKILL.md).

| Module | Path | Purpose |
| --- | --- | --- |
| Core Workflow | [SKILL.md](.agents/skills/skyline-city-builder/SKILL.md) | End-to-end playbook from concept and 3D build to portal integration and QA |
| Modeling & Draco | [blender_and_draco.md](.agents/skills/skyline-city-builder/references/blender_and_draco.md) | OSM/DEM ingestion, Blender 5.3 procedural modeling, and 14-bit Draco export |
| Rendering & Pitfalls | [threejs_and_pitfalls.md](.agents/skills/skyline-city-builder/references/threejs_and_pitfalls.md) | Three.js lighting, film filters, water reflections, camera bounds, and performance |
| UI & Portal Contract | [ui_design_system.md](.agents/skills/skyline-city-builder/references/ui_design_system.md) · [portal_i18n_contract.md](.agents/skills/skyline-city-builder/references/portal_i18n_contract.md) | Frosted-glass UI tokens, `CITIES` registry, 3D globe flight hook, and ZH/EN i18n |
| Blueprints & QA | [`blueprints/`](.agents/skills/skyline-city-builder/blueprints/) · [`scripts/`](.agents/skills/skyline-city-builder/scripts/) | Otaru & Hakodate shot blueprints/refs, headless Chrome QA, and Pages deploy scripts |

> Hokkaido Otaru was built directly from this skill and blueprint. Point any Agent-Skill-compatible coding assistant at this repo with a city, anime scene, or novel setting you love to build the next stop on Wander Plan.

## Local preview

```bash
git clone https://github.com/joearkon/wander-plan.git
cd wander-plan
node server.js
```

Open in a WebGL 2 browser [Shanghai](http://localhost:8765/) · [Tokyo](http://localhost:8765/tokyo) · [Otaru](http://localhost:8765/otaru)

The server uses only built-in Node.js modules. Set the `DIRECTOR_KEY` environment variable before sharing a local server. Some Shanghai deck avatars are stored separately in `web_viewer/avatars/` and are excluded from Git.

## Repository layout

```text
├── docs/brand/                     # Remotion globe animation
├── web_viewer/                     # Static site for Cloudflare Pages
│   ├── index.html                  # Shanghai entry point and multiplayer deck
│   ├── fast.html                   # Shanghai alias
│   ├── tokyo.html                  # Tokyo entry point
│   ├── tokyotower.html             # Tokyo alias
│   ├── otaru.html                  # Otaru entry point
│   ├── otaru.css / otaru*.js       # Otaru controls and scene modules
│   ├── skyline_portal.js           # City picker, intercity flights, languages and player
│   ├── _redirects                  # Pages routing rules
│   ├── console.html                # Shanghai director console
│   ├── credits.html                # Asset credits
│   ├── lujiazui_1to1_draco.glb     # Lujiazui city model
│   ├── tokyotower_1to1_draco.glb   # Minato city model
│   ├── otaru_1to1_draco.glb        # Otaru city model
│   ├── sakura_tree_hero.glb        # Yoshino cherry tree
│   ├── green_tree_hero.glb         # Evergreen broadleaf tree
│   ├── snow_pine_hero.glb          # Snow-covered pine
│   ├── tex/                        # Building textures and city previews
│   └── audio/                      # CATHY and ambient sound effects
├── tokyo_tower/                    # Blender scripts for Tokyo and trees
├── hokkaido_otaru/                 # Otaru elevation, OSM and Blender build scripts
├── .agents/skills/skyline-city-builder/ # City build instructions and templates
├── cf_worker/                      # Multiplayer Worker and Durable Object
├── server.js                       # Local HTTP and WebSocket server
└── *.py                            # Shanghai modeling scripts, OSM and Draco export
```

## Render the globe

Install SimSun or Noto Serif CJK SC, then run the following from the repository root. The output is `docs/brand/wander_globe.gif`.

```bash
cd docs/brand
npm ci
npm run render
```

## Cloudflare

Deploy from the repository root. The Pages project retains its original name. Include the avatar models and keep private files and uncompressed models over 25 MiB out of the deployment directory. Deploy the Worker only when the multiplayer service changes.

```bash
npx wrangler pages deploy web_viewer --project-name=shanghai-lujiazui-3d --branch=main

cd cf_worker
npx wrangler secret put DIRECTOR_KEY
npx wrangler deploy
```

## Sources and licenses

- **Source code**: Original code, modeling scripts, Agent Skill, and documentation in this repository are released under the [MIT License](LICENSE).
- **Third-party data and assets**: Map data, terrain data, and third-party 3D assets remain subject to their respective licenses (such as OpenStreetMap ODbL 1.0, GSI Japan, and Microsoft Rocketbox). See [asset and technology credits](web_viewer/credits.html) for details. The globe uses [Natural Earth](https://www.naturalearthdata.com/) coastlines from [World Atlas](https://github.com/topojson/world-atlas).
- **Music and tribute scenes**: The background music listed below is **excluded from the MIT License** and may not be extracted, redistributed, or used commercially. Any future scenes inspired by anime, films, or novels are unofficial, non-commercial fan tributes; all copyrights remain with their respective creators and rights holders.

**CATHY · City Hunter 〜愛よ消えないで〜**

The site owner purchased a legitimate copy of this track for personal use. It is used solely as background music in Wander Plan. All copyrights belong to the original creators and rights holders. If you are a rights holder and object to this use, please contact us via [GitHub](https://github.com/joearkon/wander-plan/issues) for immediate removal.
