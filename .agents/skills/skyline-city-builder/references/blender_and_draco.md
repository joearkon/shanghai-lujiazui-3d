# Blender 5.3 Headless Modeling & Draco Export Standards

Reference implementations in this repo:
- `tokyo_tower/build_tokyo_tower.py` (1:1 Minato-ku + museum-grade Zojo-ji Temple + Draco export)
- `tokyo_tower/build_sakura_tree.py` (Standalone botanical GLB with spherical transferred normals)

---

## 1. Coordinate Convention (Strict 1:1 WGS-84)

- Define origin `(LAT0, LON0)` at the primary hero landmark.
- Convert any OSM `(lat, lon)` to local Blender meters `(bx, by)`:
  - `bx = (lon - LON0) * 111320.0 * math.cos(math.radians(LAT0))` (East = `+X`)
  - `by = (lat - LAT0) * 110540.0` (North = `+Y`)
  - `bz = elevation_meters` (Up = `+Z`)
- Three.js glTF loader maps Blender `(bx, by, bz)` automatically to Three.js `(x = bx, y = bz, z = -by)`. Keep all JSON coordinates (`roads`, `trees`, `boats`, `lamps`) in Three.js `(x, y, z)` or document clearly.

## 2. Blender 5.3 Headless Command & Mesh Batching

- Headless invocation on this workstation:
  ```powershell
  & "D:\Program Files\blender\blender.exe" --background --python "<script.py>"
  ```
- **Always batch geometry by material using `bmesh`** (1 object per semantic material group, e.g., `OT_StoneWarehouse`, `OT_SnowRoof`, `OT_CanalWater`, `OT_WarmWindow`, `OT_GasLampBrass`, `OT_OSM_City`). Keeping total draw calls `< 45` guarantees 60 FPS even on integrated GPUs and mobile.
- **Avoid Z-fighting**: Keep road ribbons `z = +0.18m`, sidewalks `z = +0.28m`, water surface `z = -1.2m` (with dark canal bed at `z = -3.0m`), snowbanks cleanly offset `+0.05m` above base stone walls.

## 3. Museum-Grade Hero Architecture Rules

- Never leave hero buildings as flat textured cubes. Include:
  - Distinct stone/brick plinths, pilasters, cornice ledges, window recesses with mullions, pitched gables/roof overhangs, chimneys, snow eaves, hanging icicles, railings, and bridge balusters.
- **Clean City Rooftops**: Never scatter bright white procedural rooftop caps across mid-rise OSM buildings (creates ugly "white polka-dot" noise at night). Keep non-hero rooftops matte and clean; only add dark subtle rooftop structures on major complexes within ~350m of the hero core.
- **No Floating Street Signs**: Attach signage strictly to real building facades or rooftop steel leg frames.

## 4. Botanical Trees & Seasonal Foliage (Zero Low-Poly Balls)

- **NEVER use faceted icosahedron/uv-sphere blobs** for hero trees (conifers, sakura, birch).
- Build standalone lightweight hero GLBs (`<= 60 KB` each) using `bmesh`:
  - Tapered trunk + flared roots + primary/secondary/tertiary branches (`< 1,200` tris total).
  - Layered slightly curved alpha-cutout branch/foliage/snow-bough cards (`120–240` cards).
  - **AAA Spherical Normal Transfer**: Set every foliage card's vertex normals to point radially outward from the crown center so lighting wraps softly without dark flat-card creases.
  - **Chroma De-Spill + Mipmap Color Bleed**: When creating RGBA cutout textures (`*_alpha.png`), clamp fringe color spill and dilate RGB colors 4px into transparent pixels so distant mipmaps never develop ugly dark/green halos.

## 5. Draco 14-Bit glTF Export

```python
bpy.ops.export_scene.gltf(
    filepath=out_glb,
    export_format='GLB',
    export_draco_mesh_compression_enable=True,
    export_draco_mesh_compression_level=6,
    export_draco_position_quantization=14,
    export_draco_normal_quantization=10,
    export_draco_texcoord_quantization=12,
    export_materials='EXPORT',
    export_normals=True,
)
```
- **Size Budget**: Main city Draco GLB target `1.2 – 3.5 MB`. Hard Cloudflare Pages per-file ceiling is `25 MiB` (keep every deployed asset strictly `< 24 MB`).
