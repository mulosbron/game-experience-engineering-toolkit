# Engine Profile — Unreal Engine 5 (LookDev & Lighting)

> **Owner Agent:** `agents/lookdev-lighting-director.md`  
> **Scope:** Concrete UE 5.4–5.8 project settings, CVars, `DefaultEngine.ini` snippets, and verification debug views for lighting, shadows, reflections, RT, post-processing, and AA/upscaling.

---

## 1. Lighting & Global Illumination (Lumen / MegaLights / PBL)

- **Project Settings (`Project Settings → Rendering`):**
  - `Dynamic Global Illumination Method`: `Lumen` (fully dynamic 3D) or `None` (Baked Lightmass / 2D / VR Forward).
  - `Allow Static Lighting`: **`False`** in fully dynamic Lumen scenes (activates Material AO and eliminates static lightmap memory overhead).
  - `Extend default luminance range in Auto Exposure settings`: **`True`** (required for physical Lux/Lumens + EV100 calibration).
  - `MegaLights` (UE 5.5+, SM6 / DX12 / Vulkan): Enable for dense dynamic local lights; set **`Allow MegaLights = False` on bright solar Directional Lights** (use VSM), optional `True` on low-intensity moonlight.
- **Critical Rules:**
  - `Directional Light`: `Atmosphere Sun Light = True`, `Intensity = 100000–130000 lux` (noon), `Use Temperature = True (5800K)`.
  - `Sky Light`: `Real Time Capture = True`.
  - Fake bounce/fill lights: `Specular Scale = 0.0`.
  - Keep `Attenuation Radius` tight under MegaLights (overlapping radii increase noise rather than just cost).
- **Debug Views:** `Lit → Lumen → Overview`, `Show → Visualize → HDR (Eye Adaptation)`, `SM_ColorCalibrator` (Macbeth + 18% Gray).

---

## 2. Shadows & Ambient Occlusion (VSM / Contact / Capsule / AO)

- **Virtual Shadow Maps (VSM) Tuning CVars & `DefaultEngine.ini`:**
  ```ini
  [/Script/Engine.RendererSettings]
  r.Shadow.Virtual.MaxPhysicalPages=16384
  ```
  - `r.Shadow.Virtual.ResolutionLodBiasLocal -2` (sharpens local light shadows)
  - `r.Shadow.Virtual.Cache.StaticSeparate.FramesStaticThreshold` (balances static/dynamic page caching)
  - Spot light cone angle `< 85°`, `Max Lights Per Pixel = 32`
  - Configure **`WPO Disable Distance`** on wind-animated grass/foliage materials to prevent VSM cache invalidation storms.
- **Contact & Character Shadows:**
  - Lights: `Contact Shadow Length = 0.02–0.4` (tuned to scene scale).
  - Character Skeletal Mesh: assign `Shadow Physics Asset` → `Capsule Direct Shadow = True`, `Capsule Indirect Shadow = True`.
- **DFAO Warning:** Disable `Affect Distance Field Lighting = False` on dense low grass/fern meshes if black blotches appear.
- **Debug Views:** `Lit → Virtual Shadow Map → Cached Page / Clipmap Level`, `Show → Visualize → Mesh DistanceFields`.

---

## 3. Reflections & Ray Tracing

- **Hybrid Reflection CVars:**
  - `r.Lumen.Reflections.MaxRoughnessToTrace 0.3` *(0.2–0.4 range; avoids wasting rays on matte surfaces)*
  - `r.Lumen.Reflections.MaxRoughnessToTraceForFoliage 0` *(disables reflection rays on foliage)*
  - For hero flat mirrors/water: `Project Settings → Support global clip plane for Planar Reflections = True`.
  - Reflection Capture (Sphere/Box): eye height (`~1.7–2.0 m`), resolution `512–1024`, hierarchical placement (Broad → Medium → Targeted).
- **RT Translucency (UE 5.6+, HWRT + Hit Lighting):**
  - `r.RayTracedTranslucency.Allowed 1`
  - `r.RayTracedTranslucency.UseRayTracedRefraction 1`

---

## 4. Post-Processing, Camera & Anti-Aliasing (TSR / TAA / DLSS)

- **Post Process Volume (`Infinite Extent = True`):**
  - `Exposure`: `Metering Mode = Auto Exposure Histogram`, calibrate with `Exposure Compensation = 0`.
  - `Local Exposure`: `Shadow Contrast >= 0.6`, `Highlight Contrast ≈ 0.8`.
  - `Film`: ACES is default; if blacks crush, lower `Toe ≈ 0.3`. For intense neon/fire hue preservation, integrate **AgX** via `PostProcessTonemap.usf`.
  - `Motion Blur`: `Amount = 0.0` (Camera MB off; Per-Object only if needed).
  - `Color Grading`: Use native HDR Temp/Tint + Global/Shadows/Midtones/Highlights (never ship 1D LUTs).
- **AA & Upscaling CVars:**
  - `Anti-Aliasing Method`: `TSR` (Deferred 3D default) or `MSAA` (Forward Shading / VR only).
  - If using TAA, reduce smear via:
    - `r.TemporalAACurrentFrameWeight 0.25` *(or `0.5`)*
    - `r.TemporalAASamples 4`
    - `r.Tonemapper.Sharpen 0.2` *(0–0.25 range; avoid over-sharpening)*
  - Enable **`Output Velocity = True`** on WPO and translucent materials to prevent ghosting.
  - Console/Handheld 60 FPS lock: `r.DynamicRes.OperationMode 1` + `r.DynamicRes.FrameTimeBudget 16.66`.
