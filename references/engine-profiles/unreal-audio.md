> **Parent Agent:** `agents/audio-immersion-architect.md`  
> **Engine:** Unreal Engine 5 (UE 5.3 – 5.7+)  
> **Scope:** MetaSounds & Presets, Quartz Sample-Accurate Clock, Submix Convolution Reverb, Physical Materials & Footstep Systems (AnimNotify vs. Trace-Based), Wwise Spatial Audio / FMOD Integration, Profiling & Debug CVars

---

# Unreal Engine 5 — Audio & Immersion Engine Profile

## 1. MetaSounds, Quartz & Procedural Audio Setup

### A. MetaSounds Architecture (Modern Standard Replacing Sound Cues)
Sound Cues are a legacy wave-mixing model; all new UE5 audio should be built with **MetaSounds** (the shader graph of audio):
- **DAG & Performance:** MetaSounds executes as a Directed Acyclic Graph (no feedback loops), sharing audio buffers at L1/L2 cache speed. Default control/block rate is `100 Hz`, while **Triggers** and **Audio** (pink pins) execute **sample-accurately** (`48 kHz`).
- **Mandatory `On Finished` Rule:** On every one-shot MetaSound Source, connect `Wave Player -> On Finished` to the graph's `On Finished` output; otherwise finished voices leak in memory indefinitely.
- **Scalable Authoring (`MetaSound Presets`):** Build one master `MSS_Footstep_Base` graph (Wave Array -> `Random Get` -> `Wave Player` -> `Random Float [-1, +1]` semitone pitch -> `Random Float [0.6, 1.0]` gain multiply). Spawn per-surface variants (glass, grass, water, concrete) as **MetaSound Presets** overriding only the wave array and parameters.
- **Procedural Music (Composed Randomness):** `Trigger Repeat` (BPM -> eighth notes) -> `Trigger Counter` (`8` beats = 1 bar, `4` bars = new seed) -> `Random Int/Float` (wired `Seed` + `Reset`) -> `MIDI Note Quantizer` (Lydian/Pentatonic scale) -> `MIDI to Frequency` -> `AD/ADSR Envelope` -> `Saw/Sine` + `Ladder Filter`. Offset secondary instruments (bass) with `seed + 1` to avoid artificial lock-step. Route polyphonic notes into a shared **Delay Sound Submix** rather than per-voice delays.

### B. Quartz Sample-Accurate Clock (Music & Gameplay Sync)
Game Thread (`60 FPS`) is too coarse for musical timing; lock multiple MetaSounds and gameplay cues to the exact sample using **Quartz**:
1. In `BP_MusicManager`, call `Create New Clock` -> `Set Beats Per Minute` (e.g., `140 BPM`).
2. Use `Create Sound 2D` -> `Play Quantized` (`Quantization Boundary = Bar` or `Sixteenth Note`, `Counting Reference Point = Current Time Relative`).
3. Subscribe to `On Quantization Event` delegates to snap gunfire, footsteps, or platform chord changes onto exact 16th-note boundaries.

---

## 2. Convolution Reverb, Spatial Audio & Wwise / FMOD Integration

### A. Native UE5 Submix Convolution Reverb
1. Enable `Plugins -> Synthesis and DSP Effects`.
2. Import a real-world Impulse Response (IR) `.wav` -> set **`Compression Quality = 100`** (lossless frequency fidelity) -> right-click **`Create Impulse Response`** -> enable **`True Stereo = ON`** (authentic stereo wall reflections).
3. Create `Sound -> Effects -> Submix Effect Preset` -> `SubmixEffectConvolutionReverbPreset` and assign the IR asset.
4. Create `Sound -> Mix -> Sound Submix` -> add the preset to `Submix Effect Chain`.
5. In `Sound Attenuation`, enable `Natural Sound`, `3D Stereo Spread`, `Enable Air Absorption`, `Enable Occlusion`, and **`Enable Submix Sends`** routing to this submix (prefer distance-controlled Attenuation sends over global Project Settings reverb).

### B. Wwise Spatial Audio (Rooms, Portals, Reverb Zones & Diffraction)
- **Volume Selection:** Walled rooms -> `AkSpatialAudioVolume` (`Surface Reflector Set` + `Late Reverb` + `Room` + `Fit to Geometry`, disable `Fit to Geometry` after placement) + `AkAcousticPortal` on doorways (red = error, blue = valid link; increase portal depth if transitions feel abrupt). Open/semi-open spaces (forest clearings, porches, plazas) -> `AkReverbZone` (`Parent Room` required, `Transition Region Width`, keep only blocking surfaces like floors opaque).
- **Priority Hierarchy:** In nested spaces, assign the highest `Priority` to the smallest interior (`Outdoors = 0`, `Clearing = 1`, `Town = 2`, `Bar = 3`).
- **Wwise 23.1+ Init Settings (Performance & Quality):**
  - `Number of Primary Rays = 35` (continuous raycasting lowers peak CPU spikes)
  - `Movement Threshold = 25 cm` (path validation resolution)
  - `Max Emitter Room Aux Sends = 3` (enables adjacent room/cave excitation)
  - `Diffraction Order = 1–2` (low CPU; Wwise 23.1+ preserves direction beyond cap without hard cuts)
- **Spline / Path Occlusion (Alternative):** Divide navmesh/spline path length by `Max Attenuation`, falling back to `direct_line * 1.5` for winding paths; update every `0.3s` and smooth with RTPC or MetaSound `Float Interp`.

---

## 3. Footstep Surface Detection & `DefaultEngine.ini` Settings

### A. Physical Surfaces & Triggering Methods
1. Define `Grass`, `Water`, `Concrete`, `Snow`, `Gravel`, `Wood` under `Project Settings -> Physics -> Physical Surface`.
2. Create a `Physical Material` per surface type and assign to master Materials or level mesh `Physical Material Override`.
3. **Method 1 (Classic AnimNotify):** `AnimNotify` Blueprint -> `Line Trace By Channel` (`Mesh Location` -> `Z - 300`) -> `Hit Physical Material -> Get Surface Type -> Switch` -> matching MetaSound. Use **`showdebug animation`** to catch animations missing notifies.
4. **Method 2 (Motion Matching / Trace-Based — Recommended):** Skip tagging hundreds of clips. While moving (`Velocity > 0`), cast downward `Sphere Trace` (`Radius = 5`, `Z - 10`) from `foot_r` and `foot_l` sockets with a `hasTouched` latch alternating left/right. Trigger landing impacts inside **`Event OnLanded`** at `HitLocation.Z - GetScaledCapsuleHalfHeight()`.

### B. `DefaultEngine.ini` / Console Variables (CVars)
```ini
[/Script/Engine.AudioSettings]
DefaultAudioCompressionType=OggVorbis      ; Long streams; use ADPCM/PCM for short SFX
MaximumConcurrentStreams=8                 ; Streaming voice cap

[ConsoleVariables]
au.MaxChannels=64                          ; Per platform (Mobile: 32, Console: 64, PC: 96+)
au.StreamCaching.Enable=1                  ; Stream cache active (keeps large files out of RAM)
au.MetaSound.EnableAsyncGraphBuilding=1    ; Prevents MetaSound graph compile hitches
```

---

## 4. Profiling & Debug Commands

| Purpose | Command / Tool | What to Monitor |
|---|---|---|
| **General Audio Stats** | `stat Audio`, `stat SoundWaves`, `stat MetaSounds` | Active voice counts, MetaSound DSP CPU time, Stream Cache memory usage |
| **3D Source Visualization** | `au.debug.sounds 1`, `au.debug.SoundMixes 1` | Distance, volume, attenuation radius, and mix state of active emitters |
| **Active Animation Audit** | `showdebug animation` | Immediately spots walk/jog/blend clips missing footstep notifies |
| **Wwise Profiling** | Wwise Authoring -> `F12` Advanced Profiler + `Game Object 3D Viewer` | Rooms, portals, diffraction edges, transmission/LPF curves, and voice graph |
| **Audio Insights (UE5.3+)** | `Tools -> Audio Insights` | Real-time voice lifecycles, virtualized voices, and submix meters |
