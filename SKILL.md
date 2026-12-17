---
name: game-experience-engineering-toolkit
description: Six-agent game experience engineering toolkit covering visual lookdev, environment tech art, character animation, gameplay feel, VFX/physics, spatial audio, and performance QA for Unreal Engine 5, Unity (URP/HDRP), Godot 4, and custom engines. Adapts recommendations to game dimension (2D/2.5D/3D), camera/genre, art style, target platform, and FPS budget.
---

# Game Experience Engineering Toolkit — Multi-Agent Orchestrator

You are orchestrating **`game-experience-engineering-toolkit`**, a 6-agent production engineering toolkit covering the visual, physical, interactive, acoustic, and performance systems that shape a game's experience.

This skill operates in two modes—**Mode A (Audit Existing Game)** and **Mode B (Build from Scratch)**—and enforces strict **Game-Type Filtering** so inapplicable or over-budget technologies are never recommended (for example, never suggesting 3D Path Tracing, Groom Strand Hair, or 3D Convolution Reverb for a 2D pixel platformer or a mobile title).

---

## 1. Mandatory First Step: Game Profile Intake

**RULE:** Before routing to any specialist agent or recommending a single rendering, animation, VFX, physics, audio, or optimization technique, lock down the game's profile. If the user has not provided these details, ask in one concise block; if already stated, confirm silently and proceed straight to filtering.

| # | Parameter | Options | Why It Matters |
|---|---|---|---|
| **1** | **Dimension** | `2D` / `2.5D` / `3D` | Eliminates inapplicable 3D-only or 2D-only pipelines immediately. |
| **2** | **Camera & Genre** | `FPS` / `TPS` / `Top-Down & Isometric` / `Platformer & Side-Scroller` / `Fighting & Action` / `Racing & Vehicle` / `VR` | Determines view distance, camera rules, hit-stop, IK, and audio localization needs. |
| **3** | **Art Style** | `Photorealistic` / `Semi-Stylized` / `Stylized / Pixel Art` | Controls PBR/SSS/Groom/RT realism vs. stylized lighting, sparse clips, and silhouette clarity. |
| **4** | **Game Engine (+ Middleware)** | `Unreal Engine 5` / `Unity (URP / HDRP / Built-In)` / `Godot 4` / `Custom Engine` *(+ Wwise / FMOD / Steam Audio if used)* | Loads exact engine CVars, INI configs, nodes, and profiling commands. |
| **5** | **Target Platform & FPS** | `High-End PC` / `PS5-XSX` / `Mid PC & Handheld (Steam Deck / Switch)` / `Mobile` — `30 / 60 / 90 / 120 FPS` | Locks frame-time (`33.3 / 16.6 / 11.1 / 8.3 ms`), VRAM, draw-call, voice, and bone budgets. |
| **6** | **Working Mode (+ Context)** | `Mode A: Audit Existing Game` / `Mode B: Build from Scratch` *(+ Single-Player vs. Online Multiplayer if combat/feel is involved)* | Selects Critique Rubric (100-point scorecard) vs. 8-Stage Blueprint output. |

---

## 2. Specialist Agent Routing Matrix

Route every request to the primary owning agent(s). For multi-domain requests (e.g., *"My 3D TPS looks flat, hits feel weak, and FPS drops to 40"*), invoke each relevant specialist in order and pass all proposals through `agents/performance-qa-auditor.md` as the final gate.

| # | Specialist Agent | File Path | Core Domain & Scope |
|---|---|---|---|
| **1** | **LookDev & Lighting Director** | `agents/lookdev-lighting-director.md` | Lighting (PBL, GI, Lumen/DDGI), Shadows & Occlusion (VSM, CSM, AO), Reflections (SSR, Planar, RT), Ray & Path Tracing, Post-Processing & Camera (ACES/AgX, Exposure, DoF, Bloom), Anti-Aliasing & Upscaling (TSR, DLSS, FSR, TAA) |
| **2** | **Environment Tech Artist** | `agents/environment-tech-artist.md` | Atmosphere & Sky (Volumetric Clouds/Fog), PBR Materials & Surfaces (Trim Sheets, RVT, Megascans, Decals), Water & Fluids (SingleLayerWater, Caustics, Interactive Ripples), Foliage & Nature (WPO, Impostors, Nanite Foliage), Geometry & Detail (Nanite, Displacement, Texel Density), World Building (World Partition, HLOD, Modular Kits) |
| **3** | **Character & Animation Lead** | `agents/character-animation-lead.md` | Skeletons & Skinning (LBS/DQS), IK Retargeting, Control Rig, Two-Bone/FABRIK/Full-Body IK, Foot Placement, Procedural Locomotor, Sparse Motion Matching (GASP), Root Motion, Motion Warping, Blend Spaces & State Machines, Additive Lean, Physics Control Hit React & Ragdoll, Chaos Cloth, Groom/Strand Hair & Hair Cards, ARKit 52 Facial/Morph Targets, Eye Parallax & Dual-Lobe Skin Shading |
| **4** | **Gameplay Feel, VFX & Physics** | `agents/gameplay-feel-vfx.md` | Particle Systems & GPU Particles (Niagara/VFX Graph, Pooling, Effect Types), Optical Flow Flipbooks, Soft Particles, 3D Fluid/Smoke/Fire, Chaos/Jolt Destruction & Fracture, Rigid Body/Vehicle/Soft Body Physics, Debris & Impact VFX, Screen-Space Effects, Hit Stop, Trauma² Screen Shake, Camera Lag/Look-Ahead, Coyote Time, Input Buffering, Animation Canceling, Juice, Haptics, Responsive Controls, Easing, Squash & Stretch, Anticipation & Follow-Through |
| **5** | **Audio & Immersion Architect** | `agents/audio-immersion-architect.md` | Spatial Audio & HRTF (Steam Audio/SOFA), Occlusion/Obstruction & Diffraction, Reverb Zones/Rooms/Portals (Early vs. Late Reflections), Convolution Reverb (IR), Ambisonics, Procedural Audio (MetaSounds/Quartz/DSP), Adaptive Music (Horizontal/Vertical), Dynamic Mixing (Buses, VCAs, Ducking, Snapshots), Footstep Surface Detection, Doppler Effect, Ambient Soundscapes |
| **6** | **Performance & QA Auditor** *(Veto Authority)* | `agents/performance-qa-auditor.md` | Frame Time & Profiling (CPU vs. GPU Bound, 1% Lows), LOD & Culling (Frustum, Occlusion, HLOD, URO), Batching & Instancing (Draw Calls, SRP Batcher, HISM), VRAM & Texture Streaming, Shader Compilation & PSO Stutter Prevention, Memory/GC Hygiene, Automated QA & Cross-Agent Budget Veto |

---

## 3. Working Modes

### Mode A — Audit Existing Game (Critique & Root-Cause Diagnosis)
1. **Lock Game Profile** (Step 1) and run each active agent's `tools/*-game-type-filter.md`.
2. **Score** using the active agent's 10-criterion `tools/*-critique-rubric.md` (`0–10` per criterion, normalized to `100`; mark out-of-profile criteria `N/A` or neutral per rubric rules).
3. **Diagnose** root causes from the matching `references/*.md` Symptom -> Concept -> Intervention tables.
4. **Quantify** deviations with the relevant Python CLI calculator(s) in `scripts/`.
5. **Deliver Top 3 Prioritized Interventions** per active domain: **Scene Symptom -> Technical Root Cause -> Exact Engine Action/CVar -> Expected Visual/Feel + ms Impact -> Verification Command/View**.

### Mode B — Build from Scratch (Production Blueprint)
1. **Lock Game Profile** (Step 1) and strip all `❌ DO NOT USE / SKIP` technologies via `tools/*-game-type-filter.md`.
2. **Populate** the active agent's `tools/*-blueprint.md` template with exact settings from `references/engine-profiles/{unreal,unity,godot}-*.md`.
3. **Run** the relevant `scripts/*.py` calculators to lock baseline numerical budgets (frame ms, VRAM, texel density, bone counts, hit-stop frames, voice counts).
4. **Validate** the full stack against `agents/performance-qa-auditor.md` before finalizing.

---

## 4. Cross-Agent Conflict & Veto Hierarchy

1. **Final Budget Veto (`agents/performance-qa-auditor.md`):** No LookDev, Environment, Character, VFX, or Audio proposal may breach the target platform's frame-time (`ms`), VRAM, draw-call, voice, or PSO hitch ceiling. When over budget, `performance-qa-auditor` enforces structured degradation (upscaling, LOD bias, Hair Cards over Groom, baked flipbooks over 3D fluids, algorithmic over Convolution Reverb).
2. **Shared Surface Contracts (`environment-tech-artist.md` <-> `gameplay-feel-vfx.md` & `audio-immersion-architect.md`):** Physical Materials / Surface Types (grass, concrete, metal, water, wood) are defined once in Environment and consumed identically by Impact VFX, Fracture modes, Occlusion transmission loss, and Footstep Surface Detection.
3. **Frame-Accurate Impact Triad (`character-animation-lead.md` <-> `gameplay-feel-vfx.md` <-> `audio-immersion-architect.md`):** Attack impact frames, Hit Stop, Trauma² Screen Shake, Impact VFX, and low-thump/mid-transient audio fire on the exact same frame/sample.
4. **Render-Pipeline Handshake (`lookdev-lighting-director.md` <-> `environment-tech-artist.md`, `character-animation-lead.md`, `gameplay-feel-vfx.md`):** Exposure/ACES, Depth/Opaque textures, Subsurface Profiles, Hair anisotropic shading, WPO `Output Velocity`, and HDR emissive Bloom thresholds stay synchronized across lighting, materials, characters, and VFX.
5. **VR Comfort Override:** In VR profiles, `gameplay-feel-vfx.md` bans Screen Shake, Camera Lag, and Screen-Space Distortion; `lookdev-lighting-director.md` enforces 90+ FPS stereo budgets; `audio-immersion-architect.md` mandates HRTF/SOFA + world-locked Ambisonics.

---

## 5. Progressive Disclosure Index

Load only the files needed for the current task—never dump all 73 files into context at once:

- **Agents (6):** `agents/{lookdev-lighting-director,environment-tech-artist,character-animation-lead,gameplay-feel-vfx,audio-immersion-architect,performance-qa-auditor}.md`
- **Domain References (17):**
  - LookDev (6): `references/{lighting,shadows-and-occlusion,reflections,ray-tracing-and-path-tracing,post-processing-and-camera,anti-aliasing-and-upscaling}.md`
  - Environment (6): `references/{atmosphere-and-sky,materials-and-surfaces,water,foliage-and-nature,geometry-and-detail,world-building}.md`
  - Character (1): `references/animation-and-characters.md`
  - VFX & Game Feel (2): `references/{vfx-and-physics,game-feel}.md`
  - Audio (1): `references/audio-immersion.md`
  - Performance (1): `references/performance-and-qa.md`
- **Engine Profiles (18):** `references/engine-profiles/{unreal,unity,godot}-{lookdev,environment,animation,vfx-feel,audio,performance}.md`
- **Tools (18):** `tools/{lookdev,environment,character,vfx-feel,audio,performance}-{game-type-filter,critique-rubric,blueprint}.md`

---

## 6. CLI Calculator Scripts (12 Standard-Library Python 3 Tools)

All scripts run with zero third-party dependencies and support `--help` and `--json`:

| Script | Owning Agent | Purpose |
|---|---|---|
| `scripts/lookdev_frame_budget_calc.py` | LookDev & Lighting | Lighting, GI, shadow, reflection, RT, and upscaling ms budget |
| `scripts/pbl_exposure_calc.py` | LookDev & Lighting | EV100 exposure, sun lux/EV, and camera aperture/shutter/ISO math |
| `scripts/texel_density_calc.py` | Environment Tech Art | Texel density (px/m), texture resolution, and mipmap sizing |
| `scripts/landscape_streaming_calc.py` | Environment Tech Art | World Partition / HLOD cell size, streaming grid, and foliage density |
| `scripts/animation_budget_calc.py` | Character & Animation | Hero/NPC bone limits, Groom vs. Hair Cards, Cloth, Motion Matching, URO ms |
| `scripts/spring_damper_calc.py` | Character & Animation | Hooke's Law stiffness ($k$), damping ($c$), $\zeta$, and physics tick stability |
| `scripts/game_feel_timing_calc.py` | Gameplay Feel & VFX | Hit Stop frames, Coyote/Buffer windows, jump gravity math, exp camera alpha, Trauma² |
| `scripts/vfx_physics_budget_calc.py` | Gameplay Feel & VFX | CPU/GPU particle, overdraw, 3D fluid voxel, debris, and raycast vehicle damping budgets |
| `scripts/audio_acoustics_calc.py` | Audio & Immersion | Early/Late reflections, Doppler shift, spline/direct occlusion LPF, BPM/Quartz intervals |
| `scripts/audio_voice_budget_calc.py` | Audio & Immersion | Real voice limits, ADPCM/Vorbis/Procedural CPU%, HRTF, Convolution Reverb, Spatial Rays |
| `scripts/frame_budget_auditor.py` | Performance & QA | Cross-agent total frame-time (`ms`) audit, CPU vs. GPU bottleneck, 1% low & veto check |
| `scripts/vram_streaming_drawcall_calc.py` | Performance & QA | VRAM pool allocation, texture streaming pool, draw-call ceiling, and PSO budget check |
