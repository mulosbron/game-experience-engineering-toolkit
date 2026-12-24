# Game Experience Engineering Toolkit

Helps you make a game look, feel, sound and run better, in Unreal Engine 5, Unity, Godot 4 or your own engine.

It asks about your game first: 2D or 3D, genre, art style, engine and target frame rate. Then it removes every technique that does not fit, so a pixel platformer never gets ray tracing advice.

## Try asking

- "Hits in my 2D action game feel like wet paper. Fix it in Godot 4."
- "Audit our third-person game in Unreal 5.5 for PS5 at 60 FPS. Smoke cuts hard lines through walls and explosions spike to 22 ms."
- "Players say they died outside the circle. Check whether our effects match their hit areas."
- "Plan the character, game feel and audio for a pixel-art platformer on PC and Switch."
- "Our Unity scene looks flat. What should change in the lighting?"

## Install

```bash
git clone https://github.com/mulosbron/game-experience-engineering-toolkit ~/.claude/skills/game-experience-engineering-toolkit
```

This is the Claude Code skills folder. For another agent that reads `SKILL.md`, clone into its skills folder instead. Then describe your task in plain language: [SKILL.md](SKILL.md) picks the mode and the agents.

## Modes

| Mode | Use it when | You get |
|---|---|---|
| **A: Audit** | You have a game, a clip or profiler data | A score out of 100 per area and the most important fixes with exact engine settings |
| **B: Build** | You are starting a game or a system | A blueprint with engine settings, numbers and budgets |

## Agents

| Agent | Use it for |
|---|---|
| [lookdev-lighting-director](agents/lookdev-lighting-director.md) | Lighting, shadows, reflections, ray tracing, post-processing and upscaling |
| [environment-tech-artist](agents/environment-tech-artist.md) | Sky, materials, water, foliage, geometry and world building |
| [character-animation-lead](agents/character-animation-lead.md) | Rigs, IK, motion matching, ragdolls, cloth, hair and faces |
| [gameplay-feel-vfx](agents/gameplay-feel-vfx.md) | Effects, physics, hit stop, camera, jump feel and controls |
| [audio-immersion-architect](agents/audio-immersion-architect.md) | Spatial audio, reverb, adaptive music, mixing and footsteps |
| [performance-qa-auditor](agents/performance-qa-auditor.md) | Frame time, memory, draw calls and stutter. Can veto any proposal that breaks the budget |

## What's inside

| Folder | Contents |
|---|---|
| `agents/` | Six specialist prompts |
| `references/` | Domain guides, engine profiles for Unreal, Unity and Godot, and the modules below |
| `scripts/` | Budget calculators, simulators and verifiers |
| `tools/` | Filters, scoring rubrics, blueprints and ready-made engine code |

## References

| Topic | Guides |
|---|---|
| Visuals | [lighting](references/lighting.md), [shadows-and-occlusion](references/shadows-and-occlusion.md), [reflections](references/reflections.md), [ray-tracing-and-path-tracing](references/ray-tracing-and-path-tracing.md), [post-processing-and-camera](references/post-processing-and-camera.md), [anti-aliasing-and-upscaling](references/anti-aliasing-and-upscaling.md) |
| Environment | [atmosphere-and-sky](references/atmosphere-and-sky.md), [materials-and-surfaces](references/materials-and-surfaces.md), [water](references/water.md), [foliage-and-nature](references/foliage-and-nature.md), [geometry-and-detail](references/geometry-and-detail.md), [world-building](references/world-building.md) |
| Characters | [animation-and-characters](references/animation-and-characters.md) |
| Effects and feel | [vfx-and-physics](references/vfx-and-physics.md), [vfx-readability](references/vfx-readability.md), [game-feel](references/game-feel.md) |
| Audio and performance | [audio-immersion](references/audio-immersion.md), [performance-and-qa](references/performance-and-qa.md) |
| Unreal Engine 5 | [unreal-lookdev](references/unreal-lookdev.md), [unreal-environment](references/unreal-environment.md), [unreal-animation](references/unreal-animation.md), [unreal-vfx-feel](references/unreal-vfx-feel.md), [unreal-audio](references/unreal-audio.md), [unreal-performance](references/unreal-performance.md) |
| Unity | [unity-lookdev](references/unity-lookdev.md), [unity-environment](references/unity-environment.md), [unity-animation](references/unity-animation.md), [unity-vfx-feel](references/unity-vfx-feel.md), [unity-audio](references/unity-audio.md), [unity-performance](references/unity-performance.md) |
| Godot 4 | [godot-lookdev](references/godot-lookdev.md), [godot-environment](references/godot-environment.md), [godot-animation](references/godot-animation.md), [godot-vfx-feel](references/godot-vfx-feel.md), [godot-audio](references/godot-audio.md), [godot-performance](references/godot-performance.md) |

## Ready-made modules

Each module has a guide, scripts that check the numbers, and in most cases engine code. [SKILL.md](SKILL.md) lists every file.

| Module | What it gives you |
|---|---|
| [Game feel audit](references/game-feel-audit.md) | A five-part check of how a game feels to control |
| [Hit feedback](references/hit-feedback.md) | One call for hit stop, flash, knockback, shake and sound |
| [VFX readability](references/vfx-readability.md) | Effects players can read: focus, importance, hit areas, color and timing |
| [Platformer jump feel](references/platformer-jump-feel.md) | Nine jump mechanics, from variable height to corner correction |
| [Platformer forgiveness](references/platformer-forgiveness.md) | Coyote time, jump buffering and corner correction |
| [Invincibility frames](references/invincibility-frames-2d.md) | Safe timing after a hit and 13 visual styles |
| [2D camera follow](references/camera-follow-2d.md) | Eight camera modes, from locked to two targets |
| [Health bars](references/game-health-bar.md) | Smooth drain, damage trail, shake and low health pulse |
| [Enemy deaths](references/game-enemy-death-effects.md) | Six death effects with timings and a Godot shader |
| [Atmospheric perspective](references/atmospheric-perspective.md) | Distance haze for 2D and 2.5D scenes |
| [Flocking](references/boids-flocking.md) | Birds and fish that flock, flee and face the right way |

## Scripts

Most scripts need only the standard library and support `--help`. Examples:

```bash
# frame budget and exposure
python scripts/lookdev_frame_budget_calc.py --platform console --fps 60 --gi gi_lumen_std --shadows shadow_vsm --aa aa_tsr_dlss_fsr
python scripts/pbl_exposure_calc.py preset noon

# environment
python scripts/texel_density_calc.py --camera fps --world-size-m 2.0 --target-td 1024 --json
python scripts/landscape_streaming_calc.py --target-km 4.0 --cell-size-m 256 --loading-range-m 512

# characters
python scripts/animation_budget_calc.py --platform console --fps 60 --heroes 1 --npcs 15 --cloth --motion-matching
python scripts/spring_damper_calc.py --preset active_ragdoll --tick-rate 60

# game feel and effects
python scripts/game_feel_timing_calc.py --genre platformer --fps 60 --jump-height 3.5 --time-to-apex 0.38
python scripts/vfx_physics_budget_calc.py --platform console_mid_pc --fps 60 --cpu-particles 800 --gpu-particles 25000 --debris 45
python scripts/vfx_readability_audit.py kit tools/vfx-readability-example_kit.json
python scripts/hit_feedback.py verify

# audio
python scripts/audio_acoustics_calc.py --room-dim 14 --source-speed 35 --material concrete --bpm 140
python scripts/audio_voice_budget_calc.py --platform console_mid_pc --adpcm-voices 32 --vorbis-voices 12 --hrtf-voices 16

# whole frame
python scripts/frame_budget_auditor.py --target-fps 60 --game-ms 10.5 --draw-ms 11.2 --gpu-busy-ms 14.8 --p1-low-ms 18.5
python scripts/vram_streaming_drawcall_calc.py --platform console --material-sets 120 --draw-calls 2100 --pool-size-mib 4096
```

## Requirements

- Python 3.8 or newer. Preview and image scripts also need `numpy` and `Pillow`.
- Unreal Engine 5, Unity 2022 LTS or newer, or Godot 4 to use the engine code and settings.

## Limits

- Calculators estimate budgets from typical costs. Profile on the target device before you decide.
- Engine settings change between versions. Check them against your version.
- A passing verifier means the numbers are consistent. Whether it feels good is decided by playing.

## Related toolkits

- [game-asset-engineering-toolkit](https://github.com/mulosbron/game-asset-engineering-toolkit): pixel art, sprites and 3D game assets
- [procedural-world-engineering-toolkit](https://github.com/mulosbron/procedural-world-engineering-toolkit): world generation, maps, tiles and levels
- [card-game-design-toolkit](https://github.com/mulosbron/card-game-design-toolkit): commercial card games and deckbuilders

## Credits

VFX readability rules are summarized from the League of Legends VFX Style Guide by Riot Games (2017).
