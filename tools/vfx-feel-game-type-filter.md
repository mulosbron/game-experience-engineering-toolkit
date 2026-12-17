> **Parent Agent:** `agents/gameplay-feel-vfx.md`  
> **Purpose:** Filter which VFX, Physics, and Game Feel technologies are mandatory, conditional, or forbidden/harmful based on the game profile (Dimension, Camera/Genre, Platform).

---

# VFX, Physics & Game Feel — Game-Type Filter

### Status Legend
- **`✅ REQUIRED / CORE`:** Essential for quality and playability in this profile.
- **`🟡 CONDITIONAL`:** Enable depending on art style, mechanical depth, or performance budget.
- **`❌ DO NOT USE / SKIP`:** Unnecessary, visually mismatched, or carries major performance/comfort (motion sickness) risk.

---

## 1. Dimension Matrix

| Technique / System | 2D (Celeste, Hollow Knight) | 2.5D (Inside, Ori, Diablo) | 3D (FPS, TPS, Action, Racing) |
|---|---|---|---|
| **Particle Systems (CPU / Pooled)** | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE |
| **GPU Particles / Niagara / VFX Graph** | 🟡 CONDITIONAL (dense rain/sparks) | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE |
| **Flipbook Textures (+ Optical Flow)** | ✅ REQUIRED / CORE (sprite FX) | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE |
| **Soft Particles (Depth Fade)** | ❌ DO NOT USE / SKIP (no 2D depth) | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE |
| **3D Fluid / Smoke / Fire Simulation** | ❌ DO NOT USE / SKIP (use 2D flipbook/shader) | 🟡 CONDITIONAL (2D grid or baked flipbook) | 🟡 CONDITIONAL (per budget & art style) |
| **3D Destruction & Fracture (Chaos/Jolt)** | ❌ DO NOT USE / SKIP (2D sprite shatter) | 🟡 CONDITIONAL (light pre-fractured props) | 🟡 CONDITIONAL (Model Swap / Chaos Disable) |
| **Rigid Body Physics** | ✅ REQUIRED / CORE (2D) | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE |
| **Vehicle Physics (Raycast)** | 🟡 CONDITIONAL (2D wheel physics) | 🟡 CONDITIONAL (if vehicles exist) | 🟡 CONDITIONAL (if vehicles exist) |
| **Soft Body (Verlet / PBD)** | 🟡 CONDITIONAL (2D ropes/jelly/capes) | 🟡 CONDITIONAL (light secondary motion) | 🟡 CONDITIONAL (PBD, zero hidden meshes) |
| **Debris & Impact Effects** | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE |
| **Screen-Space Effects (Ripple/Lens)** | 🟡 CONDITIONAL (damage vignette/wave) | 🟡 CONDITIONAL (screen wave/vignette) | ✅ REQUIRED / CORE |
| **Core Game Feel (Hit Stop, Shake, Juice, Easing, Responsive Controls, Anticipation, Follow-Through)** | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE |
| **Squash & Stretch** | ✅ REQUIRED / CORE | 🟡 CONDITIONAL (required if stylized) | 🟡 CONDITIONAL (stylized/arcade; minimal in photoreal) |

---

## 2. Camera & Genre Matrix

| Technique / System | FPS | TPS / Action | Top-Down / Isometric | Platformer / Side-Scroller | Fighting / Beat'em Up | VR |
|---|---|---|---|---|---|---|
| **Hit Stop** | 🟡 CONDITIONAL (`0–20 ms`, higher on melee) | ✅ REQUIRED / CORE (`40–150 ms`) | ✅ REQUIRED / CORE (`30–90 ms`) | ✅ REQUIRED / CORE (`25–80 ms`) | ✅ REQUIRED / CORE (`110–250 ms`) | ❌ DO NOT USE / SKIP (freeze target anim only) |
| **Screen Shake (Trauma²)** | 🟡 CONDITIONAL (subtle, recoil separate, HUD fixed) | ✅ REQUIRED / CORE (+ Off toggle) | ✅ REQUIRED / CORE (+ Off toggle) | ✅ REQUIRED / CORE (+ Off toggle) | ✅ REQUIRED / CORE (on hit only) | ❌ DO NOT USE / SKIP (instant motion sickness!) |
| **Camera Lag / Smoothing** | ❌ DO NOT USE / SKIP (1:1 instant mouse response) | ✅ REQUIRED / CORE (SpringArm + exp) | ✅ REQUIRED / CORE (Dead Zone + exp) | ✅ REQUIRED / CORE (Dead Zone + Platform Snap) | ✅ REQUIRED / CORE (2-player framing) | ❌ DO NOT USE / SKIP (head tracking must be 1:1) |
| **Camera Look-Ahead** | ❌ DO NOT USE / SKIP | 🟡 CONDITIONAL (aim/velocity direction) | ✅ REQUIRED / CORE (cursor direction) | ✅ REQUIRED / CORE (`1/5–1/4` + hysteresis) | 🟡 CONDITIONAL (dynamic zoom) | ❌ DO NOT USE / SKIP |
| **Coyote Time** | 🟡 CONDITIONAL (parkour/movement FPS) | 🟡 CONDITIONAL (if platforming exists) | ❌ DO NOT USE / SKIP (if no jumping) | ✅ REQUIRED / CORE (`0.08–0.15s`) | ❌ DO NOT USE / SKIP | 🟡 CONDITIONAL (subtle if jumping exists) |
| **Input Buffering** | 🟡 CONDITIONAL (`0.05–0.10s`) | ✅ REQUIRED / CORE (`0.12–0.20s`) | ✅ REQUIRED / CORE (ability queuing) | ✅ REQUIRED / CORE (`0.10–0.15s`) | ✅ REQUIRED / CORE (+ shortcuts & Negative Edge) | 🟡 CONDITIONAL (short window) |
| **Animation Canceling** | 🟡 CONDITIONAL (reload/melee cancel) | ✅ REQUIRED / CORE (dodge/parry) | ✅ REQUIRED / CORE (dash cancel) | ✅ REQUIRED / CORE (attack/jump) | ✅ REQUIRED / CORE (special/super cancel) | 🟡 CONDITIONAL (physical hand tracking) |
| **Haptics / Rumble** | ✅ REQUIRED / CORE (on Gamepad) | ✅ REQUIRED / CORE (on Gamepad) | 🟡 CONDITIONAL (on Gamepad) | ✅ REQUIRED / CORE (on Gamepad) | ✅ REQUIRED / CORE (on Gamepad) | ✅ REQUIRED / CORE (primary feedback!) |
| **Screen-Space Distortion** | 🟡 CONDITIONAL (subtle damage/droplets) | 🟡 CONDITIONAL (shockwave/damage) | 🟡 CONDITIONAL (shockwave) | 🟡 CONDITIONAL (brief impact wave) | 🟡 CONDITIONAL (super move) | ❌ DO NOT USE / SKIP (comfort vignette only) |

---

## 3. Platform & Budget Matrix

| Technique / System | High-End PC (60–120 FPS) | PS5 / Xbox Series X (60 FPS) | Mid PC / Steam Deck / Switch | Mobile (iOS / Android) |
|---|---|---|---|---|
| **Niagara / VFX Graph GPU Particles** | ✅ REQUIRED / CORE (`<= 100k`) | ✅ REQUIRED / CORE (`<= 50k`) | 🟡 CONDITIONAL (`<= 10k`, watch GT Concurrent) | ❌ DO NOT USE / SKIP (or very tight CPU/GPU cap) |
| **Lightweight Emitters / Single-Shader Atlas** | 🟡 CONDITIONAL (high volume) | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE (4x4 2K Point/Green) |
| **Optical Flow Flipbooks** | ✅ REQUIRED / CORE (`256px` MV) | ✅ REQUIRED / CORE (`128–256px` MV) | 🟡 CONDITIONAL (`128px` MV) | ❌ DO NOT USE / SKIP (standard 4x4/8x8 flipbook) |
| **Soft Particles (Depth Fade)** | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | 🟡 CONDITIONAL (skip if Depth Texture too costly) |
| **Real-Time 3D Fluid / Smoke Grid** | 🟡 CONDITIONAL (`Res Max <= 192`) | 🟡 CONDITIONAL (`Res Max <= 128`) | ❌ DO NOT USE / SKIP (baked flipbook/VAT) | ❌ DO NOT USE / SKIP (2D flipbook) |
| **Chaos / Jolt Real-Time Destruction** | ✅ REQUIRED / CORE (+ Disable) | ✅ REQUIRED / CORE (+ Disable) | 🟡 CONDITIONAL (Model Swap, `<= 20` shards) | ❌ DO NOT USE / SKIP (pre-animated/flipbook) |
| **Screen-Space Distortion (`OpaqueTexture`)** | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | 🟡 CONDITIONAL (keep single-pass) | ❌ DO NOT USE / SKIP (tile GPU stall risk) |
| **Core Game Feel (Timing, Camera, Controls)** | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE (touch input buffer + generous coyote) |
