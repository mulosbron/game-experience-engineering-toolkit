> **Parent Agent:** `agents/gameplay-feel-vfx.md`  
> **Usage:** Mode A (Evaluate Existing Game / Gameplay Clip). Score each criterion `0–10`; report total as `X / 100`. Criteria marked `❌ DO NOT USE / SKIP` in the game-type filter are scored neutrally (e.g., `8–10` for proper budget restraint) and noted in the report.

---

# VFX, Physics & Game Feel — 100-Point Critique Rubric

## Scoring Matrix (10 Criteria)

| # | Criterion | 0–3 Critical Failure | 4–6 Mediocre / Artificial | 7–10 Production Quality | Reference |
|---|---|---|---|---|---|
| **1** | **Control Responsiveness & Jump/Run Math** | Ice-skating slip, sluggish input, floaty default rigidbody jumps, wall/tilemap snagging | Basic accel/fall exists, but missing Jump Cut or Apex Hang; controls feel slightly dull | Crisp accel/decel curves, Fall Gravity (`1.5–2.5x`), Jump Cut, Apex Hang, and snag-free colliders | `references/game-feel.md` (1.C) |
| **2** | **Player Forgiveness (Coyote, Buffer, Cancel)** | Ledge jumps eaten, pre-landing jumps dropped, attack animations lock player helplessly | Only Coyote or Buffer present, or timing miscalibrated; inconsistent cancel windows | Coyote Time (`0.08–0.15s`), Input Buffer (`0.10–0.15s`), Corner Correction, and clear Cancel Windows (`Startup/Active/Recovery`) | `references/game-feel.md` (1.C) |
| **3** | **Hit Weight (Hit Stop & Impact Feedback)** | Hits feel like wet paper, zero freeze/flash; or online/co-op freezes everyone via global `timeScale=0` | Flat uniform hit-stop that doesn't scale with damage or fires on misses | Damage-scaled Hit Stop (`40–150 ms` + cap), surface-aware Impact VFX + audio sync, quiet misses | `references/game-feel.md` (1.A), `references/vfx-and-physics.md` (1.E) |
| **4** | **Camera Fluidity, Look-Ahead & Trauma² Shake** | Eye-straining Position Lock bounce, random jitter shake, shaking HUD, or frame-rate dependent `lerp` | Smooth camera, but whips on direction flips; missing Shake Off toggle | Dead Zone + Platform Snapping, `1 - exp(-speed * dt)`, hysteresis Look-Ahead, `trauma² * PerlinNoise`, fixed HUD, and Shake Off | `references/game-feel.md` (1.A, 1.B) |
| **5** | **Juice Balance, Easing, Anticipation & Follow-Through** | Completely dry/robotic (linear motion) or blinding effect noise destroying readability | Basic tweens/FX present, but squash-stretch distorts volume or enemy attacks lack telegraph | Balanced 7-layer Juice (`Juice Dial = 0.8`), Penner easing/Tweens (no Zeno), volume-preserving Squash & Stretch, fair Anticipation & Follow-Through | `references/game-feel.md` (1.A, 1.D) |
| **6** | **Particle Architecture, GPU & Scalability Budget** | No Effect Type/Pooling, CPU/GT spikes on explosions, unbounded particles, severe overdraw | Basic pooling exists, but missing distance/visibility culling; distant FX waste budget | Effect Type + Pooling/Data Channels/Lightweight, GPU Compute sim, distance/visibility cull (`1.0s` loop), `<= 4` overdraw | `references/vfx-and-physics.md` (1.A) |
| **7** | **Visual VFX Craft (Flipbook, Soft Particles, Fluid)** | Smoke/fire slices sharply through walls, choppy 15 FPS flipbooks with black halos; 3D fluid hangs GPU | Soft Particles enabled, but flipbooks repeat visibly or `Phase` wraps to frame 0 | Clean Depth Fade / Proximity Fade, Optical Flow MV (`sRGB=OFF`, Straight Alpha, `Phase <= 0.98`), within-budget Fluid/Smoke | `references/vfx-and-physics.md` (1.B, 1.C) |
| **8** | **Destruction, Fracture & Debris Management** | FPS collapses to 15 permanently on fracture; touching walls explodes them; material-fracture mismatch | Clean fracturing, but relies only on `Sleep`, so accumulated debris tanks FPS | Material-matched Fracture (`Uniform`/`Radial`/`Slice`), `Pawn = Ignore`, `FS_SleepDisable_Generic` (`Disable`) or Jolt Model Swap + `5s` cleanup | `references/vfx-and-physics.md` (1.D) |
| **9** | **Physics Stability (Rigid Body, Vehicle, Soft Body)** | Fast bullets tunnel walls, variable `dt` launches objects, hidden cloth eats FPS, cars stick on ramps | Fixed timestep enabled, but mild cornering jitter or overdamped collisions remain | Fixed timestep (`60–120 Hz`), Quaternion + CCD, clamped Raycast Vehicle (`zeta` tuned), PBD/Verlet soft bodies, zero hidden sims | `references/vfx-and-physics.md` (1.E) |
| **10** | **Screen-Space VFX, Haptics & Accessibility** | URP black / HDRP white blowout; forced VR shake; controller vibrates on desk during M&K play or sticks on | Effects and rumble work, but missing Juice Dial / Reduced Motion / Shake Off toggles | Pipeline-correct Screen-Space VFX, input-gated dual-motor Haptics (auto-stop), global Juice Dial + Reduced Motion + VR safety | `references/vfx-and-physics.md` (1.E), `references/game-feel.md` (1.A) |

---

## Readability Cap for Criteria 5 and 7

Score both with `references/vfx-readability.md` open. If an effect's drawn edge does not match its real hit area, or a low tier effect is louder than an ultimate, neither criterion can score above 6, however polished the effect looks. Support the score with `scripts/vfx_readability_audit.py`.

---

## Standard Audit Output Template (Mode A)

Always deliver audit findings in this structure:

```markdown
### Overall Score: X / 100
**Game Profile:** [Dimension] | [Genre/Camera] | [Engine] | [Platform & Target FPS] | [SP/MP]

| Criterion | Score | Short Diagnosis |
|---|---:|---|
| 1. Control Responsiveness & Movement Math | /10 | ... |
| 2. Player Forgiveness (Coyote/Buffer/Cancel) | /10 | ... |
| 3. Hit Weight (Hit Stop & Impact) | /10 | ... |
| 4. Camera Fluidity, Look-Ahead & Trauma² | /10 | ... |
| 5. Juice Balance, Easing & Animation Principles | /10 | ... |
| 6. Particle Architecture, GPU & Scalability | /10 | ... |
| 7. Visual VFX Craft (Flipbook/Soft/Fluid) | /10 | ... |
| 8. Destruction, Fracture & Debris Management | /10 | ... |
| 9. Physics Stability (Rigid/Vehicle/Soft Body) | /10 | ... |
| 10. Screen-Space VFX, Haptics & Accessibility | /10 | ... |

### Top 3 Highest-Impact Fixes (In Priority Order)

#### 1. [Title]
- **Scene Symptom:** ...
- **Technical Root Cause:** ...
- **Engine-Specific Action:** ...
- **Expected Impact:** (Feel improvement / ms or FPS gain)
- **Verification:** (Exact command / profiler / test to confirm)

#### 2. [Title]
...

#### 3. [Title]
...
```

---

## Instant Red Flags (Catch Immediately)

If you spot any of the following in a video, project, or codebase, immediately flag as **Critical Failure (0–3)**:
- 🚩 Frame-rate dependent `lerp(current, target, 0.1)` for camera or movement smoothing
- 🚩 **HUD / health bar / crosshair** shaking during Screen Shake, or missing **Shake Off** option
- 🚩 Forced Screen Shake, Camera Lag, or full-screen Lens Distortion in a **VR** game
- 🚩 Global `Time.timeScale = 0` Hit Stop in an **Online PvP / Co-op** game
- 🚩 Heavy flash/shake on missed attacks (excessive Juice burying real hits)
- 🚩 Razor-sharp flat smoke/fire intersections with walls/floors (missing **Soft Particles**)
- 🚩 Unbounded runtime `Instantiate`/`Spawn` storms without Effect Types / Pooling / Max Instances
- 🚩 Chaos/Jolt destruction using `Sleep` alone without `Disable` or `queue_free` timers
- 🚩 Forgotten hidden high-poly reference cloth/physics meshes left active in scene
- 🚩 Gamepad vibrating on desk while player uses mouse & keyboard, or motors never reset to 0
