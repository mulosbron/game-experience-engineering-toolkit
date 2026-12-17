> **Parent Agent:** `agents/audio-immersion-architect.md`  
> **Scope:** Audio — 12 core concepts (Spatial Audio, HRTF, Occlusion / Obstruction, Reverb Zones, Convolution Reverb, Ambisonics, Procedural Audio, Adaptive Music, Dynamic Mixing, Footstep Surface Detection, Doppler Effect, Ambient Soundscapes)  
> **Game Type Note:** Dynamic Mixing, Adaptive Music, Footstep Surface Detection, and Ambient Soundscapes apply across 2D, 2.5D, and 3D; HRTF, 3D Occlusion/Diffraction, Convolution Reverb, Ambisonics, and 3D Doppler are primarily critical in 3D, FPS, Stealth/Horror, and VR projects. Filter first via `tools/audio-game-type-filter.md`.

---

# Audio & Immersion — Technical Diagnostics & Implementation Reference

## 1. Diagnostic & Intervention Matrix (Symptom -> Technical Concept -> Agent Intervention)

### A. Spatial Audio & Binaural Perception (Spatial Audio & HRTF)

| Everyday Symptom (User Language) | Technical Concept | Agent Intervention (Root Cause & Concrete Action) |
|---|---|---|
| *"I can't tell with my eyes closed if sounds are left, right, above, or behind me; 3D feels like flat stereo"* | **Spatial Audio** & **HRTF** (Head-Related Transfer Function) | Standard stereo panning only adjusts L/R volume and cannot convey elevation or front/back cues. Enable **Binaural / HRTF** (Steam Audio, Resonance Audio, Wwise/FMOD binaural spatializer) for headphone and VR experiences (Steam Audio also supports personalized **SOFA** profiles). Configure a `Natural Sound` (logarithmic + linear hybrid) attenuation curve, `3D Stereo Spread` (wide up close, point source at distance), and **Air Absorption** (gentle high-frequency rolloff with distance). |
| *"When multiple sounds play from different directions, everything blurs into an unreadable wall of noise"* | **Spatial Audio** (Priority & Concurrency) | Concurrent 3D voice count is uncapped and lacks spatial priority. Configure **Concurrency / Voice Limiting** (distance and importance priority), demote low-priority distant emitters to virtual voices, and enforce tight `Max Attenuation Radius` caps on all 3D sources. |

### B. Obstacles, Walls & Bending (Occlusion / Obstruction & Diffraction)

| Everyday Symptom (User Language) | Technical Concept | Agent Intervention (Root Cause & Concrete Action) |
|---|---|---|
| *"Enemies or radios behind walls sound crystal clear—or they snap abruptly from 0 to 100 muffled"* | **Occlusion / Obstruction** (Raycast, Spline/Path & Material Thickness) | Default engine occlusion uses a single binary (`0/100`) raycast that ignores wall count or material. Better solutions: (1) **Unity + Wwise Raycast RTPC:** Cast ray from emitter to listener and drive both **Volume** (e.g., `0.6`) and **Low-Pass Filter (LPF)** via object-scoped (`gameObject`) `SetRTPCValue`. (2) **Spline / Path-Based Occlusion (UE5 + Wwise/MetaSounds):** Divide nav/path length by `Max Attenuation` (`pathLen / maxAtten`); if paths wind around, multiply direct-line ratio by **`1.5x`** and pick the smaller value. Update every `0.3s` and smooth via RTPC/float interpolation. (3) **Material & Thickness (CS:GO / SignSine):** Apply distinct **Transmission Loss** and LPF curves for wood doors vs. concrete walls. |
| *"Peeking around a corner makes sound feel like it's coming straight through solid concrete instead of bending around the edge"* | **Occlusion / Obstruction** (Acoustic Diffraction) | Real sound waves bend around corners (**Diffraction**). In Wwise Spatial Audio, enable `Enable Diffraction` + `Enable Diffraction on Boundary Edges` on `Surface Reflector`, use simplified low-triangle acoustic proxy boxes (high-poly meshes choke CPU), and check `Diffraction & Transmission` under `Positioning`. Keep `Diffraction Order = 1–2` for CPU savings (Wwise 23.1+ preserves direction instead of cutting off when the order limit is exceeded). Terminate both Transmission and Diffraction curves at full silence (`-inf dB`) at `100%` so the engine can optimize cleanly without pops. |

### C. Room Reverberation, Convolution & 360° Soundfields (Reverb Zones, Convolution & Ambisonics)

| Everyday Symptom (User Language) | Technical Concept | Agent Intervention (Root Cause & Concrete Action) |
|---|---|---|
| *"Walking from outdoors into a cabin or cave snaps the ambience abruptly; or I can't add reverb to an open-sided porch"* | **Reverb Zones** (Rooms, Portals & Nested Zones) | Use **Rooms + Portals** (`AkSpatialAudioVolume` + `AkAcousticPortal`) for walled enclosures, and portal-free **Reverb Zones** for open/semi-open areas (forest clearings, town squares, covered patios). **Rules:** (1) Always link each Reverb Zone to a `Parent Room` and configure `Transition Region Width` (real-time **space-based** crossfade, never time-based). (2) In nested spaces, give the **smallest/innermost volume the highest `Priority`** (`Outdoors=0 -> Clearing=1 -> Town=2 -> Bar=3`). (3) Leave only blocking surfaces (e.g., floor) opaque in Reverb Zones and mark open sides transparent. (4) Set `Max Emitter Room Aux Sends = 3` (Wwise 23.1+) so shouting into a cave mouth excites the adjacent chamber's reverb. |
| *"Adding reverb turns the whole mix into muddy soup—or dry digital sounds sit awkwardly on top of the scene"* | **Reverb Zones** (Early vs. Late Reflections Balance) | Incidence Studio acoustic principle: **Early Reflections (`50–80 ms`)** fuse with the direct signal to seat and thicken a sound in a physical room without muddying the mix (closet/room feel). **Late Reflections** provide the long diffuse tail that communicates room size, material, and distance (cathedral feel). **Rule:** Boost Early Reflections to glue dry sounds into the world; blend Late Reflections conservatively for scale without creating mix soup. |
| *"Algorithmic reverb sounds metallic and synthetic; I want authentic hangar, cathedral, or tank-interior acoustics"* | **Convolution Reverb** | Use a real-world sine-sweep **Impulse Response (IR)** deconvolved and normalized (e.g., Voxengo Deconvolver, MP transform). In UE5, enable `Synthesis and DSP Effects`, set IR `Compression Quality = 100` (lossless frequency fidelity) and **`True Stereo = ON`** (prevents mono collapse), and route via `Submix Effect Convolution Reverb Preset -> Sound Submix -> Attenuation Submix Send`. Because FFT CPU cost is higher than algorithmic reverb, run it strictly on shared Aux/Submix buses—never per individual sound! |
| *"Turning my head or camera rotates the background ambience with me instead of staying anchored to the world"* | **Ambisonics** & **Ambient Soundscapes** | Static stereo loops do not respond to head rotation. Use **Ambisonics** (1st-order 4-channel FOA or 3rd-order HOA) for 360° soundfields (tank interiors, forests, city plazas, VR) so the soundfield remains locked to world space. In Wwise, assign Ambisonics/quad beds as `Room Tone` (volumetric source): enveloping inside the room, collapsing to a portal point source (`spread collapse`) and attenuating as the player exits. |

### D. Procedural Audio & Generative Music

| Everyday Symptom (User Language) | Technical Concept | Agent Intervention (Root Cause & Concrete Action) |
|---|---|---|
| *"Wind, rain, engines, and impacts repeat the same WAV endlessly, and storing hundreds of variants blows RAM"* | **Procedural Audio** (Physical Modeling & MetaSounds) | Andy Farnell principle: *"Sound is a process, not data."* Procedural audio has 3 parts: (1) **Control Signal** (wind speed, stride speed, impact force), (2) **Excitation/Generator** (impulse, white/pink noise, sine/saw oscillator), (3) **Resonance/Filter** (object size & material — Ladder Filter, WaveShaper, AD/ADSR envelope). Build one master graph in UE5 **MetaSounds** (DAG — no feedback loops, L1/L2 cache-friendly buffer sharing, **sample-accurate** triggers, default `100 Hz` block rate) and spawn variants via **MetaSound Presets**. In Unity, `OnAudioFilterRead` suffers timing jitter between game and audio threads—use C++ Native Audio Plugins (JUCE) + `std::atomic` + denormalized float protection for serious DSP. |
| *"Our procedural music sounds like chaotic random notes or drifts off-beat over time"* | **Procedural Audio** (Composed Randomness & Quartz) | Raw RNG produces chaos; constrain randomness with **Seed + Trigger Counter + MIDI Note Quantizer (Scale)** (e.g., 140 BPM eighth notes, new seed every 4 bars, Lydian/Pentatonic scale). Never give melody and bass the exact same seed—offset the second layer with **`seed + 1`**. Lock multiple MetaSounds and gameplay cues (gunfire, footsteps, platform chord changes) to sample-accurate rhythm using **Quartz Clock** (`Play Quantized` on next 16th/bar boundary), and route polyphonic notes into a single shared **Delay Submix** instead of per-voice delays. |

### E. Adaptive Music & Dynamic Mixing

| Everyday Symptom (User Language) | Technical Concept | Agent Intervention (Root Cause & Concrete Action) |
|---|---|---|
| *"Transitioning from exploration to combat (or stealth) cuts music abruptly, and loop tails chop off"* | **Adaptive Music** (Horizontal Re-Sequencing & Vertical Layering) | Combine both techniques: (1) **Horizontal Transitions:** In FMOD, author self-crossfading tails inside `Loop Regions` so ambient tails never chop; use `Tempo Markers` + `Transition Regions` to jump on exact bars/beats when state changes (`Act = Shootout`). (2) **Vertical Layering:** Fade stems via timers/parameters in FMOD (e.g., 7s unseen fades Combat -> Stealth) or Wwise `Music Switch Containers` (e.g., `Player Health`: `100–80 Healthy`, `80–50 Injured`, `50–20 Badly Injured`, `20–0 Almost Dead`). In Wwise, switch on **`Next Beat`** instead of `Exit Cue` with a symmetric **`0.5s` Fade-Out (0.5s offset) + `0.5s` Fade-In**. |
| *"Everything screams at once during explosions or dialogue, drowning out voices; going underwater doesn't change the mix"* | **Dynamic Mixing** (Buses, VCAs, Ducking & Snapshots) | Organize audio under `Master Bus` into categorical **Group Buses** (`Dialogue`, `SFX`, `Ambience`, `Music`, `UI`). Group user volume sliders and shared controls with **VCAs** (e.g., `Music + Ambience`). Apply **Sidechain Compression / Auto-Ducking** (`-3` to `-6 dB`) on music/background SFX during dialogue or major impacts. Use **Snapshots** (FMOD) / **States** (Wwise) / **Sound Mix Modifiers** (UE5) to shift EQ, reverb returns, and levels atomically for underwater, low health, pause menus, or stealth. |

### F. Footstep Surface Detection, Doppler & Ambient Soundscapes

| Everyday Symptom (User Language) | Technical Concept | Agent Intervention (Root Cause & Concrete Action) |
|---|---|---|
| *"Footsteps sound identical on grass, water, and concrete—or tagging 200 animations with AnimNotifies is impossible"* | **Footstep Surface Detection** (Physical Materials + AnimNotify vs. Trace-Based) | Define surface types (`Grass`, `Water`, `Concrete`, `Snow`, `Gravel`, `Wood`) in `Project Settings -> Physics` and assign `Physical Materials` to materials/meshes. **Triggering:** (1) Low-clip games: `AnimNotify` -> downward `Line Trace` (`300` units) -> `Hit Physical Material -> Get Surface Type -> Switch`. (2) **Motion Matching** / large clip libraries: animation-independent **Trace-Based System**—downward `Sphere Trace` (`radius 5`, `Z - 10`) from `foot_r`/`foot_l` sockets + `hasTouched` latch (prevents re-triggering) + `Event OnLanded` (`HitLocation.Z - CapsuleHalfHeight`) for landings. Stock at least `8–9` (`30+` open world) normalized (`-3 dB`) samples per surface + **Shuffle** + `±1` semitone pitch + `0.6–1.0` gain randomization + **`On Finished`** voice release. |
| *"Race cars, rockets, or bullets fly past at constant pitch with zero sense of speed"* | **Doppler Effect** | Enable real-time Doppler pitch shift (`f' = f * (c + v_L) / (c - v_S)`, speed of sound `c ~ 343 m/s`) on fast 3D emitters. **Critical Warning:** Excessive Doppler scale (`> 1.5`) causes ugly pitch whips during fast camera turns or teleports; keep `Doppler Scale = 0.5–1.0` and zero velocity vectors on camera/player teleport. |
| *"The world feels dead—or birds and wind repeat in the exact same 10-second loop, driving players crazy"* | **Ambient Soundscapes** (Bed + Scatterer + Volumetric) | Build a 3-layer soundscape: (1) **Continuous Bed:** Low-density, self-crossfading wind/room tone (Ambisonics or quad). (2) **Event Scatterer:** Scatter point details (birds, creaks, distant traffic) with randomized intervals, distances, angles, and spawn rates (FMOD `Scatterer Instrument`, Wwise `Random Container + Silence`, UE5 MetaSound `Trigger Repeat + Random`). (3) **Regional Transitions:** Smooth outdoors -> town -> interior blends via space-based Reverb Zones / Room Tones. |

---

## 2. Quick Calibration & Budget Table

| Parameter / System | 2D / Mobile / Switch | Mid PC / Console (60 FPS) | High-End PC / AAA | Critical Warning |
|---|---|---|---|---|
| **Max Real Voices (Concurrent)** | `24 – 32` | `48 – 64` | `64 – 128` | Demote excess to Virtual Voices |
| **Audio CPU Budget** | `<= 5–8%` (1 core) | `<= 10%` (1 core) | `<= 12–15%` (1 core) | Shared with game/physics; never exceed 1 core |
| **Codec Strategy** | Short SFX: `ADPCM`; Music: `Vorbis/Opus` (Stream) | Short SFX: `ADPCM/PCM`; Long: `Vorbis/Opus` (Stream) | Short SFX: `PCM/ADPCM`; Long: `Opus/HW Codec` | Never decompress long music/ambience into RAM |
| **Early Reflections Window** | `20 – 50 ms` (light) | `50 – 80 ms` | `50 – 80 ms` (True Stereo) | `> 100 ms` reads as slapback echo |
| **Convolution Reverb Instances** | `0` (use Algorithmic) | `1 – 2` (shared Aux Bus) | `2 – 4` (shared Aux Bus) | IR quality `100`; never per-voice |
| **Wwise Spatial Audio Raycasts** | Skip (simple LPF) | `20 – 35 rays/frame` | `35 – 64 rays/frame` | `Movement Threshold = 25 cm`, `Diffraction Order = 1–2` |
| **Max Emitter Room Aux Sends** | `1` | `2 – 3` | `3 – 4` | `1` = basic transition, `3` = adjacent room excitation |
| **Footstep Variations / Surface** | `4 – 6` (+ pitch/gain) | `8 – 12` (+ pitch/gain) | `15 – 30` (+ speed/landing layer) | `±1` semitone, `0.6–1.0` gain, Shuffle mode |

---

## 3. Implementation Checklist (Audit & Build)

- [ ] Are `Dialogue / SFX / Ambience / Music / UI` buses, VCAs, and dialogue/explosion auto-ducking wired under `Master Bus`?
- [ ] Are HRTF/Binaural spatialization, `Natural Sound` attenuation, and Air Absorption enabled on 3D/VR projects?
- [ ] Does Occlusion use smoothed RTPC/float interpolation (and ideally path/material thickness + diffraction) instead of binary (`0/100`) snaps?
- [ ] Do nested Reverb Zones / Rooms define `Parent Room` and ascending `Priority` (`0 -> 1 -> 2 -> 3`)?
- [ ] Does Convolution Reverb run strictly on shared Submix/Aux Buses with IR `Compression Quality = 100` + `True Stereo`?
- [ ] Do Adaptive Music transitions use sample-accurate clocks (Quartz / FMOD Transition Regions / Wwise `Next Beat` + `0.5s` crossfade)?
- [ ] Do footsteps read `Physical Material` surfaces, play `6–9+` Shuffle variations with pitch/gain randomization, and release voices via `On Finished`?
- [ ] Are long music/ambience tracks set to Streaming, and do Max Voices and Codec splits match target platform budgets?
