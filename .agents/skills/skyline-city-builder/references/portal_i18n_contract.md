# Skyline Portal, 3D Earth Flight, Audio & Bilingual Integration Contract

All cities in this repository share `web_viewer/skyline_portal.js`. Follow this exact contract when adding a new city `<slug>`.

---

## 1. Register City in `web_viewer/skyline_portal.js`

Add (or flip `available: true` on) an entry in `CITIES`:

```js
{
  id: 'otaru',          // Unique lowercase ID
  iata: 'CTS',          // Nearest airport IATA code (New Chitose / Sapporo-Otaru)
  code: 'OTR',          // 3-letter capsule display code
  route: '/otaru',      // Direct Cloudflare Pages route (requires web_viewer/otaru.html!)
  lat: 43.1977,         // Exact WGS-84 latitude (used for 3D Earth Great-Circle arc!)
  lon: 141.0018,        // Exact WGS-84 longitude
  tzOffset: 9,          // UTC offset hours (JST = +9)
  tzLabel: 'UTC+9',
  available: true,
  accent: '#7dd3fc',    // Ice-blue winter accent color
  zh: { name: '北海道 · 小樽运河', sub: '雪灯之路 × 63 盏煤气灯 × 天狗山雪夜', tag: '已开放' },
  en: { name: 'Hokkaido · Otaru Canal', sub: 'Snow Light Path × Gas Lamps × Mt. Tengu', tag: 'LIVE' },
}
```

### Multi-City Switching Support (When `liveCities.length >= 3`)
- Update `worldCount` dynamically from `CITIES.filter(c => c.available).length` (e.g., `3 城已通航` / `3 CITIES LIVE`) instead of hardcoding `2`.
- In the top-bar Hover Boarding Pass (`#sp-boarding-pass`), when there are 2+ other live destinations, render destination selector pills at the top of the boarding pass so users can fly directly from ANY city to ANY other live city (e.g., `Shanghai ↔ Tokyo ↔ Hokkaido Otaru`) with accurate 3D Earth Great-Circle routing!
- Bump `?v=N` on `<script src="./skyline_portal.js?v=N"></script>` across all city HTML files whenever `skyline_portal.js` changes.

---

## 2. Mount Portal in `web_viewer/<slug>.html`

1. Include `<script src="./skyline_portal.js?v=5"></script>` in `<head>`.
2. **Intro Screen (`#intro`)**: Use the editorial left-aligned split layout (`padding-right: clamp(380px, 32vw, 460px)`) so the right-side **World 3D Destinations Panel** sits cleanly with zero overlap.
3. **Top Bar (`.hud-top`)**: Flex row (`justify-content: space-between`) with `.brand-card` on the left, `SkylinePortal` dock inserted before `.top-actions` in the middle, and compact action pills (`Lighting`, `Labels`, `Hide UI`) on the right.
4. **Unified Music Player (`CATHY (萨克斯纯享版)`)**:
   - **DO NOT** create any `<audio>` tag or add other BGM MP3s!
   - Pass `musicPos: 'bottom-left'` or `'bottom-right'` (whichever bottom corner is empty of panels) to `SkylinePortal.init(...)`.
   - Call `skylinePortal.music.play(true)` when the user clicks the Intro Start button, and bind `KeyM` to `skylinePortal.music.toggle()`.
5. **Inbound Arrival (`portal.arrivalParams`)**:
   - When `portal.arrivalParams` is truthy (`?from=shanghai` or `?from=tokyo`):
     - Hide `#intro` immediately.
     - Map inbound `tod` (`day`, `summer`, `sunset`, `blue`, `night`) to the city's closest matching TOD preset.
     - Start the camera slightly higher/wider and animate a smooth aerial swoop-in into the target camera preset.

---

## 3. Full ZH / EN Bilingual Contract

- Read initial language via `window.SkylinePortal.getStoredLang()`.
- Pass `onLangChange: apply<City>Lang` to `SkylinePortal.init(...)`.
- `apply<City>Lang(lang)` MUST translate:
  - `document.title` & loader message
  - Intro title, subtitle, CTA button, footer
  - Top bar brand heading & all action pills
  - Every left-panel section header, camera `<select>` option, quick chip, TOD/filter/season button & status readout
  - Every right-panel slider label, toggle button, `On/Off` status, reset button
  - Bottom hint bar
  - **Every 3D floating landmark badge** (`name` / `nameEn`)

---

## 4. Local Dev Server Route (`server.js`)

Add the new route mapping inside `server.js`:
```js
else if (urlPath === '/<slug>' || urlPath === '/<slug>/') rel = '<slug>.html';
```
And add `/<slug>/ /<slug> 301` to `web_viewer/_redirects`.
