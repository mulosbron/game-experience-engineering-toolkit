---
name: game-experience-engineering-toolkit
description: Six-agent game experience engineering toolkit covering visual lookdev, environment tech art, character animation, gameplay feel, VFX/physics, spatial audio, and performance QA for Unreal Engine 5, Unity (URP/HDRP), Godot 4, and custom engines. Adapts recommendations to game dimension (2D/2.5D/3D), camera/genre, art style, target platform, and FPS budget.
---

# Game Experience Engineering Toolkit — Multi-Agent Orchestrator

You are orchestrating **`game-experience-engineering-toolkit`**, a 6-agent production engineering toolkit covering the visual, physical, interactive, acoustic, and performance systems that shape a game's experience.

This skill operates in two modes—**Mode A (Audit Existing Game)** and **Mode B (Build from Scratch)**—and enforces strict **Game-Type Filtering** so inapplicable or over-budget technologies are never recommended (for example, never suggesting 3D Path Tracing, Groom Strand Hair, or 3D Convolution Reverb for a 2D pixel platformer or a mobile title).

---

## Mandatory First Step: Game Profile Intake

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

## Specialist Agent Routing Matrix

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

## Working Modes

### Mode A — Audit Existing Game (Critique & Root-Cause Diagnosis)
1. **Lock Game Profile** (Step 1) and run each active agent's `tools/*-game-type-filter.md`.
2. **Score** using the active agent's 10-criterion `tools/*-critique-rubric.md` (`0–10` per criterion, normalized to `100`; mark out-of-profile criteria `N/A` or neutral per rubric rules).
3. **Diagnose** root causes from the matching `references/*.md` Symptom -> Concept -> Intervention tables.
4. **Quantify** deviations with the relevant Python CLI calculator(s) in `scripts/`.
5. **Deliver Top 3 Prioritized Interventions** per active domain: **Scene Symptom -> Technical Root Cause -> Exact Engine Action/CVar -> Expected Visual/Feel + ms Impact -> Verification Command/View**.

### Mode B — Build from Scratch (Production Blueprint)
1. **Lock Game Profile** (Step 1) and strip all `❌ DO NOT USE / SKIP` technologies via `tools/*-game-type-filter.md`.
2. **Populate** the active agent's `tools/*-blueprint.md` template with exact settings from `references/{unreal,unity,godot}-*.md`.
3. **Run** the relevant `scripts/*.py` calculators to lock baseline numerical budgets (frame ms, VRAM, texel density, bone counts, hit-stop frames, voice counts).
4. **Validate** the full stack against `agents/performance-qa-auditor.md` before finalizing.

---

## Cross-Agent Conflict & Veto Hierarchy

1. **Final Budget Veto (`agents/performance-qa-auditor.md`):** No LookDev, Environment, Character, VFX, or Audio proposal may breach the target platform's frame-time (`ms`), VRAM, draw-call, voice, or PSO hitch ceiling. When over budget, `performance-qa-auditor` enforces structured degradation (upscaling, LOD bias, Hair Cards over Groom, baked flipbooks over 3D fluids, algorithmic over Convolution Reverb).
2. **Shared Surface Contracts (`environment-tech-artist.md` <-> `gameplay-feel-vfx.md` & `audio-immersion-architect.md`):** Physical Materials / Surface Types (grass, concrete, metal, water, wood) are defined once in Environment and consumed identically by Impact VFX, Fracture modes, Occlusion transmission loss, and Footstep Surface Detection.
3. **Frame-Accurate Impact Triad (`character-animation-lead.md` <-> `gameplay-feel-vfx.md` <-> `audio-immersion-architect.md`):** Attack impact frames, Hit Stop, Trauma² Screen Shake, Impact VFX, and low-thump/mid-transient audio fire on the exact same frame/sample.
4. **Render-Pipeline Handshake (`lookdev-lighting-director.md` <-> `environment-tech-artist.md`, `character-animation-lead.md`, `gameplay-feel-vfx.md`):** Exposure/ACES, Depth/Opaque textures, Subsurface Profiles, Hair anisotropic shading, WPO `Output Velocity`, and HDR emissive Bloom thresholds stay synchronized across lighting, materials, characters, and VFX.
5. **VR Comfort Override:** In VR profiles, `gameplay-feel-vfx.md` bans Screen Shake, Camera Lag, and Screen-Space Distortion; `lookdev-lighting-director.md` enforces 90+ FPS stereo budgets; `audio-immersion-architect.md` mandates HRTF/SOFA + world-locked Ambisonics.

---

## Progressive Disclosure Index

Load only the files needed for the current task—never dump all 233 files into context at once:

- **Agents (6):** `agents/{lookdev-lighting-director,environment-tech-artist,character-animation-lead,gameplay-feel-vfx,audio-immersion-architect,performance-qa-auditor}.md`
- **Domain References (18):**
  - LookDev (6): `references/{lighting,shadows-and-occlusion,reflections,ray-tracing-and-path-tracing,post-processing-and-camera,anti-aliasing-and-upscaling}.md`
  - Environment (6): `references/{atmosphere-and-sky,materials-and-surfaces,water,foliage-and-nature,geometry-and-detail,world-building}.md`
  - Character (1): `references/animation-and-characters.md`
  - VFX & Game Feel (3): `references/{vfx-and-physics,vfx-readability,game-feel}.md`
  - Audio (1): `references/audio-immersion.md`
  - Performance (1): `references/performance-and-qa.md`
- **Engine Profiles (18):** `references/{unreal,unity,godot}-{lookdev,environment,animation,vfx-feel,audio,performance}.md`
- **Tools (18):** `tools/{lookdev,environment,character,vfx-feel,audio,performance}-{game-type-filter,critique-rubric,blueprint}.md`

---

## Feel and Ambience Modules for 2D Games

Ready-made modules moved here from [game-asset-engineering-toolkit](https://github.com/mulosbron/game-asset-engineering-toolkit). Each one has a main reference, deeper notes, Python scripts that simulate and verify the numbers, and engine templates for Godot 4, Unity or custom engines. The Gameplay Feel, VFX & Physics agent owns all of them except atmospheric perspective and boids, which belong to the Environment Tech Artist.

- **Game feel audit** ([game-feel-audit](references/game-feel-audit.md)): Five-pillar audit, jump physics, coyote time and buffering simulation.
  Scripts: `scripts/feel_sim.py`, `scripts/game_feel_audit.py`, `scripts/game_feel_jump_physics.py`, `scripts/test_game_feel.py`.
  Templates: `tools/game-feel-coyote_buffer.gd`, `tools/game-feel-sample_audit.json`.
- **Hit feedback** ([hit-feedback](references/hit-feedback.md)): One hit() call for hit stop, flash, knockback, shake and sound.
  Notes: [engine-adapters](references/hit-feedback-engine-adapters.md), [integrator](references/hit-feedback-integrator.md), [pitfalls-checklist](references/hit-feedback-pitfalls-checklist.md), [spec](references/hit-feedback-spec.md), [tester](references/hit-feedback-tester.md), [tuner](references/hit-feedback-tuner.md).
  Scripts: `scripts/hit_feedback.py`, `scripts/hit_feel_reference.py`, `scripts/hit_feel_scaler.py`, `scripts/hit_feel_simulator.py`, `scripts/hit_feel_verifier.py`.
  Templates: `tools/hit-feedback-HitFeelManager.cs`, `tools/hit-feedback-HitFlash.shader`, `tools/hit-feedback-agent-integration-prompt.md`, `tools/hit-feedback-baseline_pixel_art_320x180.json`, `tools/hit-feedback-disabled_all_zero.json`, `tools/hit-feedback-heavy_greatsword_hit.json`, `tools/hit-feedback-hit_feel.gd`, `tools/hit-feedback-hit_feel_multi_hit.gd`, `tools/hit-feedback-hit_flash.gdshader`, `tools/hit-feedback-light_combo_hit.json`, `tools/hit-feedback-test_hit_feel.gd`.
- **VFX readability** ([vfx-readability](references/vfx-readability.md)): What the player sees first, importance tiers, hit area accuracy, value and color bands, shape and timing. Works for 2D and 3D.
  Scripts: `scripts/vfx_readability_audit.py`, `scripts/test_vfx_readability.py`.
  Templates: `tools/vfx-readability-example_kit.json`, `tools/vfx-readability-palettes.json`.
- **Platformer jump feel** ([platformer-jump-feel](references/platformer-jump-feel.md)): Nine jump mechanics: variable height, fast fall, apex hang, corner correction and more.
  Notes: [celeste-numbers](references/platformer-jump-feel-celeste-numbers.md), [jump-arc-tuning](references/platformer-jump-feel-jump-arc-tuning.md), [jump-forgiveness-windows](references/platformer-jump-feel-jump-forgiveness-windows.md), [jump-geometry-corrections](references/platformer-jump-feel-jump-geometry-corrections.md), [jump-juice-squash-dust](references/platformer-jump-feel-jump-juice-squash-dust.md), [pitfalls-checklist](references/platformer-jump-feel-pitfalls-checklist.md), [pseudocode-and-engines](references/platformer-jump-feel-pseudocode-and-engines.md), [verification-spec](references/platformer-jump-feel-verification-spec.md).
  Scripts: `scripts/jump_arc_simulator.py`, `scripts/jump_feel_project_inspector.py`, `scripts/jump_feel_scale_params.py`, `scripts/jump_param_scaler.py`, `scripts/platformer_jump_engine.py`, `scripts/verify_jump_feel.py`.
  Templates: `tools/platformer-jump-feel-JumpFeelDebugOverlay.cs`, `tools/platformer-jump-feel-PlatformerJumpController2D.cs`, `tools/platformer-jump-feel-all-nine-tricks.md`, `tools/platformer-jump-feel-jump_feel_debug_hud.gd`, `tools/platformer-jump-feel-per-trick-prompts.md`, `tools/platformer-jump-feel-platformer_jump_controller.gd`, `tools/platformer-jump-feel-test_jump_feel.gd`.
- **Platformer forgiveness** ([platformer-forgiveness](references/platformer-forgiveness.md)): Coyote time, jump buffering and corner correction with an audit.
  Notes: [algorithm-and-pitfalls](references/platformer-forgiveness-algorithm-and-pitfalls.md), [engine-mapping](references/platformer-forgiveness-engine-mapping.md), [guide](references/platformer-forgiveness-guide.md), [qa-audit](references/platformer-forgiveness-qa-audit.md).
  Scripts: `scripts/platformer_forgiveness.py`, `scripts/jump_forgiveness_controller_auditor.py`, `scripts/jump_forgiveness_reference.py`, `scripts/jump_forgiveness_tick_simulator.py`, `scripts/jump_forgiveness_tuning_calculator.py`.
  Templates: `tools/platformer-forgiveness-PlatformerJumpForgiveness2D.cs`, `tools/platformer-forgiveness-agent_implementation_prompt.md`, `tools/platformer-forgiveness-player.gd`, `tools/platformer-forgiveness-player_25d.gd`, `tools/platformer-forgiveness-test_jump_forgiveness.gd`.
- **Invincibility frames** ([invincibility-frames-2d](references/invincibility-frames-2d.md)): Fixed-tick i-frames, safe hurtboxes and 13 visual looks.
  Notes: [architecture-and-pitfalls](references/invincibility-frames-2d-architecture-and-pitfalls.md), [godot](references/invincibility-frames-2d-godot.md), [looks-catalog](references/invincibility-frames-2d-looks-catalog.md), [unity](references/invincibility-frames-2d-unity.md), [verification-checklist](references/invincibility-frames-2d-verification-checklist.md).
  Scripts: `scripts/iframe_simulator.py`, `scripts/iframes_spec.py`, `scripts/iframes_sprite_previewer.py`, `scripts/scaffold_iframes.py`, `scripts/test_iframes.py`.
  Templates: `tools/invincibility-frames-2d-IFrames.cs`, `tools/invincibility-frames-2d-IFrames.shader`, `tools/invincibility-frames-2d-IFramesExtras.cs`, `tools/invincibility-frames-2d-iframes.gd`, `tools/invincibility-frames-2d-iframes.gdshader`, `tools/invincibility-frames-2d-iframes_extras.gd`, `tools/invincibility-frames-2d-individual-look-prompts.md`, `tools/invincibility-frames-2d-master-agent-prompt.md`, `tools/invincibility-frames-2d-mcp_tool_schemas.json`.
- **2D camera follow** ([camera-follow-2d](references/camera-follow-2d.md)): Eight follow modes from locked to two targets, with Godot, Unity and custom code.
  Notes: [custom-engine-pseudocode](references/camera-follow-2d-custom-engine-pseudocode.md), [godot-guide](references/camera-follow-2d-godot-guide.md), [guide](references/camera-follow-2d-guide.md), [math-and-tuning](references/camera-follow-2d-math-and-tuning.md), [pitfalls-and-edge-cases](references/camera-follow-2d-pitfalls-and-edge-cases.md), [unity-cinemachine-guide](references/camera-follow-2d-unity-cinemachine-guide.md).
  Scripts: `scripts/camera_follow_2d.py`, `scripts/audit_project_camera.py`, `scripts/camera_follow_reference.py`, `scripts/scale_camera_params.py`, `scripts/verify_camera_sim.py`.
  Templates: `tools/camera-follow-2d-AimFocus.cs`, `tools/camera-follow-2d-CameraFollow2D.gd`, `tools/camera-follow-2d-CameraPoi.cs`, `tools/camera-follow-2d-LookAheadFocus.cs`, `tools/camera-follow-2d-PoiFocus.cs`, `tools/camera-follow-2d-RoomFocus.cs`, `tools/camera-follow-2d-agent-prompt-all-modes.md`, `tools/camera-follow-2d-camera_follow_2d.ts`, `tools/camera-follow-2d-mcp_tool_definitions.json`, `tools/camera-follow-2d-single-mode-prompts.md`.
- **Health bar feel** ([game-health-bar](references/game-health-bar.md)): Smooth drain, damage trail, shake, heal trail, colour ramp and low health pulse.
  Notes: [engine-patterns](references/game-health-bar-engine-patterns.md), [godot-health-bar](references/game-health-bar-godot-health-bar.md), [math-and-timings](references/game-health-bar-math-and-timings.md).
  Scripts: `scripts/verify_health_bar.py`.
- **Enemy death effects** ([game-enemy-death-effects](references/game-enemy-death-effects.md)): Six death effects with timings and a Godot shader.
  Notes: [godot-implementation](references/game-enemy-death-effects-godot-implementation.md), [multi-engine-guide](references/game-enemy-death-effects-multi-engine-guide.md), [timing-and-math](references/game-enemy-death-effects-timing-and-math.md).
  Scripts: `scripts/generate_death_config.py`, `scripts/verify_death_timings.py`.
  Templates: `tools/game-enemy-death-effects-death_presets.json`, `tools/game-enemy-death-effects-enemy_death.gd`, `tools/game-enemy-death-effects-enemy_death.gdshader`.
- **Atmospheric perspective** ([atmospheric-perspective](references/atmospheric-perspective.md)): Distance haze for 2D parallax and layered 2.5D scenes.
  Notes: [godot](references/atmospheric-perspective-godot.md), [unity](references/atmospheric-perspective-unity.md).
  Scripts: `scripts/atmospheric_perspective.py`.
  Templates: `tools/atmospheric-perspective-atmospheric_perspective.gdshader`, `tools/atmospheric-perspective-hazed_layer.gd`, `tools/atmospheric-perspective-layers.example.json`.
- **Boids flocking** ([boids-flocking](references/boids-flocking.md)): Birds and fish that flock, flee and face the right way.
  Notes: [engine-integration](references/boids-flocking-engine-integration.md), [parameters-and-math](references/boids-flocking-parameters-and-math.md), [pitfalls-and-debugging](references/boids-flocking-pitfalls-and-debugging.md), [sprite-animator](references/boids-flocking-sprite-animator.md), [sprite-specs-and-layering](references/boids-flocking-sprite-specs-and-layering.md).
  Scripts: `scripts/boids_generate_pixel_sprites.py`, `scripts/boids_quick_verify.py`, `scripts/boids_scale_params.py`, `scripts/boids_sim.py`, `scripts/boids_verify_benchmarks.py`.
  Templates: `tools/boids-flocking-BoidFacing2D.cs`, `tools/boids-flocking-BoidsConfig.cs`, `tools/boids-flocking-BoidsFlock2D.cs`, `tools/boids-flocking-boids-preview.html`, `tools/boids-flocking-facing.gd`, `tools/boids-flocking-fish_11px_atlas.json`, `tools/boids-flocking-fish_11px_sheet.png`, `tools/boids-flocking-flock.gd`, `tools/boids-flocking-lake_presets.gd`, `tools/boids-flocking-mcp_tool_schemas.json`, `tools/boids-flocking-play.gd`, `tools/boids-flocking-swallow_10px_atlas.json`, `tools/boids-flocking-swallow_10px_sheet.png`, `tools/boids-flocking-test_boids.gd`.

Run a module's verifier before and after changing its numbers, for example `python scripts/hit_feedback.py verify`, `python scripts/verify_jump_feel.py` or `python scripts/verify_camera_sim.py`. Most need only the standard library; preview and image scripts need `numpy` and `Pillow`.

---

## CLI Calculator Scripts (12 Standard-Library Python 3 Tools)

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
