> **Parent Agent:** `agents/audio-immersion-architect.md`  
> **Usage:** Mode B (Build from Scratch). An 8-stage roadmap to build clean, scalable, CPU/RAM-friendly spatial audio, acoustics, adaptive music, and dynamic mixing from day one.

---

# Audio & Immersion — From-Scratch Blueprint (8 Stages)

## Stage 1 — Profile Lock, Middleware Choice & Budget Ceiling
1. Lock the 7-parameter Game Profile (`Dimension`, `Camera/Genre`, `Engine + Middleware`, `Playback Target`, `Platform`, `Scale`, `Mode B`).
2. Strip all `❌ DO NOT USE / SKIP` technologies upfront using `tools/audio-game-type-filter.md`.
3. Load the matching engine profile (`unreal-audio.md`, `unity-audio.md`, or `godot-audio.md`).
4. Run `scripts/audio_voice_budget_calc.py` and `scripts/audio_acoustics_calc.py` to set `Max Real Voices`, CPU/RAM ceilings, Early/Late windows, and BPM/Doppler baselines.

## Stage 2 — Bus Hierarchy, VCAs & Dynamic Mixing Skeleton
*Build the mix backbone before importing a single SFX:*
1. Create `Dialogue`, `SFX`, `Ambience`, `Music`, and `UI` buses under `Master Bus`, plus shared reverb Aux/Return/Submix buses (`Reverb_Small`, `Reverb_Large`, `Reverb_Cave`).
2. Wire user settings volume sliders to `VCAs` / group controls.
3. **Auto-Ducking:** Configure sidechain compression / ducking to lower `Music` and `Ambience` by `-3` to `-6 dB` during dialogue or major explosions.
4. **State Mixing:** Author **Snapshots / States / Sound Mix Modifiers** for `Normal`, `Underwater` (LPF + heavy reverb), `LowHealth`, and `PauseMenu`.

## Stage 3 — Spatial Audio, Attenuation & HRTF Setup
1. Enable HRTF / Binaural spatialization (Steam Audio + SOFA, Resonance, or Wwise/FMOD binaural) for 3D/VR projects.
2. Create standardized Attenuation presets (`Small_SFX`, `Medium_Voice`, `Large_Explosion`, `Ambience`) with `Natural Sound` falloff, tight `Max Distance`, `3D Stereo Spread`, and distance-based **Air Absorption** LPF curves.
3. Configure Concurrency / Voice Priority rules (dialogue and player weapons highest; distant ambience demotes to Virtual Voices).

## Stage 4 — Occlusion / Obstruction & Diffraction Layer
1. **Simple / Mobile:** Source-to-listener raycast (`0.15–0.3s` interval, exclude Player capsule in `LayerMask`) driving object-scoped (`gameObject`) RTPC/LPF with interpolation.
2. **Mid / 3D:** Spline/navmesh path length / `Max Attenuation` (`1.5x` direct-line fallback) + material transmission loss (wood vs. concrete).
3. **AAA / Wwise Spatial Audio:** Simplified box proxy `Surface Reflectors`, `Primary Rays = 35/frame`, `Movement Threshold = 25 cm`, `Diffraction Order = 1–2`, terminating Transmission/Diffraction curves at `-inf dB` at `100%`.

## Stage 5 — Reverb Zones, Portals, Early/Late & Convolution Reverb
1. **Closed Rooms:** `Rooms` + `Portals` at doorways/windows (space-based transition; widen portal depth if transitions feel abrupt).
2. **Open / Semi-Open Transitions:** Portal-free `Reverb Zones` (`Parent Room` + `Transition Region Width` + opaque/transparent surface separation).
3. **Priority Rule:** Nested spaces assign highest `Priority` to the smallest interior (`0 -> 1 -> 2 -> 3`); set `Max Emitter Room Aux Sends = 3` for adjacent room excitation.
4. **Early vs. Late & Convolution:** Use Early Reflections (`50–80 ms`) to ground dry sounds and restrained Late Reflections for depth. On realistic spaces, attach `Compression Quality = 100` + `True Stereo` Convolution Reverb IRs strictly on shared Submix/Aux Buses.

## Stage 6 — Ambient Soundscapes, Ambisonics, Footsteps & Doppler
1. **Ambient Soundscapes:** World-locked **Ambisonics / Volumetric Room Tone** bed (3D/VR) + randomized **Scatterer** for point details (birds, wind gusts, distant city).
2. **Footstep Surface Detection:** Share `Physical Material / Surface Type` table with `agents/environment-tech-artist.md`; use `AnimNotify` for low-clip sets or **Trace-Based** (`foot_r`/`foot_l` `Sphere Trace` + `hasTouched` + `OnLanded`) for Motion Matching. Stock `6–9+` normalized (`-3 dB`) clips/surface + **Shuffle** + `±1` semitone + `0.6–1.0` gain + wired `On Finished`.
3. **Doppler Effect:** Enable `Scale = 0.5–1.0` strictly on fast vehicles/projectiles/rockets; zero velocity vectors on camera/player teleport.

## Stage 7 — Adaptive Music & Procedural Audio
1. **Adaptive Music:** Self-crossfading ambient loops + Horizontal transitions (`Transition Region`, `Tempo Marker`) + Vertical layering (e.g., Stealth <-> Combat or 4-tier `Player Health` switch on **`Next Beat` + `0.5s` symmetric crossfade**).
2. **Procedural Audio:** Build continuous wind, rain, engines, or generative music with UE5 **MetaSounds + Presets + Quartz Clock** (`Seed + Counter + MIDI Scale Quantizer`, `seed + 1` across layers) or Unity C++ Native DSP Plugins (`std::atomic` + denormal guards).

## Stage 8 — Codecs, Streaming, Bank Management & QA Lock
1. **Codecs & Streaming:** Short frequent SFX -> `ADPCM / PCM`; long music, ambience, and dialogue -> **`Vorbis / Opus (Streaming)`** (never decompressed into RAM).
2. **Banks & Warm-Up:** Load FMOD/Wwise banks per level; enable UE5 `au.StreamCaching.Enable=1` + `au.MetaSound.EnableAsyncGraphBuilding=1`.
3. **Profiling & Veto Sign-Off:** Verify zero clipping (`<= 0 dB`), voice limits, CPU share (`<= 1` core), and zero orphan voice leaks in `stat Audio` / Wwise `F12` / Unity Audio Profiler / Godot `Monitors -> Audio`, then submit to `agents/performance-qa-auditor.md`.
