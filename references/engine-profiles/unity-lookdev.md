# Engine Profile — Unity (URP & HDRP — LookDev & Lighting)

> **Owner Agent:** `agents/lookdev-lighting-director.md`  
> **Scope:** Unity URP (2D/2.5D/Mobile/VR/Mid 3D) and HDRP (High-End 3D PC/Console) settings and verification tools for lighting, shadows, reflections, post-processing, and AA/upscaling.

---

## 1. Pipeline Selection & Lighting

- **URP (Universal Render Pipeline):**
  - Default for 2D, 2.5D, Mobile, VR, and Mid-Range 3D.
  - Select `Rendering Path = Forward+` (Clustered Forward) for multi-light scenes to combine MSAA, translucency, and unlimited per-object lights.
  - GI: `Baked Lightmaps` (`Generate Lightmap UVs` + adequate texel margin) + `Light Probes` / `Adaptive Probe Volumes (APV)`.
- **HDRP (High Definition Render Pipeline):**
  - Default for High-End 3D PC/Console; natively supports **Physically Based Light Units** (`Lux`, `Lumen`, `Candela`, `EV100`) and **Kelvin** temperature.
  - GI: `Adaptive Probe Volumes (APV)`, `SSGI` (with probe fallback), or HWRT `RTGI`.
  - `Physically Based Sky` + `Directional Light (Lux)` + `Visual Environment`.

---

## 2. Shadows & Ambient Occlusion

- **URP:**
  - `URP Asset → Shadows`: `Cascade Count = 3–4` (3D) or `1–2` (Mobile/2.5D), `Soft Shadows = PCF`.
  - Bias: Keep `Depth Bias` low and raise **`Normal Bias`** (balances Shadow Acne vs. Peter Panning).
  - AO: `Renderer Features → Screen Space Ambient Occlusion (SSAO / GTAO)`.
- **HDRP:**
  - `Shadow Filtering Quality`: `High` (PCSS-style contact hardening) or HWRT `Ray-Traced Shadows`.
  - Enable `Contact Shadows` Volume Override (`Length = 0.05–0.25`).
  - AO: `Ambient Occlusion` Volume Override → **GTAO** (Multi-Bounce enabled) or `RTAO`; `Specular Occlusion` is active automatically.

---

## 3. Reflections

- **Reflection Probes (URP & HDRP):**
  - Enable **Box Projection** for accurate indoor parallax (in HDRP, fit a `Proxy Volume` cleanly to room bounds and enable **`Distance-Based Roughness`**).
  - Resolution `512–1024`, eye height (`~1.7–2.0 m`), layered via `Importance` (Broad → Medium → Targeted).
- **SSR & Planar (HDRP):**
  - `Screen Space Reflection` Volume Override (Hi-Z / Roughness cutoff `~0.5–0.6`) backed by Box-Projected Probe fallbacks.
  - Use `Planar Reflection Probe` strictly for hero flat mirrors/water.
- **Specular AA:** Keep `Geometric Specular AA` enabled on HDRP Lit materials (especially metals and thin edges).

---

## 4. Post-Processing, Camera & Anti-Aliasing

- **Volume Profile (HDRP & URP):**
  - `Tonemapping`: **`ACES`** (cinematic) or **`Neutral`** (stylized / color accuracy).
  - `Exposure` (HDRP): `Mode = Automatic` (bounded `EV100`) or `Fixed` (for calibration).
  - Use `Color Adjustments` + `Lift Gamma Gain` + `White Balance` (never ship 1D LUTs).
  - `Bloom` (high threshold), subtle `Vignette (0.2–0.35)`, `Motion Blur` off by default (or Per-Object only).
  - **URP Performance Note:** `Film Grain` and `Chromatic Aberration` can be unexpectedly expensive on mobile/URP; enable only if justified.
- **Physical Camera:** Enable `Physical Camera = True` on Camera → `Sensor Size`, `Focal Length`, `Aperture (f-stop)`, `ISO`, `Shutter Speed`.
- **AA & Upscaling:**
  - Forward+ / VR: **`4× MSAA`** (`URP Asset → Anti Aliasing`).
  - Deferred / HDRP: `TAA` + `DLSS` / `FSR 2–3` / `XeSS` (`Dynamic Resolution` enabled); verify `Motion Vectors` pass on animated WPO shaders.
- **Debug Views:** `Window → Analysis → Rendering Debugger` (HDRP: Lighting, Reflections, Exposure Histogram, Motion Vectors).
