> **Parent Agent:** `agents/gameplay-feel-vfx.md`  
> **Engine:** Unity (2022 LTS / Unity 6 — URP, HDRP, Built-In)  
> **Scope:** VFX Graph & Shuriken Particle System, Single-Shader Atlas & Custom Vertex Streams, Soft Particles & Screen-Space Distortion, Physics2D/3D & Raycast Vehicles, Cinemachine, Input System & Haptics

---

# Unity — VFX, Physics & Game Feel Engine Profile

## 1. VFX Graph, Shuriken & Single-Shader VFX Kit Setup

### A. CPU (Shuriken) vs. GPU (VFX Graph) Selection
- **Shuriken (`ParticleSystem`):** Best for 2D, Mobile, Switch, low particle counts (`<= 500`), or effects requiring C# collision/trigger callbacks. Always pool with `Stop Action = Disable` + `ObjectPool<ParticleSystem>` (never `Instantiate/Destroy` in combat loops).
- **VFX Graph (URP/HDRP):** Best for high-volume (`1,000 – 100,000+`) sparks, rain, smoke, and GPU fluid/curl-noise effects. Set `Culling Flags = Cull Simulation and Output` and define fixed `Bounds`.

### B. Single-Shader VFX Kit (Mobile / Indie / High Batching)
Eliminate multi-material draw call spikes with a single-shader + single-atlas pipeline:
- **Atlas:** `4x4` 2K texture (`16` tiles at `512x512`). Import settings: **`sRGB (Color Texture) = OFF`**, **`Filter Mode = Point`** (prevents neighbor tile bleeding), and sample the **Green channel (`.g`)** for minimal compression loss.
- **Per-Particle HDR Emission (Custom Vertex Streams):**
  - Enable `Renderer -> Custom Vertex Streams` in Shuriken and add `Custom1.x` (read via `UV0.z` or `Split.B` in Shader Graph).
  - Enable the `Custom Data` module (`Mode = Vector`, `Number of Components = 1`) and drive HDR emission (`1.0 -> 6.0`) over particle lifetime so only intended particles trigger Bloom.

### C. Soft Particles & Screen-Space Distortion (Pipeline Differences)
| Pipeline | Soft Particles (Depth Fade) | Screen-Space Distortion / Ripple | Critical Trap |
|---|---|---|---|
| **URP** | URP Asset -> **`Depth Texture = ON`**. Shader Graph: `Saturate((Scene Depth [Eye] - Screen Position [Raw].w) * FadeScale)` x Alpha | URP Asset -> **`Opaque Texture = ON`**. `Screen Position + ScrollNoise` -> **`Scene Color`**; Cast Shadows = OFF | If `Opaque Texture` is OFF, output renders pure **black**! |
| **HDRP** | Depth Buffer enabled automatically; Shader Graph `Scene Depth (Eye)` + `Soft Particles` checkbox | Use **`HD Scene Color`** instead of `Scene Color` + **`Exposure = ON`** | If `Exposure` is OFF, output blows out pure **white**! |
| **Built-In** | `Camera.depthTextureMode = DepthTextureMode.Depth` + `Soft Particles Factor` | Secondary nested camera -> `RenderTexture` on separate layer (avoid `GrabPass` on mobile) | `GrabPass` causes heavy stalls on mobile tile-based GPUs |

- **Shield / Barrier Intersection Shader:** Invert the depth fade formula: `1 - Saturate((SceneDepth - ScreenPos.w) * Scale)` -> multiply by HDR color + scrolling noise + `Render Face = Both`.

---

## 2. Physics, Destruction, Vehicles & 2D Platformer Stability

### A. Project Settings & Fixed Timestep
- `Project Settings -> Time -> Fixed Timestep = 0.0166667` (60 Hz; `0.0083333` = 120 Hz for competitive action/racing), `Maximum Allowed Timestep = 0.05` (spiral-of-death guard).
- **Rigid Body & Tunneling:** Set `Collision Detection = Continuous` or `Continuous Dynamic` on fast projectiles; enable `Interpolate = Interpolate` for smooth rendering.
- **2D Platformer Quick Fixes (Dawnosaur / Celeste Pattern):**
  - Use a **Circle Collider 2D** (or rounded Capsule) at the character's base to prevent snagging on Tilemap seams.
  - Assign a **`Friction = 0`, `Bounciness = 0` Physics Material 2D** to prevent wall-sticking.
  - `Rigidbody2D`: `Collision Detection = Continuous`, `Sleeping Mode = Never Sleep`, `Interpolate = Interpolate`.
- **Raycast Vehicle Physics:** If `WheelCollider` is unstable, use 4 `Physics.Raycast` suspensions with Hooke's Law: `F = k * (rest - len) - c * v_rel`, `v_p = rb.GetPointVelocity(hitPoint)`, `c = zeta * 2 * Mathf.Sqrt(m * k)`. Clamp ray length to `rest + wheelRadius` and lateral grip to `maxGrip`.
- **Destruction & Debris:** Swap intact prefab (1 mesh) for a pooled fractured prefab on threshold (Model Swapping), apply `AddExplosionForce`, freeze fragments below `rb.linearVelocity.sqrMagnitude < 0.05f` (`rb.isKinematic = true`), or return to pool after `5s`.

---

## 3. Game Feel Setup (Cinemachine, Controls, Tweens & Haptics)

| Game Feel System | Unity Implementation Details |
|---|---|
| **Hit Stop** | Single-player brief freeze: `Coroutine` using `WaitForSecondsRealtime(0.05f)`. **Multiplayer / Action (Recommended):** Freeze `animator.speed = 0f` + movement script strictly on attacker/defender (leave `Time.timeScale` untouched). |
| **Screen Shake (Trauma²)** | **Cinemachine 3 (`CinemachineImpulseSource` + `CinemachineBasicMultiChannelPerlin`):** `6D Shake` Perlin profile, amplitude = `trauma * trauma * maxAmp * Settings.ShakeScale`. Keep HUD in a separate `Screen Space - Overlay` Canvas. |
| **Camera Lag & Look-Ahead** | **Cinemachine (`CinemachinePositionComposer` / `FramingTransposer`):** `Dead Zone Width/Height` (~0.25 screen), exponential `Damping`, `Lookahead Time = 0.4–0.5s`, `Lookahead Smoothing`. In custom camera code always use `1f - Mathf.Exp(-speed * Time.deltaTime)` (never `Lerp(a, b, 0.1f)`!). |
| **Responsive Run & Jump** | Force-based run: `speedDiff = targetSpeed - rb.linearVelocity.x`; `force = Mathf.Pow(Mathf.Abs(speedDiff) * accelRate, velPower) * Mathf.Sign(speedDiff)`. Falling `rb.gravityScale = fallGravityMult` (`1.6–2.4`), early release `rb.linearVelocity.y *= 0.5f`, halve gravity near apex (`|vy| < threshold`). Track `coyoteTimer` (`0.10–0.15s`), `jumpBufferTimer` (`0.10–0.15s`), and 4 upward raycasts for Corner Correction. |
| **Easing & Squash/Stretch** | Use **DOTween / PrimeTween** (`SetEase(Ease.OutBack)` + `OnComplete`) instead of Zeno-prone `Lerp` for one-shot UI/door/scale transitions. Apply Squash & Stretch strictly to a visual child `Transform` preserving volume (`scaleX = 1f / scaleY`). |
| **Haptics / Rumble** | **New Input System:** `Gamepad.current?.SetMotorSpeeds(lowFreq, highFreq)` (`0–1`). **Mandatory:** Gate on `playerInput.currentControlScheme == "Gamepad"`, and always call `SetMotorSpeeds(0f, 0f)` on timer completion, `OnDisable`, and `OnApplicationQuit`. |

---

## 4. Profiling & Debug Tools

| Purpose | Tool / View | What to Monitor |
|---|---|---|
| **CPU & Physics Budget** | `Window -> Analysis -> Profiler` (`Physics`, `Physics2D`, `ParticleSystem.Update`) | Fixed tick duration (`<= 2.5 ms`), `Instantiate` GC alloc spikes |
| **Overdraw & Batching** | `Window -> Analysis -> Frame Debugger` + Scene View `Overdraw` / Rendering Debugger | Transparent particle layer count and SRP Batcher breaks |
| **VFX Graph Profiling** | `VFX Graph -> Debug -> Particle Count` + GPU Profiler | Compute Shader dispatch cost and active GPU particle count |
| **2D/3D Physics Debug** | `Window -> Analysis -> Physics Debugger` | Sleeping vs. active rigidbody colors, collider snags, and hidden cloth/mesh scans |
