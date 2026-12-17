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

## Directory Structure (73 Files)

```text
game-experience-engineering-toolkit/
├── SKILL.md
├── README.md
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
│   ├── audio-immersion.md
│   ├── foliage-and-nature.md
│   ├── game-feel.md
│   ├── geometry-and-detail.md
│   ├── lighting.md
│   ├── materials-and-surfaces.md
│   ├── performance-and-qa.md
│   ├── post-processing-and-camera.md
│   ├── ray-tracing-and-path-tracing.md
│   ├── reflections.md
│   ├── shadows-and-occlusion.md
│   ├── vfx-and-physics.md
│   ├── water.md
│   ├── world-building.md
│   └── engine-profiles/
│       ├── godot-animation.md
│       ├── godot-audio.md
│       ├── godot-environment.md
│       ├── godot-lookdev.md
│       ├── godot-performance.md
│       ├── godot-vfx-feel.md
│       ├── unity-animation.md
│       ├── unity-audio.md
│       ├── unity-environment.md
│       ├── unity-lookdev.md
│       ├── unity-performance.md
│       ├── unity-vfx-feel.md
│       ├── unreal-animation.md
│       ├── unreal-audio.md
│       ├── unreal-environment.md
│       ├── unreal-lookdev.md
│       ├── unreal-performance.md
│       └── unreal-vfx-feel.md
├── tools/
│   ├── audio-blueprint.md
│   ├── audio-critique-rubric.md
│   ├── audio-game-type-filter.md
│   ├── character-blueprint.md
│   ├── character-critique-rubric.md
│   ├── character-game-type-filter.md
│   ├── environment-blueprint.md
│   ├── environment-critique-rubric.md
│   ├── environment-game-type-filter.md
│   ├── lookdev-blueprint.md
│   ├── lookdev-critique-rubric.md
│   ├── lookdev-game-type-filter.md
│   ├── performance-blueprint.md
│   ├── performance-critique-rubric.md
│   ├── performance-game-type-filter.md
│   ├── vfx-feel-blueprint.md
│   ├── vfx-feel-critique-rubric.md
│   └── vfx-feel-game-type-filter.md
└── scripts/
    ├── animation_budget_calc.py
    ├── audio_acoustics_calc.py
    ├── audio_voice_budget_calc.py
    ├── frame_budget_auditor.py
    ├── game_feel_timing_calc.py
    ├── landscape_streaming_calc.py
    ├── lookdev_frame_budget_calc.py
    ├── pbl_exposure_calc.py
    ├── spring_damper_calc.py
    ├── texel_density_calc.py
    ├── vfx_physics_budget_calc.py
    └── vram_streaming_drawcall_calc.py
```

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
