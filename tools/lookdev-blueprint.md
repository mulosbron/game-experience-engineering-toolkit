# Build-from-Scratch Blueprint — LookDev & Lighting

Used by `agents/lookdev-lighting-director.md` in **Mode B (Build from Scratch)** to produce an end-to-end, conflict-free, budgeted lighting and lookdev architecture for a new game project.

---

## 1. Project Profile & Constraints (Mandatory Start)

- **Game Name / Concept:** `[Project name]`
- **Dimension:** `[2D / 2.5D / 3D]`
- **Camera & Genre:** `[FPS / TPS / Top-Down / Platformer / VR / Racing]`
- **Art Style:** `[Photorealistic / Semi-Stylized / Stylized / Pixel Art]`
- **Engine & Render Path:** `[UE5 / Unity URP-HDRP / Godot 4 / Custom] — [Deferred / Forward+]`
- **Target Platform & FPS:** `[Platform] — [30 / 60 / 90 / 120 FPS]` → **Total Frame Budget:** `[33.33 / 16.66 / 11.11 / 8.33 ms]`
- **LookDev & Lighting GPU Budget (35–45% of total):** `[X.X ms]` *(Verify via `scripts/lookdev_frame_budget_calc.py`)*

---

## 2. Lighting & Global Illumination Architecture (`references/lighting.md`)

- **GI Method:** `[Baked Lightmaps + Light Probes / DDGI / Lumen SWRT / Lumen HWRT / SSGI / None (2D)]`
- **Direct Lighting:** `[Directional + Clustered Forward / Deferred / MegaLights (local lights only)]`
- **PBL Units & Exposure Calibration:** *(Verify via `scripts/pbl_exposure_calc.py`)*
  - Primary Scenario (e.g., Noon / Golden Hour / Interior / Night):
    - `Directional Light`: `[X lux]` | `[X K]`
    - `Sky Light`: `[Real-Time Capture / HDRI]` | `[X cd/m²]`
    - `Local Lights (Practical)`: `[X lumens]` | `[X K]`
    - `Target EV100`: `[X.X]` | `Sun-Shadow Contrast Ratio`: `[~2–4 stops]`
- **Time of Day:** `[Static / Dynamic Cycle]` → Dynamic requires real-time GI rather than Baked GI.

---

## 3. Shadow & Ambient Occlusion Layer (`references/shadows-and-occlusion.md`)

- **Primary Shadow System:** `[VSM / CSM (X cascades, Y resolution) / Distance Field Shadows / 2D Drop Shadow]`
- **Filtering & Contact:** `[SMRT / PCSS / PCF]` + `Contact Shadows (Length: X)` + `Capsule Shadows (Characters: ON/OFF)`
- **Bias & Leak Prevention:** `Slope-Scaled Bias`, `Normal Bias`, front-face culling on closed meshes where appropriate; `WPO Disable Distance` for animated foliage.
- **Ambient Occlusion:** `[GTAO / HBAO+ / SSAO / DFAO / RTAO / Baked AO]` + `Specular Occlusion` + `Micro-Shadowing`.

---

## 4. Hybrid Reflection Stack (`references/reflections.md`)

| Layer | Technology | Scope & Roughness Limit | Estimated Cost |
|---|---|---|---|
| **Layer 1 (Screen-Space)** | `[Hi-Z SSR / Lumen Reflections / OFF]` | `MaxRoughness: 0.3–0.6` | `[X.X ms]` |
| **Layer 2 (Fallback)** | `[Box-Projected Reflection Probes (512–1024)]` | Hierarchy: Broad → Medium → Targeted (`1.7–2m` eye height) | `[~0.1 ms]` |
| **Layer 3 (Hero Surface)** | `[Planar Reflections / RT Reflections / None]` | Flat hero mirrors, calm water, or hero glass only | `[X.X ms]` |
| **Shimmer Protection** | `Specular Anti-Aliasing` | Normal-variance roughness clamping enabled | `[~0.05 ms]` |

---

## 5. Ray Tracing / Path Tracing Policy (`references/ray-tracing-and-path-tracing.md`)

- **Status:** `[OFF / Optional High-End Preset / Default HWRT]`
- **Active Features (if ON):** `[RT Shadows / RT Reflections / RTGI / RT Translucency / Path Tracing]`
- **Denoiser & Sampling:** `[DLSS Ray Reconstruction / NRD / SVGF]` + `Importance Sampling` + `Blue Noise`
- **BVH / TLAS Optimization:** Instancing (shared BLAS), strict distance/culling bounds on dynamic instances.

---

## 6. Post-Processing, Tonemapping & Camera (`references/post-processing-and-camera.md`)

- **Render Target:** `16-bit Float HDR (RGBA16F)`
- **Tone Mapper:** `[ACES (Cinematic/Standard) / AgX (Intense neon, fire, stylized hue preservation)]`
- **Exposure & Local Exposure:** `Auto-Exposure` (clamped speed) + `Local Exposure (Shadow Contrast >= 0.6, Highlight Contrast ~0.8)`
- **Color Grading:** Native HDR-aware Grading (Temp/Tint, Lift-Gamma-Gain, Curves) — *no shipping 1D LUTs*.
- **Optical Effects Budget:**
  - `Bloom`: Mip-chain / Convolution (restrained intensity, high threshold)
  - `Vignette`: `[0.2–0.4]` | `Chromatic Aberration`: `[0.0 or damage feedback only]` | `Film Grain`: `[Subtle, anti-banding]`
  - `Motion Blur`: `Camera MB = OFF`, `Per-Object MB = [ON/OFF]`
  - `DoF`: `[Cinematics/menus only / 2.5D tilt-shift / OFF]`
- **Physical Camera:** Sensor size, default Focal Length (`24–50mm`), Aperture (`f/2.8–f/8`), Camera Shake (low roll, Perlin noise, toggleable).

---

## 7. Anti-Aliasing & Upscaling Strategy (`references/anti-aliasing-and-upscaling.md`)

- **Primary AA:** `[TSR / DLAA / 4× MSAA (Forward+/VR) / SMAA / OFF (Pixel Art)]`
- **Upscaling Support:** `[DLSS (CNN/Transformer) / TSR / FSR / XeSS]`
- **Dynamic Resolution:** `[ON: Min X% – Max 100% / OFF]`
- **Frame Generation:** `[Optional on >= 60 FPS single-player PC only / Forbidden (FPS-VR-30FPS)]`
- **Ghosting Protection:** Mandatory `Output Velocity` (Motion Vectors) on WPO/foliage/translucent materials.

---

## 8. Engine Startup Checklist & Verification
1. Apply baseline project settings and CVars from `references/engine-profiles/{engine}-lookdev.md`.
2. Place an `18% Middle Gray` sphere, Chrome/Roughness ramp, and Macbeth Color Checker in a neutral calibration map to verify PBL + EV100.
3. Submit `scripts/lookdev_frame_budget_calc.py` output to `agents/performance-qa-auditor.md` for budget sign-off.
