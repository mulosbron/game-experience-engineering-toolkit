> **Parent Agent:** `agents/audio-immersion-architect.md`  
> **Engine:** Unity (2022 LTS / Unity 6)  
> **Scope:** Native AudioSource & AudioMixer, Steam Audio (HRTF/SOFA & Phonon Reverb), Wwise Raycast RTPC & Spatial Audio, FMOD Studio (Events, Parameters, Snapshots, VCAs), Procedural Audio & Native DSP Plugins

---

# Unity — Audio & Immersion Engine Profile

## 1. Spatial Audio, HRTF (Steam Audio / Resonance) & AudioMixer Setup

### A. Native Unity AudioSource & AudioMixer Baseline
- **Project Settings -> Audio:**
  - `Max Real Voices`: Mobile `24–32`, Mid PC/Console `48–64`, High-End PC `64–96`.
  - `Max Virtual Voices`: `256–512` (voices stay tracked and resume cleanly when approaching).
  - `DSP Buffer Size`: `Best Latency` on Desktop/VR; `Good Latency` or `Best Performance` on Mobile to prevent crackles.
  - `Doppler Factor`: Default `1.0`; reduce to `0.5–0.8` if fast camera turns/teleports cause pitch whips (`0.0` on UI/2D sources).
- **AudioMixer & Dynamic Mixing:** Create `Dialogue`, `SFX`, `Ambience`, `Music`, and `UI` groups under `Master`. Switch underwater/menu/low-health mixes via `AudioMixerSnapshot.TransitionTo(float timeToReach)`, and attach `Duck Volume` to duck `Music` by `-4 dB` whenever `Dialogue` plays.

### B. Steam Audio (HRTF / SOFA & Geometry Reverb)
- Set `Project Settings -> Audio -> Spatializer Plugin = Steam Audio Spatializer`.
- On every 3D `AudioSource`, enable `Spatialize = True`, `Spatial Blend = 1.0`, and attach `SteamAudioSource` (Directivity, Occlusion, Transmission, Reflections).
- **Personalized HRTF:** Steam Audio supports custom **SOFA** files (`IRC_1030`, etc.) in addition to its default HRTF, dramatically sharpening front/back and elevation perception on headphones/VR.
- **Phonon / Geometry Reverb:** Tag static scene meshes with `SteamAudioGeometry` and enable baked or real-time reflections via `SteamAudioManager` for authentic hangar/cave acoustics.

---

## 2. Occlusion / Obstruction, Wwise & FMOD Studio Integration

### A. Unity + Wwise Raycast Occlusion (Object-Scoped RTPC)
Cujo Sound / industry pattern:
1. Cast `Physics.Raycast` from the sound emitter to the `AudioListener` (camera/ear).
2. If the struck collider is not the `AudioListener`, update object-scoped (`gameObject`) RTPCs:
   ```csharp
   AkSoundEngine.SetRTPCValue(rtpcOcclusionVolume, isOccluded ? 0.6f : 0f, gameObject);
   AkSoundEngine.SetRTPCValue(rtpcOcclusionLPF, isOccluded ? 0.6f : 0f, gameObject);
   ```
3. **Critical:** Always pass the third argument **`gameObject`** (never global) so one fire barrel behind a wall is muffled while an identical barrel in the open stays clear.
4. Enable **Interpolation (Slew Rate)** on the RTPC inside Wwise so `0 <-> 0.6` transitions never pop; throttle raycasts to `0.15–0.30s` intervals to save CPU.
5. **Wwise Spatial Audio (Unity):** Use `AkSpatialAudioListener`, `AkRoom`, `AkRoomPortal`, and `AkReverbZone` (multiple `AkReverbZone` components can live on one GameObject with `Parent Room` + `Transition Region`).

### B. FMOD Studio Integration (Adaptive Music, Scatterer & Snapshots)
- **Event & Bank Management:** Keep `Master Bank` resident; load per-level `SFX`, `Music`, and `Ambience` banks on demand.
- **Instrument Selection:** Use `Multi-Instrument` (`Shuffle` mode — no consecutive repeats; watch `Global` vs. `Local` scope) for footsteps/impacts, and `Scatterer Instrument` (rate-limited) for ambient birds/wind details.
- **Adaptive Music:** Add self-crossfading tails inside ambient `Loop Regions`; use `Tempo Markers` + `Transition Regions` for horizontal jumps and parameter-automated layers for vertical shifts (e.g., 7s unseen fades Combat -> Stealth).
- **Dynamic Mixing:** Structure `Mixer -> Group Buses`, link shared controls via `VCAs` (`Music + Ambience`), host shared reverbs on `Return Buses` (wet-only sends), and drive state mixes via **Overwriting Snapshots** (`Normal`, `Underwater`, `LowHealth`).

---

## 3. Procedural Audio, Codecs & Footstep Surface Detection

### A. Procedural Audio & DSP Thread Warning
- Unity's C# `OnAudioFilterRead(float[] data, int channels)` runs on the audio thread, but lacks sample-accurate sync with the Game Thread (causing drift/jitter in rhythmic synthesis).
- For production procedural synthesis (wind, engines, physical-model impacts), build a **Unity Native Audio Plugin SDK (C++ / JUCE)** plugin using `std::atomic` parameter handoff and **denormalized float** guards (FTZ/DAZ).

### B. Codec & Streaming Rules (`AudioClip` Import Settings)
| Audio Category | Load Type | Compression Format | Notes |
|---|---|---|---|
| Short frequent SFX (footsteps, gunfire, UI) | `Decompress On Load` (or `Compressed In Memory`) | `ADPCM` (or `PCM`) | Low CPU, instant trigger |
| Medium dialogue / one-shots | `Compressed In Memory` | `Vorbis` (`Quality 50–70%`) | Balanced RAM + CPU |
| Long Music / Ambient Beds | **`Streaming`** | `Vorbis` (`Quality 60–80%`) | Never load into RAM; stream from disk |

### C. Footstep Surface Detection
- Trigger downward `Physics.Raycast` via `Animation Event` or foot-socket trace to read `Collider.sharedMaterial` (Physics Material) or `TerrainLayer` index.
- Look up the surface `AudioClip[]` (`6–9+` clips) or FMOD/Wwise `Surface` parameter; exclude the last-played index (Shuffle) + `pitch = Random.Range(0.94f, 1.06f)` + `volume = Random.Range(0.75f, 1.0f)`.

---

## 4. Profiling & Debug Tools

| Purpose | Tool / Menu | What to Monitor |
|---|---|---|
| **Voices, CPU & Memory** | `Window -> Analysis -> Profiler -> Audio` | `DSP CPU %`, `Active Voices`, `Virtual Voices`, `Streaming` vs. `Loaded` memory |
| **Wwise Live Monitoring** | Wwise Authoring -> `F12` Profiler -> `Add to Watch List by ID` | Object-scoped RTPC occlusion curves, room/portal transitions |
| **FMOD Live Monitoring** | FMOD Studio -> `Live Update` + `Profiler` | Active event instance counts, CPU DSP load, Snapshot & VCA states |
| **Raycast & Geometry Debug** | `Debug.DrawLine` (occlusion ray: green=clear, red=blocked) | Verify player capsule isn't blocking its own raycast (exclude Player in `LayerMask`!) |
