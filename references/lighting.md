# Lighting & Global Illumination

> **Owner Agent:** `agents/lookdev-lighting-director.md`  
> **Scope:** 42 concepts — GI architectures, indirect lighting, physical units (Lux/Lumens/Candela/Kelvin), cinematic lighting setups, many-light pipelines (Forward+/Deferred/ReSTIR/MegaLights), and light-leak prevention.  
> **Game-Type Note:** Full scope in 3D. In 2.5D, Baked GI + Light Probes + Motivated Lighting dominate. In 2D, apply stylized 2D lighting/emissive and color temperature principles only.

---

## 1. Diagnosis & Intervention Matrix (Symptom → Technical Concept → Agent Intervention)

### A. Global Illumination (GI) & Indirect Lighting Architectures

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "The scene looks flat and dated; shadows are pitch black" | **Global Illumination (GI)**, **Multi-Bounce Indirect Light** | Move beyond zero or single-bounce indirect light; enable Baked GI + Light Probes for static scenes or DDGI / Lumen for dynamic scenes so shadows never collapse to pure black. |
| "Time of day changes or walls break, and lighting doesn't react" | **Real-time GI** | Replace static bakes with real-time GI (Lumen, DDGI, or VXGI) for dynamic geometry and moving sun/lights. |
| "Need realistic, ultra-cheap lighting on mobile or low-end GPU" | **Baked GI**, **Lightmaps** | Bake static lighting (`Generate Lightmap UVs`). Prevent UV2 island overlaps and leave adequate margin/padding for target texel density (e.g., at 20 px/m on a 3m wall, ~3 px padding ≈ `0.05` margin). |
| "Dynamic characters or crates look detached—too bright or dark in a baked scene" | **Light Probes**, **Irradiance Volumes** | Place 3D Light Probe / Irradiance Volume grids across playable volumes; increase probe density around doorways and light/shadow transitions. |
| "Want dynamic GI on a tight RT budget with zero light leaking" | **DDGI (Dynamic Diffuse Global Illumination)** | Deploy probe-based DDGI storing both irradiance and Chebyshev depth/variance moments per probe to mathematically prevent light leaking through walls. |
| "Lumen or RTGI is too noisy or eats the FPS budget" | **Radiance Cache**, **Surfel GI** | Combine a near-field (`<= 2m`) Screen-Space Radiance Cache (16×16 → 8×8 → 4×4 adaptive probes, 8×8 octahedral atlas) with a far-field (`> 2m`) World-Space Radiance Cache clipmap, or use surface-cached **Surfel GI** to cut ray cost. |
| "Fully dynamic voxel-based indirect light for a small/medium scene" | **Voxel GI (VXGI)** | Voxelize scene geometry and run cone tracing for dynamic indirect light; prefer Lumen/DDGI for large open worlds due to voxel memory limits. |
| "Off-screen objects aren't critical; need cheap soft indirect light" | **Screen-Space GI (SSGI)** | Run 1-bounce screen-space GI over the G-Buffer depth/color; always pair with a Sky Light / Probe fallback so indirect light doesn't vanish when turning the camera. |
| "Want clean real-time GI + reflections in UE5" | **Lumen-style Hybrid GI** | Use Screen Traces + Surface Cache (mesh cards) + SDF/HWRT hybrid tracing. If PS5/60 FPS budget (`~3.7 ms`, `~0.5 ray/px`) is exceeded, scale to `1/8 ray/px` (`~2.1 ms`). Disable `Allow Static Lighting` in fully dynamic scenes. |
| "A bright red carpet or brick wall doesn't bounce color onto adjacent white walls" | **Color Bleeding** | Confirm surface Albedo values sit within physical bounds (`0.02–0.85` sRGB) and verify GI bounce count (`>= 2`) and indirect lighting intensity. |

### B. Sky, Environment & Probe Lighting

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Outdoor shadows look dull gray; sky blue isn't tinting shaded areas" | **Sky Light**, **Image-Based Lighting (IBL)** | Add a `Real-Time Capture` Sky Light so shadowed regions naturally receive cool ambient illumination from the sky hemisphere. |
| "Closed interior rooms are glowing from the outdoor sky" | **Skylight Occlusion**, **Bent Normals** | Enable Skylight Occlusion via Distance Field AO or GTAO, and steer sky sampling away from occluding walls using **Bent Normals**. |
| "Cubemaps on dynamic objects consume too much VRAM" | **Spherical Harmonics (SH) Lighting** | Encode low-frequency diffuse GI as L2 Spherical Harmonics (9 coefficients = just `108 bytes` vs `~1.1 MB` for a 128×128×6 cubemap). Use on soft environments to avoid Gibbs ringing from sharp point sources. |
| "Need realistic studio/product/showcase ambient lighting" | **HDRI Environment Lighting** | Bind a 16-bit/32-bit EXR/HDR map to the Sky Light / Environment; never use 8-bit LDR JPEG/PNG (clips solar dynamic range). |
| "Sky color and sunlight should shift naturally as the sun lowers" | **Physical Sun & Sky**, **Time-of-Day Lighting** | Link Physical Sky Atmosphere to the Directional Light (`Atmosphere Sun Light = True`) so Rayleigh/Mie scattering automatically shifts color temperature from `5800K → 3000K` near the horizon. |

### C. Direct Light Types & Cinematic Setups

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Sun or moon should illuminate the entire world with parallel rays" | **Directional Light** | Reserve for the primary celestial source and calibrate strictly in **Lux** (Noon: `100,000–130,000 lux`, Overcast: `5,000–20,000 lux`, Golden Hour: `5,000 lux`, Moonlight: `0.1–0.5 lux`). |
| "Setting up bulbs, flashlights, spotlights, windows, or TV screens" | **Point / Spot / Rect / Area Lights**, **LTC Area Lights** | Use Point for bare bulbs, Spot (narrow cone `< 85°`) for flashlights/streetlamps, and **Rect / Area Lights** for windows/screens/fluorescents. Prefer **LTC (Linearly Transformed Cosines) Area Lights** for physically plausible rectangular speculars and soft shadows. |
| "Spotlights and wall sconces look like sterile flat cones" | **IES Light Profiles** | Assign real manufacturer `.ies` photometric profiles to Spot/Point lights for realistic wall scallops and falloff. |
| "Want leaf/blinds shadows or animated caustic/cloud dappling" | **Light Functions / Gobos / Cookies** | Project a texture mask (Gobo / Cookie / Light Function) onto lights to add rich storytelling and depth without geometric cost. |
| "Neon signs, lava, or screens should glow and illuminate surroundings" | **Emissive Lighting** | Use Emissive materials for the visible glow, but **never rely on tiny, ultra-bright emissive meshes as primary room lights** (creates severe Lumen/GI noise). Pair with a cheap Rect/Area Light and clamp emissive luminance to eye adaptation. |
| "Light sources feel ungrounded and arbitrary" | **Practical Lights**, **Motivated Lighting** | Anchor every visible light to an in-world source (**Practical Light**: lamp, torch, window, monitor). Justify any accent/fill lights by the direction and color of those practicals (**Motivated Lighting**). |
| "Characters or hero props blend into the background and look flat" | **Three-Point Lighting**, **Rim Light**, **Bounce Card / Fill Light** | Establish a **Key** light, a subtle **Rim Light** to separate the silhouette, and a **Bounce Card / Fill Light** to lift harsh shadows. Always set **`Specular Scale = 0`** on fake fill lights to prevent phantom white glints. |
| "Window sunlight creates noisy or weak indoor bounces" | **Light Portals** | Place **Light Portals** across window and doorway openings to guide ray/sample budgets toward the exterior sky and sun (crucial for Baked GI, Path Tracing, and indoor Lumen). |

### D. Many-Light Architectures, Calibration & Leak Prevention

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Hundreds of dynamic lights tank the frame rate" | **Clustered Forward / Deferred Lighting**, **Tiled Lighting** | Replace naive Forward shading with 2D screen tiles (**Tiled Lighting**) or 3D frustum depth slices (e.g., 16×9 tiles × 24 exponential depth slices — **Clustered Forward / Forward+**). Forward+ (Godot 4, Unity URP, Doom 2016) supports MSAA and translucency without G-Buffer bandwidth overhead. |
| "Want thousands of dynamic shadow-casting lights in a cinematic scene" | **Many-Light Sampling**, **ReSTIR**, **MegaLights-style Stochastic Lighting** | Use spatiotemporal importance resampling (**ReSTIR**) or fixed-budget stochastic sampling (**MegaLights**, UE 5.5+, SM6/DX12/Vulkan). **Rule:** Keep MegaLights OFF on bright solar Directional Lights (use VSM), and keep `Attenuation Radius` tight (overlapping radii increase **noise**, not just cost). |
| "Light from an adjacent room bleeds through the wall" | **Light Leaking Prevention** | Give walls real thickness (never single-sided planes; min `15–20 cm`), tighten `Attenuation Radius` to room bounds, increase lightmap UV margins, and enable DDGI depth variance or calibrated Shadow Bias. |
| "Light intensities are arbitrary; day/night transitions blow out" | **Physically Based Light Units (Lux, Lumens, Candela)**, **Kelvin Color Temperature** | Abandon arbitrary numbers (`10, 50, 500`) for physical units: Sun = **Lux**, Bulbs = **Lumens**, Flashlights/Spots = **Candela**, Emissive/Sky = **cd/m² (nits)**. Drive color via **Kelvin** temperature rather than color pickers. |

---

## 2. Quick Physical Lighting & Kelvin Calibration Table

*(Run `scripts/pbl_exposure_calc.py` for automated exposure calculations.)*

| Scenario | Directional (Lux) | Local Light (Lumens) | Color Temp (Kelvin) | Target EV100 | Sun–Shadow Contrast |
|---|---|---|---|---|---|
| **Clear Noon Sun** | `100,000 – 130,000 lux` | — | `5500 – 6500K` | `14.5 – 15.0` | `~4 stops` |
| **Overcast / Cloudy** | `5,000 – 20,000 lux` | — | `7000 – 8000K` | `10.0 – 11.0` | `~1–2 stops` |
| **Golden Hour** | `5,000 lux` | — | `2800 – 3500K` | `7.0 – 9.0` | `~2–3 stops` |
| **Sunset Sky** | — (`~25 cd/m²`) | — | `2500 – 3200K` | `5.0 – 7.0` | `~2 stops` |
| **Interior (Home / Office)** | — (`~300 lux` ambient) | Bulb: `1,000–2,000 lm`; Accent: `300 lm` | `2700 – 3600K` (Home); `4000 – 5000K` (Office) | `4.0 – 8.0` | `~2–3 stops` |
| **Candle / Torch** | — | `~12 lm` (Candle) | `1900 – 2000K` | `1.0 – 3.0` | High local contrast |
| **Moonlit Night** | `0.1 – 0.5 lux` | Streetlamp: `5,000–15,000 lm` | `7000 – 9000K` (Moon) | `-3.0 – 1.0` | `~2 stops` |

---

## 3. Execution Checklist (Audit & Build)

1. **Middle Gray Calibration:** Place an `18% Middle Gray` (`0.18` linear) calibration sphere in the scene; verify physical exposure balance with `Exposure Compensation = 0`.
2. **MegaLights / Many-Light Hygiene:** Keep `Attenuation Radius` tight; even with UE 5.8+ IES and Light Channel support, keep the primary sun on VSM.
3. **Lumen Cleanliness:** Never use small emissive meshes as room lights; set `Allow Static Lighting = False`.
