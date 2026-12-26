> **Parent Agent:** `agents/gameplay-feel-vfx.md`  
> **Scope:** Game Feel — 14 core concepts (Hit Stop, Screen Shake, Camera Lag / Smoothing, Camera Look-Ahead, Coyote Time, Input Buffering, Animation Canceling, Juice, Haptics / Rumble, Responsive Controls, Easing Curves, Squash & Stretch, Anticipation, Follow-Through)  
> **Game Type Note:** Most Game Feel concepts apply across 2D, 2.5D, and 3D genres, though dosage varies drastically (e.g., Coyote Time + Jump Cut are mandatory in Platformers, Screen Shake is strictly forbidden in VR, and Online PvP uses local animator freeze instead of global Hit Stop). Check `tools/vfx-feel-game-type-filter.md` for filtering.

---

# Game Feel — Technical Diagnostics & Implementation Reference

## Diagnostic & Intervention Matrix (Symptom -> Technical Concept -> Agent Intervention)

### A. Hit Weight, Shake & Audio-Visual Feedback

| Everyday Symptom (User Language) | Technical Concept | Agent Intervention (Root Cause & Concrete Action) |
|---|---|---|
| *"Hits feel like wet paper; I can't even tell if I connected"* | **Hit Stop** (Hitlag / Freeze Frames) | Add a brief impact freeze on contact. Real punch contact is `~40–50 ms` (2–3 frames @ 60fps). Indie action: `20–50 ms` (3–6 frames); fighting games (Capcom): light `~125 ms` (7–8 frames), heavy `~250 ms` (15–16 frames). Sakurai (Smash Bros) rule: scale with damage + clamp upper cap; lengthen on sweet-spot/tipper hits, shorten in multiplayer FFA. **In Online/Co-op:** never freeze global `Time.timeScale = 0`—freeze only the attacker and defender animators/motion. (Monster Hunter Wilds 2024 beta reduced hit-stop and players found hits weak -> restored for launch.) |
| *"Screen shake feels like ugly random jitter or makes me nauseous; even the HUD bounces"* | **Screen Shake** (Trauma² + Perlin Noise) | Replace raw `Random.Range` jitter with the **Trauma² model** (Squirrel Eiserloh): `trauma in [0, 1]`, each impact adds `trauma` (e.g., `+0.4`), decays linearly (`-0.5/s`), actual shake = `trauma²` (or `trauma³`) x **smooth noise** (Perlin/Simplex). Apply shake **strictly to the camera render transform**—**never shake HUD**, and never feed back into aiming/physics. A 2025 review of 97 studies links camera shake to motion sickness -> a **Shake Off / Accessibility toggle** (Xbox Accessibility Guidelines) is mandatory. |
| *"Every click is blinding and noisy so real hits get lost; or the opposite—everything feels dry and lifeless"* | **Juice** (Balanced Layering) | Kao (3,000+ and 1,700 player) studies: both **Zero Juice** and **Excessive Juice** hurt performance; **celebrate hits, keep misses quiet**. Layer Jonasson & Purho's 7 elements with restraint: (1) Hit Flash (white/color flash), (2) Easing/Tween, (3) Squash & Stretch, (4) Trauma² Shake + Hit Stop, (5) Short-lived particles (14 vs. 40 particle sweet spot), (6) Tumbling dark debris, (7) Trails + personality. Expose one global **Juice Dial (`0.0–1.0`, default `0.8`)**. Lock visual impact to a single frame-accurate audio transient (1997 bounce illusion + low thump + crisp mid + pitch variation). |
| *"The controller never vibrates, vibrates monotonously, or buzzes on the desk while I play with mouse & keyboard"* | **Haptics / Rumble** | On dual-motor ERM gamepads, separate **`lowFrequency`** (left heavy motor — explosions/thumps) from **`highFrequency`** (right sharp motor — sparks/UI/bullets) in `0–1`, and always **reset to 0** on completion (forgetting timer/coroutine cancellation drains battery and sticks rumble on). On voice-coil linear actuators (DualSense), use crisp short impulse clicks. **Critical:** Block all rumble when active input scheme is not `Gamepad`. |

### B. Camera Fluidity & Sightlines (Scroll Back Principles)

| Everyday Symptom (User Language) | Technical Concept | Agent Intervention (Root Cause & Concrete Action) |
|---|---|---|
| *"The camera bounces up and down every time I jump, tiring my eyes; or at 144 Hz the camera snaps way too fast"* | **Camera Lag / Smoothing** (Dead Zone, Platform Snapping & Exp Decay) | Apply Itay Keren's ("Scroll Back") principles: (1) Replace hard Position Lock with a **Camera Window / Dead Zone** (~1/4 screen width; cuts vertical camera travel across a 20s jump sequence from 4,000 px by >80%). (2) In platformers, use **Platform Snapping** (Super Mario World / Rayman): ignore vertical jump arcs and ease smoothly **on landing** (*"jumping is temporary, landing is a decision"*). (3) **Frame-rate independent smoothing:** Never write `lerp(a, b, 0.1)` (runs 2x faster at 60 FPS than 30 FPS)—always use **`1 - exp(-speed * dt)`**. |
| *"I can't see ahead while running and slam into enemies; or turning around whips the camera violently"* | **Camera Look-Ahead** (Hysteresis / Dual-Anchor) | Shift camera focus **1/5 – 1/4 of screen width** in the movement/aim direction with a `~0.5s` eased transition. Prevent camera whiplash on quick left-right taps using **dual-anchor hysteresis** (Super Mario World: player must cross a displacement threshold before flipping look-ahead direction). |

### C. Control Responsiveness, Forgiveness & Combat Flow

| Everyday Symptom (User Language) | Technical Concept | Agent Intervention (Root Cause & Concrete Action) |
|---|---|---|
| *"Movement feels slippery like ice, jumps feel floaty, or the character snags on walls"* | **Responsive Controls** (Run Curves & Custom Jump Math) | Never ship raw rigidbody defaults. **Run curves:** Celeste uses `6`-frame accel / `3`-frame decel; Hollow Knight uses instant accel. Unity force-based run (Dawnosaur): `speedDiff = target - vel`, `force = pow(|speedDiff| * accelRate, velPower) * sign` + artificial stopping friction. **Custom jump math:** Higher **Fall Gravity** (`1.5x–2.5x`), **Max Fall Speed** cap, **Variable Jump Height / Jump Cut** on early release (cut upward velocity by `50%` or spike gravity), and **Apex Hang Time** (`|vy| < threshold` halves gravity + slight horizontal boost). In Unity 2D, prevent snags with Circle Collider + `0`-friction PhysicsMaterial2D + `Continuous` + `Never Sleep` + `Interpolate`. |
| *"I pressed jump right at the ledge and still fell off; controls feel broken"* | **Coyote Time** | Keep jump permission open for **`0.08–0.15s` (3–6 frames @ 60fps)** after leaving a ledge. Add 4 upward raycasts for **Corner Correction** (gently nudges character past ceiling corners) and **Wall Jump Grace** (Celeste: 2px tolerance at 320px width; lerp directional input back instead of hard-locking controls). |
| *"I pressed jump a millisecond before landing (or dodge before my attack finished) and my input was eaten"* | **Input Buffering** | Store early jump/attack/dodge presses in a **`0.10–0.15s` (6–9 frames @ 60fps)** timer and fire automatically on landing or recovery frame. In fighting games, support motion shortcuts (`236` QCF, `323` DP) and optional **Negative Edge** (button-release specials, toggleable like SF6). |
| *"I can't dodge or block until my full attack animation ends, so I get locked and take cheap hits"* | **Animation Canceling** | Split every attack into `Startup -> Active -> Recovery` frames and tag **Cancel Windows** on recovery/active frames (SF6 debug colors: Red = normal cancel, Blue = conditional/super cancel). Allow dodge, block, or special cancels to interrupt immediately during open windows. |

### D. Motion Physics, Easing & Animation Principles

| Everyday Symptom (User Language) | Technical Concept | Agent Intervention (Root Cause & Concrete Action) |
|---|---|---|
| *"UI panels, doors, camera transitions, or projectiles look robotic/linear, or Lerp never finishes"* | **Easing Curves** | Replace constant linear speed with Robert Penner curves (`OutCubic` snappy pop, `OutElastic`/`OutBack` lively bounce, `InOutQuad` smooth camera) or Schlick's `Bias`/`Gain` functions. **Zeno's Paradox warning:** `Lerp(cur, target, speed * dt)` suits continuous tracking, but for one-shot events (doors, UI) it never reaches `1.0` and wastes CPU -> use duration-based **Tweens** (`DOTween`, Godot `Tween`) with `OnComplete`. |
| *"Jumping, landing, or taking damage makes the character/prop look like a rigid wooden block"* | **Squash & Stretch** | Stretch vertically on jump takeoff (`scaleY = 1.25`) and squash on landing (`scaleY = 0.78`) while **preserving volume (`scaleX * scaleY = 1` in 2D; `scaleX * scaleY * scaleZ = 1` in 3D)**, returning to `(1, 1)` over `0.10–0.18s` via `OutBack`/`OutElastic`. Scale ONLY the visual child node—never the collider! |
| *"Enemy attacks hit with zero warning (feels unfair) or the player's heavy swing feels weak"* | **Anticipation** | Add wind-up pull-back, weapon glint, or telegraph poses (**Anticipation**) before heavy actions and enemy attacks. Keep player anticipation ultra-short (`2–5 frames`, `33–83 ms`) to protect responsiveness; make enemy anticipation clearer (`150–400 ms` + audio/visual telegraph) for fair readability. Pair damage with **Invincibility Frames (i-frames)** + blink to prevent unfair chain-hits. |
| *"Characters freeze dead the instant a swing or stop finishes—zero momentum"* | **Follow-Through** | Let weapons, arms, capes, hair, or torso lean carry momentum past the impact pose before settling (**Follow-Through & Overlapping Action**). Use `1s` (new pose every frame) for fast action and `2s`/`3s` spacing for stylized/heavy hits. |

---

## Quick Calibration & Budget Table

| Mechanic / Parameter | Platformer (Celeste/Hollow Knight) | Action / Hack & Slash / TPS | Fighting | FPS / Shooter |
|---|---|---|---|---|
| **Hit Stop (Light / Heavy)** | `25–40 ms` / `60–80 ms` | `40–60 ms` / `100–150 ms` | `110–130 ms` / `200–250 ms` | `0–20 ms` (hitmarker driven) |
| **Screen Shake (Trauma²)** | `0.15–0.45` (short, crisp) | `0.25–0.70` (scaled by weight) | `0.20–0.60` (on hit only) | `0.10–0.35` (recoil separate, HUD fixed) |
| **Coyote Time** | `0.08–0.15s` (5–9 frames) | `0.08–0.12s` | N/A | `0.06–0.10s` (movement FPS) |
| **Input Buffer** | `0.10–0.15s` (6–9 frames) | `0.12–0.20s` (combo/dodge) | `0.08–0.16s` + shortcuts | `0.05–0.10s` (fire/reload) |
| **Fall Gravity Multiplier** | `1.6x – 2.5x` (+ `50%` Jump Cut) | `1.3x – 1.8x` | `1.5x – 2.0x` | `1.1x – 1.5x` |
| **Camera Look-Ahead** | `1/5 – 1/4` screen (`~0.5s`) | Subtle aim/velocity bias | Dynamic 2-player framing | Aim/ADS + FOV kick |
| **Juice Dial Default** | `0.8` (+ Shake Off) | `0.8` (+ Shake Off) | `0.85` (+ Shake Off) | `0.7` (+ Shake/Flash Off) |

---

## Implementation Checklist (Audit & Build)

- [ ] Does Hit Stop scale with attack weight, and does multiplayer use local actor freezing instead of global `Time.timeScale`?
- [ ] Does Screen Shake use `trauma² * PerlinNoise`, keep the HUD stationary, and provide a `Shake Off / Reduced Motion` toggle?
- [ ] Does Juice celebrate hits/successes only (quiet misses) and route through a single global `Juice Dial`?
- [ ] Is camera smoothing frame-rate independent via `1 - exp(-speed * dt)` (identical speed at 30 FPS vs. 144 FPS)?
- [ ] Do platformer/action jumps include Coyote Time (`0.08–0.15s`), Input Buffering (`0.10–0.15s`), Fall Gravity multiplier, and Jump Cut?
- [ ] Do attacks define Cancel Windows (`Startup / Active / Recovery`) plus fair Anticipation and Follow-Through?
- [ ] Does Squash & Stretch preserve volume and scale only the visual child node (never mutating colliders)?
- [ ] Do Haptics/Rumble fire only when active input is `Gamepad` and reset motors to `0` on completion/disable?

---

## Meaningful Play & Choice-Molecule Feedback Framing (Salen & Zimmerman)

Technical game feel only succeeds when it serves **meaningful play** (*Rules of Play*): every player action must be both **discernible** (immediately perceivable via hit-stop, flash, audio transient, camera response, or UI delta) and **integrated** (changing future state such as health, poise, positioning, or combo resources).

When playtesters describe combat or movement as "floaty," "mushy," or "confusing," audit all five links of the **Choice Molecule** before tuning numbers:
1. **Pre-action state:** Is the current threat, footing, or stamina readable before input?
2. **Affordance / Telegraph:** Are attack wind-ups, cancel windows, or jump ledges clearly signaled?
3. **Input execution:** Do Coyote Time, Input Buffering, and run curves honor player intent?
4. **System outcome:** Does the hit/dodge produce an integrated state change (knockback, i-frames, resource shift)?
5. **Feedback conveyance:** Do visual VFX, animation pose, and spatial audio fire on the exact same impact frame to close the loop?
