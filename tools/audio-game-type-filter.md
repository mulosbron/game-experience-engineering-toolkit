> **Parent Agent:** `agents/audio-immersion-architect.md`  
> **Purpose:** Filter which audio and acoustics technologies are mandatory, conditional, or unnecessary based on the game profile (Dimension, Camera/Genre, Platform).

---

# Audio & Immersion — Game-Type Filter

### Status Legend
- **`✅ REQUIRED / CORE`:** Essential for believability, readability, and atmosphere in this profile.
- **`🟡 CONDITIONAL`:** Enable depending on art style, acoustic variety, middleware, or CPU budget.
- **`❌ DO NOT USE / SKIP`:** Unnecessary, acoustically mismatched, or wasteful of CPU/RAM for this profile.

---

## 1. Dimension Matrix

| Technique / System | 2D (Hollow Knight, Celeste) | 2.5D (Inside, Ori, Diablo) | 3D (FPS, TPS, Stealth, Racing, VR) |
|---|---|---|---|
| **Spatial Audio (2D Panning / 3D Attenuation)** | ✅ REQUIRED / CORE (2D stereo panning + distance) | ✅ REQUIRED / CORE (wide stereo + depth) | ✅ REQUIRED / CORE (full 3D + Air Absorption) |
| **HRTF / Binaural (Steam Audio / Resonance)** | ❌ DO NOT USE / SKIP (breaks 2D directional cues) | ❌ DO NOT USE / SKIP (stereo panning suffices) | ✅ REQUIRED / CORE (headphones/VR; conditional on speakers) |
| **Occlusion / Obstruction & Diffraction** | ❌ DO NOT USE / SKIP (or simple room LPF) | 🟡 CONDITIONAL (subtle wall LPF) | ✅ REQUIRED / CORE (smoothed raycast/path + materials) |
| **Reverb Zones (Rooms, Portals & Zones)** | 🟡 CONDITIONAL (region-based 2D reverb send) | ✅ REQUIRED / CORE (area/room transitions) | ✅ REQUIRED / CORE (Rooms+Portals + Nested Zones) |
| **Convolution Reverb (IR)** | ❌ DO NOT USE / SKIP (light algorithmic suffices) | 🟡 CONDITIONAL (if cinematic/realistic) | 🟡 CONDITIONAL (shared Submix/Aux Bus only) |
| **Ambisonics (360° Soundfield)** | ❌ DO NOT USE / SKIP (camera does not rotate) | ❌ DO NOT USE / SKIP | ✅ REQUIRED / CORE (3D open world / interiors / VR) |
| **Procedural Audio (MetaSounds / DSP)** | 🟡 CONDITIONAL (wind, UI, generative music) | 🟡 CONDITIONAL (ambience, continuous FX) | 🟡 CONDITIONAL (wind, engines, impacts, generative music) |
| **Adaptive Music (Horizontal / Vertical)** | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE |
| **Dynamic Mixing (Buses, VCAs, Ducking, Snapshots)** | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE |
| **Footstep Surface Detection** | ✅ REQUIRED / CORE (tile/floor tag + Shuffle) | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE (Physical Material + Trace/Notify) |
| **Doppler Effect** | ❌ DO NOT USE / SKIP (unless fast projectiles/vehicles) | 🟡 CONDITIONAL (subtle on fast pass-bys) | 🟡 CONDITIONAL (vehicles, rockets, aircraft, bullets) |
| **Ambient Soundscapes (Bed + Scatterer)** | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE |

---

## 2. Camera & Genre Matrix

| Technique / System | FPS / Stealth / Horror | TPS / Open World | Top-Down / Isometric | Platformer / Side-Scroller | Racing / Vehicle | VR |
|---|---|---|---|---|---|---|
| **Spatial Audio + HRTF** | ✅ REQUIRED / CORE (enemy direction is vital) | ✅ REQUIRED / CORE | 🟡 CONDITIONAL (3D panning, optional HRTF) | ❌ DO NOT USE / SKIP (2D stereo panning) | ✅ REQUIRED / CORE (rival vehicle direction) | ✅ REQUIRED / CORE (HRTF/SOFA mandatory!) |
| **Occlusion / Diffraction** | ✅ REQUIRED / CORE (wall/corner tracking) | ✅ REQUIRED / CORE (indoor/outdoor) | 🟡 CONDITIONAL (closed-room LPF) | ❌ DO NOT USE / SKIP | 🟡 CONDITIONAL (tunnel/bridge pass-through) | ✅ REQUIRED / CORE (full 3D believability) |
| **Reverb Zones & Portals** | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | 🟡 CONDITIONAL (zone-based reverb) | 🟡 CONDITIONAL (cave/outdoors) | ✅ REQUIRED / CORE (tunnel/garage/open road) | ✅ REQUIRED / CORE (Early+Late balance) |
| **Convolution Reverb** | 🟡 CONDITIONAL (strong for horror/realistic spaces) | 🟡 CONDITIONAL (1–2 shared Aux buses) | ❌ DO NOT USE / SKIP | ❌ DO NOT USE / SKIP | 🟡 CONDITIONAL (cockpit/tunnel IR) | ✅ REQUIRED / CORE (high spatial immersion) |
| **Ambisonics** | ✅ REQUIRED / CORE (rotating head/camera) | ✅ REQUIRED / CORE | ❌ DO NOT USE / SKIP | ❌ DO NOT USE / SKIP | 🟡 CONDITIONAL (360° cockpit) | ✅ REQUIRED / CORE (world-locked head rotation) |
| **Footstep Surface Detection** | ✅ REQUIRED / CORE (stealth/surface feedback) | ✅ REQUIRED / CORE (Trace-Based) | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | ❌ DO NOT USE / SKIP (use tire-surface audio) | ✅ REQUIRED / CORE |
| **Doppler Effect** | 🟡 CONDITIONAL (bullet/rocket whiz) | 🟡 CONDITIONAL (vehicle/flyby) | ❌ DO NOT USE / SKIP | ❌ DO NOT USE / SKIP | ✅ REQUIRED / CORE (`Scale 0.5–1.0`) | 🟡 CONDITIONAL (fast movers, light scale) |
| **Adaptive Music & Dynamic Mixing** | ✅ REQUIRED / CORE (stealth/combat + ducking) | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE (engine + music balance) | ✅ REQUIRED / CORE (comfortable dynamic range) |

---

## 3. Platform & CPU/RAM Matrix

| Technique / System | High-End PC | PS5 / Xbox Series X | Mid PC / Steam Deck / Switch | Mobile (iOS / Android) |
|---|---|---|---|---|
| **Max Real Voices** | `64 – 128` | `64 – 96` | `32 – 48` | `24 – 32` |
| **HRTF / Binaural** | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE (Tempest 3D / Spatial) | 🟡 CONDITIONAL (lightweight binaural) | 🟡 CONDITIONAL (only when headphones detected) |
| **Wwise Spatial Audio Raycast + Diffraction** | ✅ REQUIRED / CORE (`35–64 rays`) | ✅ REQUIRED / CORE (`35 rays`) | 🟡 CONDITIONAL (`16–24 rays`, Order `1`) | ❌ DO NOT USE / SKIP (simple single raycast + LPF) |
| **Convolution Reverb (FFT)** | ✅ REQUIRED / CORE (`2–4` Aux Buses) | ✅ REQUIRED / CORE (`1–2` Aux Buses) | ❌ DO NOT USE / SKIP (algorithmic reverb) | ❌ DO NOT USE / SKIP (lightweight algorithmic reverb) |
| **Ambisonics (FOA / HOA)** | ✅ REQUIRED / CORE (3rd-order HOA) | ✅ REQUIRED / CORE (1st–3rd order) | 🟡 CONDITIONAL (1st-order 4-channel FOA) | ❌ DO NOT USE / SKIP (stereo bed + scatterer) |
| **Procedural Audio (MetaSounds / DSP)** | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | 🟡 CONDITIONAL (lightweight graphs) | 🟡 CONDITIONAL (simple synthesis; avoid heavy DSP) |
| **Adaptive Music + Dynamic Mixing + Streaming** | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE (Opus/Vorbis Stream + ADPCM SFX) |
