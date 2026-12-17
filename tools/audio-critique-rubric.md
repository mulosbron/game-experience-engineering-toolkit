> **Parent Agent:** `agents/audio-immersion-architect.md`  
> **Usage:** Mode A (Evaluate Existing Game's Audio & Acoustic Quality). Score each criterion `0–10`; report total as `X / 100`. Criteria marked `❌ DO NOT USE / SKIP` in the game-type filter are scored neutrally (`8–10`) and noted.

---

# Audio & Immersion — 100-Point Critique Rubric

## 1. 10-Criterion Scoring Matrix

| # | Criterion | 0–3 Critical Failure | 4–6 Mediocre / Artificial | 7–10 Production Quality | Reference |
|---|---|---|---|---|---|
| **1** | **Spatial Audio & HRTF Localization** | 3D sounds feel flat stereo with no distance/elevation cues; unbounded attenuation creates audio clutter | Basic panning and rolloff exist, but missing Air Absorption or unnatural near/far spread | Crisp 3D direction/elevation (HRTF/Binaural in 3D/VR), `Natural Sound` attenuation, Air Absorption, and clean voice priority | `references/audio-immersion.md` (1.A) |
| **2** | **Occlusion / Obstruction & Diffraction** | Sounds behind walls aren't muffled, or snap abruptly (`0/100` binary); player capsule blocks its own raycast | Raycast + LPF exists, but lacks wall thickness/material nuance or sounds unnatural around corners | Smoothly interpolated (`0.15–0.3s` RTPC/float) path/thickness occlusion, material distinction (wood vs. concrete), and controlled Diffraction (`Order 1–2`) | `references/audio-immersion.md` (1.B) |
| **3** | **Reverb Zones, Portals & Early/Late Balance** | Reverb snaps abruptly between rooms, priorities clash, or long Late Reflection tails drown the mix in soup | Room reverbs exist, but rely on artificial time-based fades; Early Reflections neglected | Space-based portal & `Transition Region Width` transitions, correct nested `Priority` (`0->1->2->3`), balanced Early (`50–80 ms`) + restrained Late | `references/audio-immersion.md` (1.C) |
| **4** | **Convolution Reverb & Ambisonics Usage** | Separate Convolution Reverb per sound (CPU collapse) or 3D/VR ambience rotates with the player's head | Convolution/Ambisonics present, but IR is over-compressed or True Stereo is OFF | Shared Submix/Aux Bus with `Quality=100` + `True Stereo` IR; world-locked Ambisonics / Volumetric Room Tone in 3D/VR | `references/audio-immersion.md` (1.C) |
| **5** | **Dynamic Mixing (Buses, VCAs, Ducking, Snapshots)** | Everything routes straight to `Master`; explosions/music drown out dialogue; digital clipping above `0 dB` | Basic groups exist, but missing auto-ducking or state-driven Snapshot/State mixing | Clean `Dialogue/SFX/Ambience/Music/UI` buses + VCAs, `-3/-6 dB` sidechain ducking, and underwater/menu/low-health Snapshots | `references/audio-immersion.md` (1.E) |
| **6** | **Adaptive Music & Sample-Accurate Sync** | Exploration <-> combat cuts music abruptly; ambient loop tails click or chop at wrap-around | Basic fades exist, but off-beat/off-bar; triggered with Game Thread latency | Self-crossfading loops, Horizontal (`Transition Region`) + Vertical (`Switch/Layer` + `Next Beat` + `0.5s` crossfade) sync via Quartz/FMOD/Wwise clocks | `references/audio-immersion.md` (1.E) |
| **7** | **Procedural Audio & Repetition Prevention** | Continuous wind/engines/impacts grate with an obvious 2-second WAV loop, or raw RNG sounds chaotic | Basic pitch shifts exist, but weak physical link to gameplay velocity/force | Gameplay-driven MetaSounds/DSP or hybrid systems, `Seed + Scale Quantizer` composed randomness, and Preset scalability | `references/audio-immersion.md` (1.D) |
| **8** | **Footstep Surface Detection** | Identical footstep on every surface with machine-gun repetition, or missing `On Finished` leaks voices | Only 2–3 surfaces distinguished, low variation (`<4`), or missing jump landing impacts | `Physical Material / Surface Type` detection (Trace-Based for Motion Matching), `6–9+` Shuffle clips/surface + `±1` semitone + gain variance + landing detection | `references/audio-immersion.md` (1.F) |
| **9** | **Ambient Soundscapes & Doppler Effect** | World feels dead or birds/wind repeat in an identical 10s loop; teleports trigger Doppler pitch explosions | Basic stereo bed exists, but lacks scattered point detail; exaggerated Doppler | 3-layer soundscape (Volumetric Bed + Scatterer + Regional transitions) and `0.5–1.0` teleport-safe Doppler | `references/audio-immersion.md` (1.F) |
| **10** | **Voice Budget, Codec & Streaming Hygiene** | 2-hour music decompressed into RAM, uncapped voices choke CPU, first explosion hitches | Compression applied uniformly with heavy codec, no Virtual Voices | Short SFX (`ADPCM/PCM`) + long music/dialogue (`Vorbis/Opus Streaming`), platform-tuned `Max Real Voices` + Virtual Voices + clean profiler traces | `references/audio-immersion.md` (2) |

---

## 2. Standard Audit Output Template (Mode A)

```markdown
### Overall Score: X / 100
**Game Profile:** [Dimension] | [Genre/Camera] | [Engine + Middleware] | [Playback Target] | [Platform]

| Criterion | Score | Short Diagnosis |
|---|---:|---|
| 1. Spatial Audio & HRTF Localization | /10 | ... |
| 2. Occlusion / Obstruction & Diffraction | /10 | ... |
| 3. Reverb Zones, Portals & Early/Late Balance | /10 | ... |
| 4. Convolution Reverb & Ambisonics | /10 | ... |
| 5. Dynamic Mixing (Bus/VCA/Ducking/Snapshots) | /10 | ... |
| 6. Adaptive Music & Sample-Accurate Sync | /10 | ... |
| 7. Procedural Audio & Repetition Prevention | /10 | ... |
| 8. Footstep Surface Detection | /10 | ... |
| 9. Ambient Soundscapes & Doppler Effect | /10 | ... |
| 10. Voice Budget, Codec & Streaming Hygiene | /10 | ... |

### Top 3 Highest-Impact Fixes (In Priority Order)

#### 1. [Title]
- **Scene Symptom:** ...
- **Technical Root Cause:** ...
- **Engine / Middleware Action:** ...
- **Expected Impact:** (Spatial clarity/mix polish or CPU/RAM gain)
- **Verification:** (Exact profiler / debug command)

#### 2. [Title]
...

#### 3. [Title]
...
```

---

## 3. Instant Red Flags (Catch Immediately)

If any of the following appear, flag immediately as **Critical Failure (0–3)**:
- 🚩 Binary (`0 -> 100`) single-raycast occlusion snaps, or player capsule blocking its own occlusion ray
- 🚩 Long diffuse reverb tails turning dialogue and SFX into muddy soup
- 🚩 Nested Reverb Zones / Rooms missing `Parent Room` or sharing identical `Priority`
- 🚩 Separate Convolution Reverb instances running per sound source instead of a shared Submix/Aux Bus
- 🚩 Unwired `On Finished` pin on one-shot UE5 MetaSound Sources (infinite voice leak)
- 🚩 Single-sample "machine-gun" footstep repetition
- 🚩 Long music or ambience tracks loaded via `Decompress On Load` instead of `Streaming`
- 🚩 Rhythmic music layers triggered from Game Thread `Update()` / `Tick()` instead of Quartz / middleware clocks
- 🚩 Ambient soundfield rotating with head/camera movement in 3D/VR
- 🚩 `Master Bus` clipping above `0 dB` with zero auto-ducking during dialogue or explosions
