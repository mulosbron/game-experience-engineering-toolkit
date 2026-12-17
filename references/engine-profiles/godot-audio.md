> **Parent Agent:** `agents/audio-immersion-architect.md`  
> **Engine:** Godot 4 (4.3 / 4.4+)  
> **Scope:** AudioStreamPlayer3D/2D, AudioBusLayout & Effects, Area3D Reverb Bus Override, Raycast Occlusion & Footsteps, Interactive Audio Streams (Godot 4.3+), Doppler Tracking & FMOD/Wwise Extensions

---

# Godot 4 — Audio & Immersion Engine Profile

## 1. AudioBusLayout, Dynamic Mixing & Reverb Zones Setup

### A. Bus Hierarchy & Dynamic Mixing
Configure `default_bus_layout.tres` in the bottom `Audio` panel:
- `Master` -> `Dialogue`, `SFX`, `Ambience`, `Music`, `UI` + dedicated shared reverb buses (`Reverb_SmallRoom`, `Reverb_Cave`, `Reverb_Hall`).
- **Auto-Ducking:** During dialogue or major explosions, smoothly duck `AudioServer.get_bus_volume_db()` by `-4` to `-6 dB` via `Tween` (`0.15s` attack, `0.4s` release)—or attach `AudioEffectCompressor` on `Music` with `Sidechain = "Dialogue"`.
- **State Mixing (Snapshot Equivalent):** For underwater, low health, or pause states, toggle `AudioEffectLowPassFilter` (e.g., `cutoff_hz = 600–900 Hz`) on `SFX` / `Master` via `AudioServer.set_bus_effect_enabled(bus_idx, fx_idx, true)` and interpolate cutoff via `Tween`.

### B. `Area3D` Reverb Zones & Positional Transitions
- Create an `Area3D` + `CollisionShape3D` for each acoustic space (cave, small room, cathedral).
- Enable `Audio Bus -> Override = true` (or `Reverb Bus -> Enabled = true`, `Name = "Reverb_Cave"`, `Amount = 0.6–0.9`, `Uniformity = 0.4–0.8`).
- **Nested Spaces:** On overlapping `Area3D` volumes, assign the highest `Priority` to the smallest interior (`Outdoors = 0`, `Town = 1`, `House = 2`).
- **Early vs. Late Balance (`AudioEffectReverb`):** Calibrate `room_size` and `damping` to real space dimensions; keep `predelay_msec` (`20–50 ms`) and `wet` (`0.15–0.35` rooms, `0.45–0.70` caves) restrained to avoid mix soup.

---

## 2. Spatial Audio, Occlusion, Doppler & Middleware

### A. `AudioStreamPlayer3D` Spatial Settings
- `attenuation_model`: Use `Inverse Distance` or `Logarithmic` for natural falloff; always cap `max_distance` (never leave unbounded).
- **Air Absorption (Distance High-Frequency Rolloff):** Set `attenuation_filter_cutoff_hz = 5000.0` and `attenuation_filter_db = -18.0` to `-24.0`.
- **Doppler Effect:** Enable `doppler_tracking = Physics Step` (physics bodies) or `Idle Step` (visual movers) on fast vehicles/projectiles. **Note:** Temporarily disable Doppler for 1 frame on camera/player teleport to prevent pitch spikes.

### B. Raycast Occlusion / Obstruction (Godot 4)
Godot has no built-in automatic wall occlusion; add a lightweight raycast layer:
1. Cast `PhysicsRayQueryParameters3D` from key 3D sources to the active `Camera3D` / `AudioListener3D` every `0.15–0.25s` (`collision_mask` = world geometry only; exclude Player capsule!).
2. On hit, resolve target LPF cutoff (e.g., wood `1800 Hz`, concrete `600 Hz` from collider metadata/group) and attenuation (`-6` to `-14 dB`).
3. Smooth continuously in `_process(delta)` using **`1.0 - exp(-8.0 * delta)`** and apply to the emitter's `AudioEffectLowPassFilter` / `volume_db`.

### C. HRTF & Middleware (FMOD / Wwise / Steam Audio)
- **Native Godot:** Uses standard stereo panning; if headphone HRTF/binaural, Convolution Reverb, or acoustic Diffraction are required, integrate **Steam Audio Godot GDExtension**, **FMOD GDExtension** (`fmod-gdextension`), or **Wwise Godot Integration**.

---

## 3. Adaptive Music, Procedural Audio & Footstep Surface Detection

### A. Adaptive Music (Godot 4.3+ Built-In Interactive Streams)
Godot 4.3+ supports strong adaptive music natively without external middleware:
- **Vertical Layering (`AudioStreamSynchronized`):** Play multiple tempo-locked stems (Base, Stealth, Combat, LowHealth) sample-accurately inside a single `AudioStreamPlayer`; crossfade layers via `set_sync_stream_volume(idx, db)` + `Tween` (`0.5s`).
- **Horizontal Re-Sequencing (`AudioStreamInteractive`):** Configure a clip transition table (Explore -> Combat -> Boss -> Victory) locked to **`Next Beat`** or **`Next Bar`** with `0.5s` `Cross-Fade`.

### B. Procedural Audio & Footstep Surface Detection
- **Procedural Audio:** Fill real-time synthesis buffers via `AudioStreamGenerator` + `AudioStreamGeneratorPlayback` (`mix_rate = 44100/48000`, `buffer_length = 0.05–0.1s` for latency/stability balance).
- **Footstep Surface Detection:**
  - Cast a downward `RayCast3D` under `CharacterBody3D` (or from foot bones in Motion Matching).
  - Read surface tags from the struck `StaticBody3D` / `GridMap` / `PhysicsMaterial` or node group (`"surface_grass"`, `"surface_water"`, `"surface_concrete"`).
  - Assign an **`AudioStreamRandomizer`** per surface (`playback_mode = RANDOM_NO_REPEATS` — Shuffle equivalent, `6–9+` clips, `random_pitch = 1.06`, `random_volume_offset_db = 2.0`).
  - Codec split: Short SFX -> `.wav` (`IMA ADPCM`); Long music/ambience -> `.ogg` (Ogg Vorbis, streaming-friendly).

---

## 4. Profiling & Debug Tools

| Purpose | Tool / Menu | What to Monitor |
|---|---|---|
| **Audio Latency & Output** | `Debugger -> Monitors -> Audio` (`Output Latency`) | Output latency (ms) and buffer underruns |
| **Bus Levels & Clipping** | Bottom Panel -> `Audio` (live VU meters) | Clipping above `0 dB` on `Master` (red peaks), sidechain ducking response |
| **Voice & Node Leaks** | `Monitors -> Object -> Orphan Nodes` | One-shot `AudioStreamPlayer3D` nodes missing `queue_free()` on `finished` |
| **Raycast & Area3D Debug** | `Debug -> Visible Collision Shapes` | Reverb `Area3D` boundaries, footstep and occlusion `RayCast3D` rays |
