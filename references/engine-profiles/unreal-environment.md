# Engine Profile — Unreal Engine 5 (Environment & Tech Art)

> **Owner Agent:** `agents/environment-tech-artist.md`  
> **Scope:** Concrete UE 5.4–5.8 project settings, CVars, `DefaultEngine.ini` snippets, and verification debug views for materials, atmosphere, water, foliage, Nanite, culling, and World Partition.

---

## 1. Materials, Shading Models & Texture Settings

- **Texture Import & Compression Rules:**
  - `Albedo / Base Color`: `sRGB = True`, `BC7` or `DXT1 (BC1)`.
  - `Normal Map`: `sRGB = False`, `BC5` (`TC_Normalmap`), toggle `Flip Green Channel = True` if DirectX/OpenGL handedness differs.
  - `Roughness / Metallic / AO / Height / Mask / Curvature`: `sRGB = False` (Linear), ideally channel-packed into one `ORM` (AO-Roughness-Metallic) texture using `Masks (no sRGB)`.
  - `Flow Map`: `TC_Normalmap` (Linear `-1..1`).
  - `PCG Biome Color Map`: `No Mips`, `sRGB = False`, `Tiling Method = Clamp`; use `VectorDisplacementmap` for Texture Data nodes.
- **Critical Shading Model Differences:**
  - `Subsurface` & `Pre-Integrated Skin`: **`Opacity = 0`** turns the effect **ON**.
  - `Subsurface Profile` (screen-space separable Gaussian, `<0.4 ms`, best skin): **`Opacity = 1`** turns the effect **ON (inverted!)**.
  - `Single Layer Water`: Far cheaper than standard `Translucent`; `IOR = 1.333` (shader air/water ratio `0.75`).
  - `Thin Translucent`: Physically tinted dual-sided glass/refraction.
- **UE 5.5–5.7 Modern Material Tools:**
  - **Single-Sample Dithered Triplanar (UE 5.7):** Single-fetch triplanar projection (`World` / `Local` / `Periodic` / `Pre-Skinned` spaces) replacing costly 3-sample triplanar.
  - **Virtual Texture Mesh Painting (UE 5.5–5.7):** High-resolution surface painting even on 4-vertex low-poly planes.
- **Debug Views:** `Lit → Optimization Viewmodes → Shader Complexity`, `Buffer Visualization → BaseColor / Roughness / WorldNormal`, `Required Texture Resolution`.

---

## 2. Atmosphere, Fog, Clouds & Dynamic Weather

- **Sky Atmosphere + Exponential Height Fog (Mandatory Rule):**
  - `Project Settings → Rendering → Support Sky Atmosphere Affecting Height Fog = True`.
  - `ExponentialHeightFog`: **`Fog Inscattering Color = (0, 0, 0)` (BLACK)** and **`Directional Inscattering Color = (0, 0, 0)` (BLACK)** — additive blending ruins night skies if left blue!
  - Overcast calibration baseline: `Directional Light = 30,000 lux`, `SkyLight = 512`, `Atmosphere Height = 120–180`, `Multi-Scattering = 1.5–2.0`, `Mie Scattering Scale = 2–4`, `Mie Exponential Distribution = 2.4–3.5`, `Sample Count Max = 64` (blue noise dithering clears dark sky banding; disable `Fast Sky LUT` / `Fast Aerial Perspective` for ground-to-space transitions).
- **Volumetric (Froxel) Fog & Cloud CVars:**
  ```ini
  [/Script/Engine.RendererSettings]
  r.VolumetricFog.GridPixelSize=8
  ```
  - `r.VolumetricFog.GridPixelSize`: Default `8` (sharper/heavier = lower, 60 FPS/console boost = `12` or `16`).
  - `VolumetricCloud`: `Tracing Max Distance Mode = Distance from Point of View` to fix harsh horizon seams.
  - `DirectionalLight`: `Cast Cloud Shadows = True` for drifting cloud shadows.
- **Dynamic Rain & Wetness:**
  - Niagara `NS_Rain` attached `~400` units above player; kill roof-blocked drops via `World Static`/`Visibility` collision + persistent ID splash spawning.
  - `MPC_Weather` (`RainWetness`) + delayed separate puddle timeline (`MF_Weather`: porous BaseColor `×0.5–0.75`, Roughness `0.05–0.4`, water film `Specular ~0.3`).

---

## 3. Water, Foliage & RVT (Runtime Virtual Texturing)

- **Interactive Water (`BP_FluidSim01`):** `Ripple Solver` or `<10 cm Shallow Water`; keep simulation box compact with `Follow Player`, bind dynamic force components to foot/calf/pelvis sockets (`VInterpTo`).
- **Wind & Grass Interaction:** Global `MPC_Wind` + `MPC_PlayerPosition` (`Radius ~100`, `Z offset -50`, `bend strength 50`). **Disable 6-particle spring trail on `LOD1+` via static switch**.
- **PCG Biomes (UE 5.4–5.7):** Set `Orient Upwards ~0.8` for trees/cacti on slopes, `0` for rocks.
- **RVT Rules:**
  - Configure two RVT sets: (1) `BaseColor / Specular / Roughness / Normal`, (2) `World Height`.
  - **Restrictions:** Never use for per-frame changing footprints; `Panner`, `Camera Distance`, and `POM` do not work inside RVT.
  - Transform normals `Tangent → World` when writing and `World → Tangent` when reading; use `Vertex Interpolator` to cut pixel shader cost.
- **UE 5.8 Mesh Terrain (Experimental):** Non-destructive modifier stack (`Brush`, `Remesh`, `Tessellate`, `Boolean`, `Noise`) for 3D caves/overhangs.

---

## 4. Geometry, Nanite, Culling & World Partition

- **Nanite & Tessellation:**
  - **Weighted Normals are mandatory** when `Nanite Tessellation / Displacement` is enabled to prevent hard corner tears.
  - Separate **glass and translucent surfaces** into Non-Nanite meshes.
  - Debug: `Lit → Nanite Visualization → Overview / Triangles / Clusters / Overdraw`.
- **ISM vs HISM:** Prefer **`ISM + Nanite`** on UE 5.4+ Nanite projects (`Per-Instance Custom Data` for variation). Use `HISM` only for legacy Non-Nanite distant foliage or low-end hardware.
- **Culling:**
  - `Cull Distance Volume` affects **`Static` mobility** meshes only.
  - 2-pass HZB (Hi-Z) Occlusion is enabled by default; audit efficiency via `stat initviews`.
- **World Partition & Landscape (`scripts/landscape_streaming_calc.py`):**
  - 4×4 km recommended layout: `63×63 quads`, `2×2 sections/component`, `32×32 components` (`1024`), Partition Grid Size `2` components/proxy.
  - `One File Per Actor (OFPA)` + `Data Layers` (`Unloaded → Loaded → Activated`) + `Packed Level Actor (PLA)` to slash draw calls.
  - `HLOD`: `Instancing` for trees/rocks, `Merged`/`Simplified`/`Approximate (voxel)` for distant buildings; keep HLOD collision **OFF**.
  - `PCG Splines (UE 5.7)`: `Get Spline Data` → `Spline Sampler` → `Projection` → `Difference (Binary)` to carve roads cleanly through forests.
