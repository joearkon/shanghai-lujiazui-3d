# AGENTS.md — Wander Plan Multi-City Platform Instructions

This repository hosts the **Wander Plan** 1:1 WGS-84 multi-city WebGL experience (Shanghai Lujiazui `/`, Tokyo Tower Minato `/tokyo`, Otaru /otaru, and future global cities).

## Mandatory Skill for Adding or Upgrading Cities
Before creating or modifying any 3D city scene, Blender build script, portal route, or deployment bundle, **always load and follow**:

- [`.agents/skills/skyline-city-builder/SKILL.md`](./.agents/skills/skyline-city-builder/SKILL.md)

### Key Non-Negotiable Rules
1. **Unified Studio UI & Typography**: Follow [`.agents/skills/skyline-city-builder/references/ui_design_system.md`](./.agents/skills/skyline-city-builder/references/ui_design_system.md) (`Noto Serif SC` + `Noto Sans SC`, obsidian frosted-glass panels, editorial split Intro, compact left/right consoles, `H` clean-UI mode, floating pill landmark badges) so every city shares the exact same visual quality as Shanghai & Tokyo.
2. **Shared Portal & Audio**: Every city must integrate [`web_viewer/skyline_portal.js`](./web_viewer/skyline_portal.js) (3D Earth Great-Circle flight, right-side Intro World Destinations panel, full ZH/EN switch, and unified `CATHY (萨克斯纯享版)` music player — do NOT add other BGM tracks).
2. **Direct HTML Routes**: Serve every city via `web_viewer/<slug>.html` (and map `/<slug>` in `server.js`) so Cloudflare Pages returns direct `HTTP 200 OK` with zero `308` redirects stripping query params.
3. **Zero Tone-Mapping Breakage**: Never append a raw `ShaderPass` after `UnrealBloomPass` without `OutputPass`; implement film filters via zero-loss CSS on `#canvas-wrap` + soft screen overlay.
4. **Anti-Clipping Camera Bounds**: Always enforce strict `minDistance`, `maxDistance`, horizontal radius, and ground clamps so mouse-wheel zooming never exposes outer map edges.
5. **Visual QA Gate**: Run `.agents/skills/skyline-city-builder/scripts/verify_city_chrome.py --slug <slug>` and visually inspect all screenshots with `ERRORS: 0 []` before finishing.
6. **Do NOT deploy to Cloudflare Pages** unless the user explicitly asks to publish online.
