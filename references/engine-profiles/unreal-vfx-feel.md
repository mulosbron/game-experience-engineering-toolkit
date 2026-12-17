> **Parent Agent:** `agents/gameplay-feel-vfx.md`  
> **Engine:** Unreal Engine 5 (UE 5.3 – 5.8)  
> **Scope:** Niagara VFX, Optical Flow Flipbooks, Soft Particles, Niagara Fluids, Chaos Destruction & Field Systems, Chaos Vehicles, Post-Process Lens/Screen-Space VFX, Game Feel (Hit Stop, Camera Shake, Enhanced Input, Force Feedback)

---

# Unreal Engine 5 — VFX, Physics & Game Feel Engine Profile

## 1. Niagara VFX, Pooling, Scalability & Fluid Setup

### A. Effect Types, Pooling & Budgets (Mandatory Foundation)
Assign a `UNiagaraEffectType` to every production Niagara system; never ship bare systems:
- **Effect Type Settings:**
  - `Update Frequency`: `SpawnOnly` for static/non-looping VFX, `Tick` for dynamic tracking VFX.
  - `Cull Reaction`: `Kill` / `KillAndClear` for one-shots (impacts, footsteps); `Asleep` or `Pause` for looping VFX (torches, AoE spells).
  - `Significance Handler`: `NiagaraSignificanceHandlerDistance` or `Age`.
  - `Visibility Culling`: `0.0s` for one-shots; `1.0s` delay for looping gameplay VFX (prevents restart pops during camera sweeps).
  - `Cull Proxy Mode`: Use `Instanced_Rendered` when dozens of identical torches/lamps share one simulation.
- **Pooling & High-Frequency Spawning:**
  - Default `Max Pool Size = 32`; warm pools at level load via `Pool Prime Size`.
  - One-shot -> `ENCPoolMethod::AutoRelease`; looping buffs/fires -> `ManualRelease` (never call `DestroyComponent` manually on pooled systems).
  - Shell casings / muzzle flashes / dense footsteps: use **Niagara Data Channels (UE5.3+)** (`Islands` grid partitioning + `Complete If Unused = True`) or **Lightweight Emitters (UE5.4+)** (Lyra: `1.3 ms -> 0.2 ms` GT, `2.7 MB -> 0.27 MB`; mutually exclusive with Data Channels).
  - Never pack thousands of disparate systems into a single Effect Type (7,000 systems = 30 ms GT spike).

### B. `DefaultEngine.ini` / Console Variables (CVars)
```ini
[/Script/Engine.RendererSettings]
fx.Niagara.QualityLevel=3                 ; 0=Low, 1=Med, 2=High, 3=Epic, 4=Cinematic (sg.EffectsQuality)
fx.Budget.Enabled=1                       ; Global VFX frame-time budget guard
fx.Budget.InEditor=1                      ; Catch budget overruns early in editor
fx.Budget.AdjustedUsageDecayRate=0.5      ; Prevents sawtooth spawn/cull flickering
fx.MaxCPUParticlesPerEmitter=1000         ; CPU emitter safety cap
fx.MaxGPUParticlesSpawnPerFrame=50000     ; GPU spawn ceiling
```

### C. Flipbook Optical Flow, Soft Particles & Niagara Fluids
- **Optical Flow Flipbook:** Motion Vector texture -> `sRGB = OFF`, Compression `HDRCompressed (RGB, BC6H)`, `Max Texture Size = 128` or `256` (~683 KB), exported with **Invert Y** + **Straight Alpha** (not Premultiplied). Pass the reciprocal of encode intensity to `FlipBook_MotionVectors` (e.g., IlluGen `500%` -> `0.2`). Clamp Dynamic Parameter `Phase` to `0.0 – 0.98`.
- **Soft Particles:** Multiply Opacity by **`Depth Fade`** in translucent materials (`Fade Distance`: 30–60% of particle radius).
- **Niagara Fluids (`Grid3D_Gas_Master`):**
  - Source emitter: `Static Mesh Location` or `Initialize/Update Mesh Reproduction Sprite` for skeletal meshes, **`Local Space = OFF`** (world-space turbulence).
  - Keep `Resolution Max Axis` within `64–192` (`200–250+` can freeze the editor); fine-tune via **`Resolution Multiplier`**.
  - Set `Pressure Solve Iterations = 5–10`, **`Use Streaking = True`** on fast-moving emitters, **`Render Temperature = Blackbody`** for fire, and `Attribute Composition = Max` for dense smoke (`Add` for soft mist).

---

## 2. Chaos Destruction, Physics & Screen-Space VFX

### A. Chaos Destruction & Debris Optimization
- **Architectural Split:** Gameplay state (HP, score, loot) -> **Destroyable Actor**; physical fracturing -> **Destructible (`Geometry Collection`)**.
- **Fracture Modes:** Concrete/stone -> `Uniform` / `Cluster`; Glass/barrels -> `Radial` (`Angular Steps = 16`, `Radial Steps = 0`); Wood -> `Slice` (`±15°` random angle); Custom cuts -> `Mesh` + `Geo Merge` (merges tiny slivers).
- **Triggering & Collision:**
  - Use **`Apply Radial Impulse`** (`Apply Strain = True`) instead of legacy `Apply Damage`. Scale to object size (small prop: Radius `50`, Strength `100`; large wall: Radius `1000`, Strength `10000`).
  - Set Geometry Collection collision to **`Pawn = Ignore`** (prevents player capsules from launching debris).
- **FPS Recovery (`FS_SleepDisable_Generic`):** `Sleep` alone is insufficient; place **`FS_SleepDisable_Generic`** Field System in **`Disable`** mode with velocity threshold `2–5` (recovers 13–20 FPS back to 60–70 FPS), plus a `Kill` field below the map.

### B. Rigid Body, Vehicle & Post-Process Screen-Space Effects
- **Physics Substepping:** `Project Settings -> Physics -> Substepping = True` (`Max Substep Delta Time = 0.016667`, `Max Substeps = 6`) to prevent variable-FPS instability. Enable `Use CCD = True` on fast projectiles.
- **Impact Effects:** Call `Spawn System at Location` at `HitResult.ImpactPoint + HitResult.ImpactNormal * 2.0f`, `bAutoDestroy = true`, `PoolingMethod = AutoRelease`; map `HitResult.PhysMaterial->SurfaceType` via DataTable to VFX + Decal + Audio.
- **Post-Process Lens / Distortion (Bodycam/Fisheye/Damage):**
  - `Material Domain = Post Process`, Blendable Location `After Tonemapping` (or `Before Tonemapping`).
  - Graph: `ScreenPosition (ViewportUV) - 0.5` -> `RadialGradientExponential` -> `Multiply (Intensity)` -> `Subtract` (from ViewportUV) -> `SceneTexture: PostProcessInput0` -> `Emissive Color`, assigned to an unbound `PostProcessVolume`.

---

## 3. Game Feel Setup (Hit Stop, Camera, Controls & Haptics)

| Game Feel System | UE5 Implementation Details |
|---|---|
| **Hit Stop** | Single-player brief freeze: `UGameplayStatics::SetGlobalTimeDilation(World, 0.01f)` + real-time timer (`FApp::GetDeltaTime()`). **Multiplayer / Action (Recommended):** Set `CustomTimeDilation = 0.0f` strictly on attacker and defender actors (`0.04–0.12s`). |
| **Screen Shake (Trauma²)** | `UCameraShakeBase` + `UPerlinNoiseCameraShakePattern` (never pure random jitter). Pass `trauma²` into `Scale`. Keep HUD on an unshaken Viewport layer; multiply by `Settings -> Screen Shake Scale (0.0–1.0)`. |
| **Camera Lag / Look-Ahead** | `USpringArmComponent`: `bEnableCameraLag = true`, `CameraLagSpeed = 8.0–14.0`, clamped with `CameraLagMaxDistance`. Drive Look-Ahead `SocketOffset` / `TargetOffset` via `FMath::VInterpTo` (frame-rate independent exponential decay). |
| **Coyote Time & Input Buffer** | Track `LastGroundedTime` (`0.08–0.15s`) and `JumpBufferTimer` (`0.10–0.15s`) on `UCharacterMovementComponent`. Apply Jump Cut in `StopJumping()` via `Velocity.Z *= 0.5f`; raise `GravityScale` to `1.6–2.4` while falling. |
| **Animation Canceling** | Author `AnimNotifyState` windows (`ANS_CancelWindow_Dodge`, `ANS_CancelWindow_Combo`) on `AnimMontage`. Allow `Montage_Stop(0.08f)` transitions only while the relevant window is open. |
| **Haptics / Rumble** | `APlayerController::PlayDynamicForceFeedback` (`AffectsLeftLarge` = heavy thump, `AffectsRightSmall` = crisp hit) or `UForceFeedbackEffect`. Gate behind `CommonInput` / `EnhancedInput` active device == `Gamepad`. |

---

## 4. Profiling & Debug Commands

| Purpose | Command / Tool | What to Monitor |
|---|---|---|
| **Niagara Overview** | `stat NiagaraOverview` | Game Thread (GT), Render Thread (RT), and especially **GT Concurrent** (4-core/Switch bottleneck) |
| **Per-System/Emitter Cost** | `stat Niagara`, `stat NiagaraSystems`, `stat NiagaraEmitters` | Most expensive individual systems and emitters |
| **Niagara Debugger** | `Tools -> Debug -> Niagara Debugger` | `Show Overview`, `Effects Outliner`, active GPU Compute sims, and cull states |
| **Unreal Insights** | `stat named events` + Trace | Frame-by-frame Niagara & Chaos spike capture (`stat named events` is required to see emitter names!) |
| **Overdraw Audit** | Viewport -> `Optimization Viewmodes -> Shader Complexity & Quads` | White/purple particle stacking (target: `<= 4` translucent layers) |
| **Chaos Physics Debug** | `p.Chaos.DebugDraw.Enabled 1`, `stat Chaos` | Active/sleeping/disabled fracture shards and physics tick time |
