# Three.js vendor subset

The runtime uses `web_viewer/vendor/three/build/three.module.js`. Keep the Three.js
`LICENSE` alongside it. `fast.html` and `tokyotower.html` remain supported entries.

The examples subset was traced from every project reference, recursively through
ES module imports, including lazy Otaru canal modules. It contains:

- OrbitControls, GLTFLoader, DRACOLoader, BufferGeometryUtils, RoundedBoxGeometry and Reflector.
- EffectComposer, RenderPass, UnrealBloomPass, OutputPass, ShaderPass, Pass and MaskPass.
- CopyShader, LuminosityHighPassShader and OutputShader.
- `libs/draco/gltf/draco_wasm_wrapper.js`, `draco_decoder.wasm` and the
  `draco_decoder.js` fallback, plus the Draco README and its license attribution.

`MaskPass` is an indirect EffectComposer dependency even though the app does not
instantiate it. DRACOLoader builds workers from runtime-loaded decoder libraries;
its JS fallback must remain even when Chrome normally selects WebAssembly.

The audit inspected all 21 local GLB/GLTF assets, including ignored avatars, and
checked external buffer/image URIs. Their extensions are supported by GLTFLoader
and the retained Draco decoder; none requires KTX2/Basis, Meshopt or an encoder.
Both WASM and forced-JS Draco decoding are covered by release verification.

This cleanup removed 311 unused example files (11,982,101 bytes); 20 files remain.
It does not change model source assets, geography data, brand animation source,
README media, the two-song playlist, or separately distributed audio/avatars.

When adding loaders or renderer features, trace their complete module graph and
runtime URLs before extending this subset. Do not restore the entire examples tree.
