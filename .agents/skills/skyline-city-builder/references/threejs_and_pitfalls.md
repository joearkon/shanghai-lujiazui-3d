# Three.js Rendering, Lighting Shaders & Hard-Won Pitfalls

Every rule below comes directly from real bugs encountered and fixed during Shanghai Lujiazui & Tokyo Tower production. **Follow these strictly.**

---

## 1. Critical Pitfalls (NEVER REPEAT!)

1. **NEVER append a raw `ShaderPass` after `UnrealBloomPass` without `OutputPass` (Three.js r169)**:
   - Doing so bypasses `ACESFilmicToneMapping` and linear-to-sRGB encoding, crushing twilight midtones and wiping out night lights into pitch black.
   - **Correct pattern for Film Filters**: Apply zero-loss CSS `filter` (`brightness`, `contrast`, `saturate`, `hue-rotate`) on `#canvas-wrap` combined with a `mix-blend-mode: screen` gradient tint `<div>` above the canvas. Zero shader cost, zero tone-mapping breakage!
2. **NEVER project procedural building windows using raw `vWorldPos.x + vWorldPos.z`**:
   - On 45°-rotated or chamfered walls, `abs(n.x) > abs(n.z)` switches discontinuously across faces and causes severe window flickering!
   - **Correct pattern (Continuous Wall Tangent Projection)**:
     ```glsl
     vec2 hNrm = normalize(vWorldNormal.xz + vec2(1e-5, 0.0));
     float uCoord = dot(vWorldPos.xz, vec2(-hNrm.y, hNrm.x));
     ```
3. **NEVER show the setting sun disc during `blue` or `night` TOD**:
   - Force `baseSunGlow = 0.0` and `baseGodRayOp = 0.0` in `blue` and `night` modes so no ghostly sun appears in night skies.
4. **NEVER leave `controls.maxDistance` unconstrained (e.g. `4200m`)**:
   - Users scrolling the mouse wheel out will pull past the real 1:1 OSM city perimeter and expose empty flat ground skirts (`穿帮`).
   - **Correct pattern**:
     - Lock `controls.maxDistance` tightly to the dense OSM core (e.g., `650–1450m`, relaxed only for explicit wide panorama presets).
     - Lock `controls.minDistance` (`>= 25–65m`) so users cannot clip inside buildings or foliage cards.
     - Clamp `controls.target` XZ/Y and `camera.position.y >= 2.5` (and `<= maxCamY`) every frame in `animate()`.
5. **NEVER create blurry giant orange PointLights or radial halos behind landmarks**:
   - Large warm PointLights wash out nearby buildings into mud. Use shader-driven emissive floodlight gradients (`onBeforeCompile`) + crisp `UnrealBloomPass` (`threshold: 0.80–0.86`, `strength: 0.20–0.38`) instead.
6. **NEVER deploy Cloudflare Pages with `_redirects` rewriting `/<slug> /<slug>tower.html 200`**:
   - Cloudflare Pages Pretty URLs normalize `.html` targets with a `308 Permanent Redirect`, which changes the URL and risks losing cross-city query params (`?from=...&tod=...&lang=...`).
   - **Correct pattern**: Write the file directly as `web_viewer/<slug>.html` so `/<slug>` serves **direct HTTP 200 OK** with zero redirects!

---

## 2. Recommended WebGL Setup & Performance Budget

```js
const renderer = new THREE.WebGLRenderer({
  antialias: true,
  powerPreference: 'high-performance',
  logarithmicDepthBuffer: true, // Eliminates water/canal/distant mountain Z-fighting!
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.06;
```

- **Particles (Snow / Sakura / Fireworks)**: Use `THREE.InstancedMesh` (1 draw call for 1,500–2,500 falling snowflakes or petals). Include BOTH:
  - A camera-centered wrapping volume (e.g. `90×60×90m` around `camera.position`) so snowfall/petals feel lush in EVERY camera angle, AND
  - Landmark-anchored localized emitters (e.g., snow drifting off eaves / canal mist / lantern embers).
- **Water / Canal Mirror Reflections**:
  - For narrow tranquil canals (like Otaru Canal), use an animated normal-rippled custom water shader combining Fresnel sky gradient + warm amber & ice-blue elongated vertical lamp reflection streaks (`pow(max(0.0, ...), ...)` aligned with real gas lamp world XZ coordinates!) — runs at 60 FPS with zero extra reflection render passes!
- **Snow Accumulation Shader (`onBeforeCompile`)**:
  - Blend crisp sparkling white-blue snow onto upward-facing surfaces (`smoothstep(0.45, 0.78, vWorldNormal.y)`) modulated by a live `uSnowCover` uniform (`0.0–1.0`) so users can even adjust snow depth in the right-side console!
- **Japanese 35mm Analog Winter Film Look (Fujifilm Pro 400H / Classic Chrome)**:
  - Keep snow shadows cool periwinkle-blue (`hemiLight.groundColor = 0x6f8eb5`, `hemiLight.color = 0xa8ccf0`), NEVER muddy grey!
  - Add a subtle zero-cost fullscreen 35mm analog film grain `<div>` (`mix-blend-mode: overlay; opacity: 0.06; pointer-events: none;`) backed by a 128×128 procedural monochrome grain data-URL canvas + soft radial film vignette + slider in the right console (`🎞️ 胶片颗粒 / Film Grain`) — gives authentic analog photographic texture without breaking ACES tone mapping!
