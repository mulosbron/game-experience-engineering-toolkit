# Game Experience Engineering Toolkit

A modular, **6-agent AI engineering toolkit** (73 files) for auditing existing games (**Mode A**) and architecting new games from scratch (**Mode B**) across **Unreal Engine 5**, **Unity (URP/HDRP/Built-In)**, **Godot 4**, and custom engines.

Every specialist agent begins with a mandatory **Game Profile Intake** (Dimension, Camera/Genre, Art Style, Engine, Target Platform & FPS, Working Mode) and applies a strict **Game-Type Filter** so recommendations are tailored to the actual project, never bloated with out-of-scope or budget-breaking features.

---

## Architecture Overview

| # | Specialist Agent | Focus Area | Tools & Scripts |
|---|---|---|---|
| **1** | `agents/lookdev-lighting-director.md` | Lighting, Shadows, Reflections, Ray/Path Tracing, Post-Processing, AA & Upscaling | 6 domain refs, 3 engine profiles, 3 tools, 2 CLI scripts |
| **2** | `agents/environment-tech-artist.md` | Atmosphere/Sky, PBR Materials, Water, Foliage, Geometry/Nanite, World Building | 6 domain refs, 3 engine profiles, 3 tools, 2 CLI scripts |
| **3** | `agents/character-animation-lead.md` | Skeleton/DQS, IK/FBIK, Motion Matching, Root Motion, Ragdoll, Cloth, Groom, Facial, Eye/Skin | 1 domain ref (24 concepts), 3 engine profiles, 3 tools, 2 CLI scripts |
| **4** | `agents/gameplay-feel-vfx.md` | Niagara/VFX Graph, Flipbooks, Soft Particles, Fluids, Destruction, Physics, Hit Stop, Shake, Controls | 2 domain refs (29 concepts), 3 engine profiles, 3 tools, 2 CLI scripts |
| **5** | `agents/audio-immersion-architect.md` | Spatial Audio/HRTF, Occlusion/Diffraction, Reverb Zones, Convolution, Ambisonics, MetaSounds, Mixing | 1 domain ref (12 concepts), 3 engine profiles, 3 tools, 2 CLI scripts |
| **6** | `agents/performance-qa-auditor.md` | Frame Time/Profiling, LOD/Culling, Batching/Draw Calls, VRAM/Streaming, PSO Stutter, Final Veto Gate | 1 domain ref (11 concepts), 3 engine profiles, 3 tools, 2 CLI scripts |

**Veto Hierarchy:** `agents/performance-qa-auditor.md` holds final veto authority over the other 5 agents whenever a lighting, environment, character, VFX, or audio proposal exceeds the target platform's frame-time, VRAM, draw-call, or CPU/DSP budget.

---

## Quickstart

### Mode A: Audit an Existing Game
Provide your game profile alongside screenshots, profiler captures, or symptom descriptions:
> *"Audit our 3D TPS action game in Unreal Engine 5.5 targeting PS5 at 60 FPS (semi-realistic style). Footsteps sound repetitive, smoke cuts hard lines through walls, and frame time spikes to 22 ms during explosions."*

The orchestrator (`SKILL.md`) routes to `audio-immersion-architect`, `gameplay-feel-vfx`, and `performance-qa-auditor`, scores each domain out of 100 using its Critique Rubric, verifies numbers with the Python CLI scripts, and delivers prioritized engine-specific fixes.

### Mode B: Build a New Game from Scratch
Provide your target profile and request a full or domain-specific blueprint:
> *"Build a from-scratch character, game feel, and audio blueprint for a 2D pixel-art platformer in Godot 4.4 targeting PC & Switch at 60 FPS."*

Each agent runs its Game-Type Filter first (automatically stripping 3D-only tech like Groom, DQS, 3D Fluids, and Convolution Reverb), fills out its 8-stage Blueprint, binds exact Godot 4 settings, and outputs calibrated baseline numbers.

---

## Directory Structure (228 Files)

```text
game-experience-engineering-toolkit/
├── README.md
├── SKILL.md
├── agents/
│   ├── audio-immersion-architect.md
│   ├── character-animation-lead.md
│   ├── environment-tech-artist.md
│   ├── gameplay-feel-vfx.md
│   ├── lookdev-lighting-director.md
│   └── performance-qa-auditor.md
├── references/
│   ├── animation-and-characters.md
│   ├── anti-aliasing-and-upscaling.md
│   ├── atmosphere-and-sky.md
│   ├── atmospheric-perspective-godot.md
│   ├── atmospheric-perspective-unity.md
│   ├── atmospheric-perspective.md
│   ├── audio-immersion.md
│   ├── boids-flocking-engine-integration.md
│   ├── boids-flocking-parameters-and-math.md
│   ├── boids-flocking-pitfalls-and-debugging.md
│   ├── boids-flocking-sprite-animator.md
│   ├── boids-flocking-sprite-specs-and-layering.md
│   ├── boids-flocking.md
│   ├── camera-follow-2d-custom-engine-pseudocode.md
│   ├── camera-follow-2d-godot-guide.md
│   ├── camera-follow-2d-guide.md
│   ├── camera-follow-2d-math-and-tuning.md
│   ├── camera-follow-2d-pitfalls-and-edge-cases.md
│   ├── camera-follow-2d-unity-cinemachine-guide.md
│   ├── camera-follow-2d.md
│   ├── foliage-and-nature.md
│   ├── game-enemy-death-effects-godot-implementation.md
│   ├── game-enemy-death-effects-multi-engine-guide.md
│   ├── game-enemy-death-effects-timing-and-math.md
│   ├── game-enemy-death-effects.md
│   ├── game-feel-audit.md
│   ├── game-feel.md
│   ├── game-health-bar-engine-patterns.md
│   ├── game-health-bar-godot-health-bar.md
│   ├── game-health-bar-math-and-timings.md
│   ├── game-health-bar.md
│   ├── geometry-and-detail.md
│   ├── godot-animation.md
│   ├── godot-audio.md
│   ├── godot-environment.md
│   ├── godot-lookdev.md
│   ├── godot-performance.md
│   ├── godot-vfx-feel.md
│   ├── hit-feedback-engine-adapters.md
│   ├── hit-feedback-integrator.md
│   ├── hit-feedback-pitfalls-checklist.md
│   ├── hit-feedback-spec.md
│   ├── hit-feedback-tester.md
│   ├── hit-feedback-tuner.md
│   ├── hit-feedback.md
│   ├── invincibility-frames-2d-architecture-and-pitfalls.md
│   ├── invincibility-frames-2d-godot.md
│   ├── invincibility-frames-2d-looks-catalog.md
│   ├── invincibility-frames-2d-unity.md
│   ├── invincibility-frames-2d-verification-checklist.md
│   ├── invincibility-frames-2d.md
│   ├── lighting.md
│   ├── materials-and-surfaces.md
│   ├── performance-and-qa.md
│   ├── platformer-forgiveness-algorithm-and-pitfalls.md
│   ├── platformer-forgiveness-engine-mapping.md
│   ├── platformer-forgiveness-guide.md
│   ├── platformer-forgiveness-qa-audit.md
│   ├── platformer-forgiveness.md
│   ├── platformer-jump-feel-celeste-numbers.md
│   ├── platformer-jump-feel-jump-arc-tuning.md
│   ├── platformer-jump-feel-jump-forgiveness-windows.md
│   ├── platformer-jump-feel-jump-geometry-corrections.md
│   ├── platformer-jump-feel-jump-juice-squash-dust.md
│   ├── platformer-jump-feel-pitfalls-checklist.md
│   ├── platformer-jump-feel-pseudocode-and-engines.md
│   ├── platformer-jump-feel-verification-spec.md
│   ├── platformer-jump-feel.md
│   ├── post-processing-and-camera.md
│   ├── ray-tracing-and-path-tracing.md
│   ├── reflections.md
│   ├── shadows-and-occlusion.md
│   ├── unity-animation.md
│   ├── unity-audio.md
│   ├── unity-environment.md
│   ├── unity-lookdev.md
│   ├── unity-performance.md
│   ├── unity-vfx-feel.md
│   ├── unreal-animation.md
│   ├── unreal-audio.md
│   ├── unreal-environment.md
│   ├── unreal-lookdev.md
│   ├── unreal-performance.md
│   ├── unreal-vfx-feel.md
│   ├── vfx-and-physics.md
│   ├── water.md
│   └── world-building.md
├── scripts/
│   ├── animation_budget_calc.py
│   ├── atmospheric_perspective.py
│   ├── audio_acoustics_calc.py
│   ├── audio_voice_budget_calc.py
│   ├── audit_project_camera.py
│   ├── boids_generate_pixel_sprites.py
│   ├── boids_quick_verify.py
│   ├── boids_scale_params.py
│   ├── boids_sim.py
│   ├── boids_verify_benchmarks.py
│   ├── camera_follow_2d.py
│   ├── camera_follow_reference.py
│   ├── feel_sim.py
│   ├── frame_budget_auditor.py
│   ├── game_feel_audit.py
│   ├── game_feel_jump_physics.py
│   ├── game_feel_timing_calc.py
│   ├── generate_death_config.py
│   ├── hit_feedback.py
│   ├── hit_feel_reference.py
│   ├── hit_feel_scaler.py
│   ├── hit_feel_simulator.py
│   ├── hit_feel_verifier.py
│   ├── iframe_simulator.py
│   ├── iframes_spec.py
│   ├── iframes_sprite_previewer.py
│   ├── jump_arc_simulator.py
│   ├── jump_feel_project_inspector.py
│   ├── jump_feel_scale_params.py
│   ├── jump_forgiveness_controller_auditor.py
│   ├── jump_forgiveness_reference.py
│   ├── jump_forgiveness_tick_simulator.py
│   ├── jump_forgiveness_tuning_calculator.py
│   ├── jump_param_scaler.py
│   ├── landscape_streaming_calc.py
│   ├── lookdev_frame_budget_calc.py
│   ├── pbl_exposure_calc.py
│   ├── platformer_forgiveness.py
│   ├── platformer_jump_engine.py
│   ├── scaffold_iframes.py
│   ├── scale_camera_params.py
│   ├── spring_damper_calc.py
│   ├── test_game_feel.py
│   ├── test_iframes.py
│   ├── texel_density_calc.py
│   ├── verify_camera_sim.py
│   ├── verify_death_timings.py
│   ├── verify_health_bar.py
│   ├── verify_jump_feel.py
│   ├── vfx_physics_budget_calc.py
│   └── vram_streaming_drawcall_calc.py
└── tools/
    ├── atmospheric-perspective-atmospheric_perspective.gdshader
    ├── atmospheric-perspective-hazed_layer.gd
    ├── atmospheric-perspective-layers.example.json
    ├── audio-blueprint.md
    ├── audio-critique-rubric.md
    ├── audio-game-type-filter.md
    ├── boids-flocking-BoidFacing2D.cs
    ├── boids-flocking-BoidsConfig.cs
    ├── boids-flocking-BoidsFlock2D.cs
    ├── boids-flocking-boids-preview.html
    ├── boids-flocking-facing.gd
    ├── boids-flocking-fish_11px_atlas.json
    ├── boids-flocking-fish_11px_sheet.png
    ├── boids-flocking-flock.gd
    ├── boids-flocking-lake_presets.gd
    ├── boids-flocking-mcp_tool_schemas.json
    ├── boids-flocking-play.gd
    ├── boids-flocking-swallow_10px_atlas.json
    ├── boids-flocking-swallow_10px_sheet.png
    ├── boids-flocking-test_boids.gd
    ├── camera-follow-2d-AimFocus.cs
    ├── camera-follow-2d-CameraFollow2D.gd
    ├── camera-follow-2d-CameraPoi.cs
    ├── camera-follow-2d-LookAheadFocus.cs
    ├── camera-follow-2d-PoiFocus.cs
    ├── camera-follow-2d-RoomFocus.cs
    ├── camera-follow-2d-agent-prompt-all-modes.md
    ├── camera-follow-2d-camera_follow_2d.ts
    ├── camera-follow-2d-mcp_tool_definitions.json
    ├── camera-follow-2d-single-mode-prompts.md
    ├── character-blueprint.md
    ├── character-critique-rubric.md
    ├── character-game-type-filter.md
    ├── environment-blueprint.md
    ├── environment-critique-rubric.md
    ├── environment-game-type-filter.md
    ├── game-enemy-death-effects-death_presets.json
    ├── game-enemy-death-effects-enemy_death.gd
    ├── game-enemy-death-effects-enemy_death.gdshader
    ├── game-feel-coyote_buffer.gd
    ├── game-feel-sample_audit.json
    ├── hit-feedback-HitFeelManager.cs
    ├── hit-feedback-HitFlash.shader
    ├── hit-feedback-agent-integration-prompt.md
    ├── hit-feedback-baseline_pixel_art_320x180.json
    ├── hit-feedback-disabled_all_zero.json
    ├── hit-feedback-heavy_greatsword_hit.json
    ├── hit-feedback-hit_feel.gd
    ├── hit-feedback-hit_feel_multi_hit.gd
    ├── hit-feedback-hit_flash.gdshader
    ├── hit-feedback-light_combo_hit.json
    ├── hit-feedback-test_hit_feel.gd
    ├── invincibility-frames-2d-IFrames.cs
    ├── invincibility-frames-2d-IFrames.shader
    ├── invincibility-frames-2d-IFramesExtras.cs
    ├── invincibility-frames-2d-iframes.gd
    ├── invincibility-frames-2d-iframes.gdshader
    ├── invincibility-frames-2d-iframes_extras.gd
    ├── invincibility-frames-2d-individual-look-prompts.md
    ├── invincibility-frames-2d-master-agent-prompt.md
    ├── invincibility-frames-2d-mcp_tool_schemas.json
    ├── lookdev-blueprint.md
    ├── lookdev-critique-rubric.md
    ├── lookdev-game-type-filter.md
    ├── performance-blueprint.md
    ├── performance-critique-rubric.md
    ├── performance-game-type-filter.md
    ├── platformer-forgiveness-PlatformerJumpForgiveness2D.cs
    ├── platformer-forgiveness-agent_implementation_prompt.md
    ├── platformer-forgiveness-player.gd
    ├── platformer-forgiveness-player_25d.gd
    ├── platformer-forgiveness-test_jump_forgiveness.gd
    ├── platformer-jump-feel-JumpFeelDebugOverlay.cs
    ├── platformer-jump-feel-PlatformerJumpController2D.cs
    ├── platformer-jump-feel-all-nine-tricks.md
    ├── platformer-jump-feel-jump_feel_debug_hud.gd
    ├── platformer-jump-feel-per-trick-prompts.md
    ├── platformer-jump-feel-platformer_jump_controller.gd
    ├── platformer-jump-feel-test_jump_feel.gd
    ├── vfx-feel-blueprint.md
    ├── vfx-feel-critique-rubric.md
    └── vfx-feel-game-type-filter.md
```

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

## Engine Support Matrix

| Engine | Rendering / LookDev | Environment | Character & Anim | VFX, Physics & Feel | Audio | Performance & QA |
|---|---|---|---|---|---|---|
| **Unreal Engine 5 (5.3–5.7+)** | Lumen, VSM, TSR, ACES, Path Tracer | Sky Atmosphere, Nanite, SingleLayerWater, World Partition | Control Rig, GASP/MM, Locomotor, Physics Control, Chaos Cloth, Groom | Niagara, Effect Types, Chaos Destruction, Enhanced Input | MetaSounds, Quartz, Convolution Submix, Wwise Spatial Audio | Unreal Insights, PSO Precaching, `stat` CVars, Nanite/Lumen stats |
| **Unity (2022 LTS / Unity 6)** | URP/HDRP, APV, FSR/DLSS, Post-Processing | HDRP Water/Clouds, Shader Graph, Terrain/GPU Resident Drawer | Humanoid Avatar, Animation Rigging, Playables, HDRP Eye/Skin/Hair | VFX Graph, Shuriken, Single-Shader Atlas, Cinemachine, New Input | AudioMixer, Steam Audio/SOFA, Wwise, FMOD Studio, Native DSP | Unity Profiler, Frame Debugger, SRP Batcher, Shader Warmup |
| **Godot 4 (4.3–4.6+)** | SDFGI/VoxelGI, Forward+/Mobile, AgX, FSR2 | Volumetric Fog, Spatial Shaders, MultiMesh, Occluder3D | Godot 4.6 `TwoBoneIK3D`/`FABRIK3D`, `AnimationTree`, Jolt Active Ragdoll | `GPUParticles3D`, `Proximity Fade`, Jolt Model Swap, Tweens | `AudioBusLayout`, `Area3D` Reverb, `AudioStreamInteractive`, GDExtensions | Visual Profiler, `Display Overdraw`, Orphan Nodes, Jolt Physics |

---

## CLI Calculator Scripts

All 12 scripts require **Python 3.8+ (standard library only)** and support `--help` and `--json`:

```bash
# 1. LookDev frame budget & EV100 exposure
python3 scripts/lookdev_frame_budget_calc.py --platform console --fps 60 --gi gi_lumen_std --shadows shadow_vsm --aa aa_tsr_dlss_fsr
python3 scripts/pbl_exposure_calc.py preset noon

# 2. Environment texel density & world streaming
python3 scripts/texel_density_calc.py --camera fps --world-size-m 2.0 --target-td 1024 --json
python3 scripts/landscape_streaming_calc.py --target-km 4.0 --cell-size-m 256 --loading-range-m 512

# 3. Character bone/simulation budget & spring-damper math
python3 scripts/animation_budget_calc.py --platform console --fps 60 --heroes 1 --npcs 15 --cloth --motion-matching
python3 scripts/spring_damper_calc.py --preset active_ragdoll --tick-rate 60

# 4. Game feel timing/jump math & VFX/physics budget
python3 scripts/game_feel_timing_calc.py --genre platformer --fps 60 --jump-height 3.5 --time-to-apex 0.38
python3 scripts/vfx_physics_budget_calc.py --platform console_mid_pc --fps 60 --cpu-particles 800 --gpu-particles 25000 --debris 45

# 5. Audio acoustics/Doppler/BPM & voice/DSP budget
python3 scripts/audio_acoustics_calc.py --room-dim 14 --source-speed 35 --material concrete --bpm 140
python3 scripts/audio_voice_budget_calc.py --platform console_mid_pc --adpcm-voices 32 --vorbis-voices 12 --hrtf-voices 16

# 6. Cross-agent frame-time audit & VRAM/streaming/draw-call check
python3 scripts/frame_budget_auditor.py --target-fps 60 --game-ms 10.5 --draw-ms 11.2 --gpu-busy-ms 14.8 --p1-low-ms 18.5
python3 scripts/vram_streaming_drawcall_calc.py --platform console --material-sets 120 --draw-calls 2100 --pool-size-mib 4096
```
