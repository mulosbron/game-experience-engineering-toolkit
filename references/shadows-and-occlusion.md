# Shadows & Ambient Occlusion

> **Owner Agent:** `agents/lookdev-lighting-director.md`  
> **Scope:** 23 concepts — Shadow maps (CSM/VSM), soft filtering (PCF/PCSS), contact/capsule/distance-field shadows, bias/acne/Peter Panning fixes, and all Ambient Occlusion layers (SSAO/HBAO+/GTAO/DFAO/RTAO/Specular Occlusion).  
> **Game-Type Note:** Full scope in 3D. In 2.5D, tight-frustum CSM + Contact/Capsule Shadows + GTAO are ideal. Avoid 3D shadow maps in 2D (prefer 2D drop/blob shadows).

---

## 1. Diagnosis & Intervention Matrix (Symptom → Technical Concept → Agent Intervention)

### A. Shadow Maps & Soft Filtering

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Shadows look blocky and jagged with stair-stepped edges" | **Shadow Maps**, **PCF Soft Shadows** | Increase shadow map resolution or tighten the light frustum. Replace hard 1-sample lookups with multi-tap **PCF (Percentage-Closer Filtering)** and clamp out-of-frustum shadow UVs to `border = 1.0`. |
| "Near shadows are blurry, distant shadows vanish, or a visible seam cuts across the ground" | **Cascaded Shadow Maps (CSM)**, **Cascade Blending** | Split the camera frustum into 3–4 depth cascades (high texel density up close, wide coverage afar) and enable **Cascade Blending** to hide resolution jumps between splits. |
| "Need crisp, Nanite-compatible shadows in UE5 without CSM seams" | **Virtual Shadow Maps (VSM)** | Enable VSM + SMRT (Shadow Map Ray Tracing) backed by a 16K virtual page pool. If pages overflow or flicker: narrow spot cones `< 85°`, set `Max Lights Per Pixel = 32`, `r.Shadow.Virtual.ResolutionLodBiasLocal = -2`, `r.Shadow.Virtual.MaxPhysicalPages = 16384` (`DefaultEngine.ini`), and configure `WPO Disable Distance` + `r.Shadow.Virtual.Cache.StaticSeparate.FramesStaticThreshold` on animated foliage. |
| "Shadows are equally blurry right at the contact point and far away (looks artificial)" | **PCSS (Percentage-Closer Soft Shadows)** | Replace fixed-radius PCF with **PCSS** (or VSM SMRT) blocker search + similar-triangles penumbra estimation so shadows sharpen at contact and soften naturally with distance (`~0.25 ms` overhead). |
| "Zebra stripes (Shadow Acne) cover surfaces, or objects appear detached/floating (Peter Panning)" | **Shadow Bias / Slope Bias** | Excess constant depth bias causes **Peter Panning**; too little causes **Shadow Acne**. Use **Slope-Scaled Depth Bias** + **Normal Bias**, and apply **Front-Face Culling** during the shadow pass on closed watertight meshes. |

### B. Contact, Far-Distance, Character & Cloud Shadows

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Small rocks, grass, tabletop props, or POM surfaces look like they're floating" | **Contact Shadows**, **Screen-Space Shadows** | Enable **Contact Shadows** (`Contact Shadow Length: ~0.02–0.4` depending on scene scale) so screen-space depth marching recovers millimeter-scale grounding shadows missed by shadow maps. |
| "Distant mountain or building shadows pop out abruptly where CSM ends" | **Distance Field Shadows** | Transition to **Distance Field Shadows** beyond CSM range (e.g., past `50–100 m`) using Mesh Distance Fields for cheap, soft far-field shadows. |
| "Characters feel ungrounded when standing in shade or indirect light" | **Capsule Shadows** | Assign a simplified `Shadow Physics Asset` (capsule rig) to character Skeletal Meshes and enable **Direct & Indirect Capsule Shadows** for soft grounding. |
| "High GPU budget; want zero bias, zero acne, and physically exact penumbras" | **Ray-Traced Shadows** | On HWRT-enabled PC/console profiles, trace true ray-traced shadows driven by light Source Angle/Radius for exact penumbras and zero Peter Panning (pair with a temporal denoiser). |
| "Wide open terrain looks uniformly sunlit with no atmospheric depth" | **Cloud Shadows** | Attach **Cloud Shadows** (Volumetric Cloud shadow map or scrolling Light Function) to the Directional Light so drifting cloud shadows add massive scale. |

### C. Ambient Occlusion (AO) & Micro-Shadowing

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Corners, wall bases, and crevices look flat with no depth" | **Ambient Occlusion (AO)** | Add an AO layer simulating indirect light attenuation in tight cavities (Baked AO, GTAO, DFAO, or RTAO per platform). |
| "Need basic low/mid-budget screen-space corner darkening" | **SSAO** | Use hemisphere sampling + 4×4 noise + range check + cross-bilateral blur (`~0.6 ms` @ 1080p PS4-class). Keep radius and range check tight to avoid dark halos around foreground silhouettes. |
| "Want more accurate, less halo-prone horizon-based AO than SSAO" | **HBAO+**, **Horizon-Based Occlusion** | Use **Horizon-Based Occlusion / HBAO+** scanning screen-space depth horizons (`~0.8–1.5 ms`). |
| "Best quality-to-cost AO without Ray Tracing that preserves color saturation?" | **GTAO** | Choose **GTAO (Ground-Truth Ambient Occlusion)** (`~0.5 ms`); closely matches cosine-weighted RT AO, prevents muddy black corners via multi-bounce albedo recovery, and outputs **Bent Normals**. Prefer Visibility Bitmask variants to prevent thin-foliage halos. |
| "Need accurate corner occlusion from off-screen walls and ceilings" | **Ray-Traced AO (RTAO)** | On HWRT profiles, enable **RTAO** at 1–2 SPP paired with a temporal denoiser to capture off-screen occluders cleanly. |
| "Need large-scale dynamic ambient darkening under trees, caves, and rooms" | **Distance Field AO** | Enable **DFAO** with a movable Sky Light + Mesh Distance Fields. **Warning:** If dense low grass/ferns show black blotches, disable `Affect Distance Field Lighting` on those meshes or use a hidden proxy sphere. |
| "Want permanent zero-GPU-cost crevice shading on static assets" | **Baked AO** | Bake AO textures in Substance/Blender (`0 ms` runtime). **UE5 Lumen Note:** Material Baked AO requires `Allow Static Lighting = False` in project settings. |
| "Metal or glossy floors in dark corners still reflect the bright outdoor sky" | **Specular Occlusion** | Apply diffuse AO (or Bent Normals + roughness attenuation) to the specular channel to eliminate glowing cave walls and fake reflections in shadowed crevices. |
| "Small cracks and pores in normal maps look flat up close" | **Micro-Shadowing** | Wire high-frequency cavity/AO maps into the direct-light **Micro-Shadowing** channel for crisp close-up realism on skin, stone, and fabric. |

---

## 2. Shadow & AO Decision Matrix (Cost vs. Quality)

| System | Estimated Cost (1080p–1440p) | Strengths | Weaknesses / Watch-Outs |
|---|---|---|---|
| **CSM + PCF** | `~1.0–1.8 ms` | Universal, predictable, mobile/handheld friendly | Cascade seams, uniform softness |
| **CSM + PCSS** | `+0.25 ms` (over PCF) | Contact hardening penumbra | Artifacts on overlapping complex occluders |
| **UE5 VSM + SMRT** | `~2.0–3.5 ms` | Zero cascade seams, 16K detail, Nanite-friendly | WPO grass invalidates cache (`WPO Disable Distance` required) |
| **SSAO** | `~0.6 ms` | Cheap, runs everywhere | Haloing and muddy darks |
| **HBAO+** | `~0.8–1.5 ms` | Better contact grounding than SSAO | Higher cost than GTAO |
| **GTAO** | `~0.5 ms` | Best perf/quality, multi-bounce color preservation, Bent Normals | Screen-space only (misses off-screen occluders) |
| **RTAO** | `~1.5–2.5 ms` | Accurate off-screen occlusion, zero halos | Requires HWRT + Denoiser |
