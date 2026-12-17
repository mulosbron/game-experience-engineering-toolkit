> **Parent Agent:** `agents/gameplay-feel-vfx.md`  
> **Scope:** VFX & Physics — 15 core concepts (Particle Systems, GPU Particles, Niagara-style VFX, Flipbook Textures, Soft Particles, Fluid Simulation, Smoke / Fire Simulation, Destruction, Fracture, Rigid Body Physics, Vehicle Physics, Soft Body, Debris, Impact Effects, Screen-Space Effects)  
> **Game Type Note:** 2D games favor Flipbooks, lightweight CPU/GPU particles, and 2D Rigid Bodies over 3D Fluids/Fracture/Chaos; 3D/AAA titles leverage Niagara/VFX Graph, Soft Particles, Chaos/Jolt destruction, and fluid simulation. Filter first via `tools/vfx-feel-game-type-filter.md`.

---

# VFX & Physics — Technical Diagnostics & Implementation Reference

## 1. Diagnostic & Intervention Matrix (Symptom -> Technical Concept -> Agent Intervention)

### A. Particle Systems, GPU & Niagara Architecture

| Everyday Symptom (User Language) | Technical Concept | Agent Intervention (Root Cause & Concrete Action) |
|---|---|---|
| *"Explosions or gunfire cause massive FPS spikes; particles choke the CPU"* | **Particle Systems** & **Niagara-style VFX** | Missing Effect Types and Pooling. Assign an **Effect Type** to every system: define `Max Distance`, `Max System Instances`, `Significance Handler` (Distance/Age), and `Cull Reaction` (`Kill` for one-shots, `Asleep`/`Pause` for loops). Enable `Pooling` (default `32`, `AutoRelease` for one-shots, `ManualRelease` for loops). For high-frequency shell casings/footsteps, use **Niagara Data Channels (UE5.3+)** (`Islands` grid mode) or **Lightweight Emitters (UE5.4+)** (Lyra benchmark: `1.3 ms -> 0.2 ms` GT, 10x less memory). |
| *"Thousands of sparks, rain drops, or leaves max out the Game Thread while the GPU sits idle"* | **GPU Particles** | Move dense effects requiring no gameplay collision (rain, dust, sparks, ambient debris) to **GPU Compute Sim**. In UE5, set emitter to `GPUCompute Sim` and define **`Fixed Bounds`** (dynamic bounds are unavailable on GPU, causing effects to vanish at screen edges). In Unity use `VFX Graph` (Compute Shader); in Godot use `GPUParticles3D`/`2D`. |
| *"Turning the camera restarts torches/pickups from frame 0 or makes them pop out abruptly"* | **Niagara-style VFX** (Visibility Culling & Cull Proxy) | `Visibility Culling` delay is set to `0s`. Immediate culling is fine for one-shots (footsteps, impacts), but looping/gameplay-critical VFX (torches, pickups, AoE zones) need **`Visibility Culling Delay = 1.0s`**. When dozens of identical torches exist, use **Cull Proxy Mode** to share a single simulation across instances. |
| *"Particles wreck performance on Mobile or Steam Deck; too many materials and draw calls"* | **Particle Systems** (Single-Shader Atlas & Scalability) | Set per-emitter `Scalability Mode = Self` to cull secondary spark/smoke sub-emitters at distance while preserving the main silhouette. Configure `fx.Niagara.QualityLevel` (`0–4`) and platform overrides. On Unity/Godot/Mobile, build a **Single-Shader VFX Kit**: 4x4 2K atlas (16 x 512px), `sRGB = OFF`, `Filter = Point` (prevents tile bleeding), sample the **Green channel** (least compression loss), and drive per-particle HDR brightness via **Custom Vertex Streams** (`Custom1.x -> UV0.z`). |
| *"When over budget, effects flicker on and off in a sawtooth pattern"* | **Niagara-style VFX** (FX Budgets) | `fx.Budget.Enabled = 1` lacks decay smoothing. Tune `fx.Budget.AdjustedUsageDecayRate` to dampen budget oscillation, and never dump thousands of unrelated systems into one Effect Type (7,000 systems in one Effect Type causes a 30 ms spike—split by category). |

### B. Flipbooks, Optical Flow & Soft Particles

| Everyday Symptom (User Language) | Technical Concept | Agent Intervention (Root Cause & Concrete Action) |
|---|---|---|
| *"Explosions or smoke look choppy like 15 FPS, while high-res flipbooks blow VRAM"* | **Flipbook Textures** (Optical Flow Motion Vectors) | Smooth low-frame flipbooks (e.g., 8x8 = 64 frames) with an **Optical Flow Motion Vector** map (IlluGen, EmberGen, TFlow). Export Motion Vectors as **Linear (`sRGB = OFF`)**, relative mode, with **Invert Y** for UE5. Boost encode intensity (e.g., IlluGen `500%` -> reciprocal `0.2` in UE5 `FlipBook_MotionVectors`), use HDR compression, and cap `Max Texture Size = 128–256` (~683 KB). |
| *"Flipbooks have dark halos around edges and pop back to frame 0 at the end of the loop"* | **Flipbook Textures** (Straight Alpha & Phase Clamp) | Premultiplied Alpha creates dark halos; export flipbooks with **Straight Alpha**. Prevent end-of-loop wrap pops by clamping Dynamic Parameter `Phase` to `0 -> 0.98` (stops wrap-around to frame 0 at 1.0). Break visual repetition with `Random X` UV flips and `-30° .. +30°` random rotation. |
| *"Smoke, fire, or magic cuts a razor-sharp flat line where it intersects walls or floors"* | **Soft Particles** | Particle quads intersect scene geometry without depth fading. In UE5, add **`Depth Fade`** (`Fade Distance` = 30–60% of particle radius). In Unity URP, enable **`Depth Texture = ON`** and multiply Alpha by `Saturate((SceneDepth(Eye) - ScreenPosition(Raw).w) * FadeScale)`. In Godot, enable `Proximity Fade`. For energy shields/barriers, invert the formula (`1 - Clamp(...)`) + HDR color + scrolling noise + `Render Face = Both`. |

### C. Fluid, Smoke & Fire Simulation

| Everyday Symptom (User Language) | Technical Concept | Agent Intervention (Root Cause & Concrete Action) |
|---|---|---|
| *"Real-time water/lava/blood simulation crawls at 5 FPS or particles clump into ugly blobs"* | **Fluid Simulation** (Eulerian Grid vs. SPH & Spatial Hash) | Wrong solver choice or unoptimized neighbor search. For **SPH (particle-based)** liquids, prevent clumping with a `Spiky` kernel derivative + **Near Density / Near Pressure** repulsion + **predicted positions** (`pos + vel * dt_lookahead`) and a GPU **Spatial Hash Grid** (`3x3` cells + Bitonic Merge Sort; 5 FPS -> 500 FPS jump). For **Eulerian (grid-based)** Navier-Stokes, use a staggered **MAC grid**, Semi-Lagrangian backtrace advection, and GPU Compute **Red-Black Gauss-Seidel + SOR (`omega ~ 1.7`)**. If real-time isn't required, bake Houdini **FLIP** (`APIC Swirly`, `Time Scale 0.1–0.2`, `FLIP Compress` 3–4x reduction, VDB mesh at `0.5 * particle separation`) into flipbooks/VAT/Alembic. |
| *"Volumetric fire/smoke freezes the editor or breaks into stepped blobs behind fast-moving characters"* | **Smoke / Fire Simulation** (Niagara Fluids / Volumetric) | In UE5 `Grid3D_Gas_Master`, never push `Resolution Max Axis` recklessly (`200 -> 250` can hang the editor); keep it moderate and scale via **`Resolution Multiplier`**. `Pressure Solve Iterations = 5–10` is sufficient. Fix fast-emitter stepping by enabling **`Use Streaking = True`** and setting `Local Space = OFF` (world-space turbulence). Use **`Render Temperature = Blackbody`** for fire luminance and `Attribute Composition = Max` for dense smoke (`Add` for soft mist). |

### D. Destruction, Fracture & Debris

| Everyday Symptom (User Language) | Technical Concept | Agent Intervention (Root Cause & Concrete Action) |
|---|---|---|
| *"Breaking a wall or barrel drops FPS from 60 to 15 permanently"* | **Destruction** & **Debris** (Sleep/Disable & Jolt/Model Swap) | Fractured shards remain active physics bodies indefinitely. **UE5 Chaos:** `Sleep` alone won't save FPS—add **`FS_SleepDisable_Generic`** Field System set to **`Disable`** mode with velocity threshold `2–5` (recovers 13–20 FPS back to 60–70 FPS), plus a `Kill` field for out-of-bounds shards. **Godot 4:** Switch physics engine to **Jolt Physics** and use **Model Swapping** (intact mesh = 2–5 draw calls; on impact swap to fractured `RigidBody3D` + convex hulls, apply radial impulse, `queue_free()` after `~5s`). |
| *"Fracture shapes don't match the material (glass breaks like rock, wood into cubes) or touching a wall explodes it"* | **Fracture** & **Destruction** (Material Fracture & Collision) | Match fracture mode to material: Concrete/stone -> `Uniform` or multi-level `Cluster`; Glass/barrels -> `Radial` (`Angular Steps = 16`, `Radial Steps = 0`); Wood/planks -> `Slice` (`±15°` random angle); Custom cuts -> `Mesh` Boolean + `Geo Merge` (cleans thin slivers). Prevent player capsules from exploding debris by setting **`Pawn = Ignore`** on the Geometry Collection. In UE5, replace legacy `Apply Damage` with **`Apply Radial Impulse` (`Apply Strain = True`)** scaled to object size (small prop: radius `50` / strength `100`; large wall: radius `1000` / strength `10000`). |
| *"Health bars and gameplay logic are hopelessly tangled with fracture physics"* | **Destruction** (Architectural Split) | Separate **Destroyable** (HP, damage type, score, loot — gameplay logic) from **Destructible** (`Geometry Collection` / fractured mesh physics). Render a single intact static mesh until the HP threshold triggers the destruction swap. |

### E. Rigid Body, Vehicle, Soft Body, Impact & Screen-Space Effects

| Everyday Symptom (User Language) | Technical Concept | Agent Intervention (Root Cause & Concrete Action) |
|---|---|---|
| *"Fast bullets/objects tunnel through walls, or variable FPS causes physics explosions"* | **Rigid Body Physics** (Fixed Timestep & CCD) | Variable `dt` integration destabilizes physics; run all physics inside a **Fixed Timestep Accumulator** (`dt = 1/60` or `1/120`). Use **Quaternion** integration to prevent rotation matrix drift (`det(R) != 1`). Prevent tunneling on fast projectiles via **CCD (Continuous Collision Detection) / Sweep**, thicker colliders, or terminal velocity caps. |
| *"Cars get sucked onto ramps, jitter while cornering, or wheel colliders snag on curbs/stairs"* | **Vehicle Physics** (Raycast Suspension) | Replace unstable Wheel Colliders with **4 downward Raycast** suspensions. Hooke's Law: `F = k * (rest - len) - c * v_rel`, point velocity `v_p = v_lin + omega x (p - pos)`, damping `c = zeta * 2 * sqrt(m * k)` (Arcade `zeta = 0.1–0.2`, Sim `zeta = 0.2–1.0`). Prevent ramp suction by clamping ray length to **`rest + wheel_radius`**; stop corner jitter by clamping lateral grip to **`maxGrip`**. |
| *"Jelly/rubber/cloth divides by zero and explodes on compression, or FPS drops to 15 in an empty scene"* | **Soft Body** (Verlet / PBD & Hidden Mesh Check) | Force-based springs explode under extreme compression; use **Verlet integration** (`v ~ pos - prev_pos`) and **Position-Based Dynamics (PBD)** (structural + shear + bend constraints via direct position projection). If FPS collapses mysteriously, audit the scene for hidden high-poly reference meshes with active cloth/physics (e.g., 110k hidden cloth vertices = 80 ms / 15 FPS drop). |
| *"Bullet/sword impacts spawn half-buried in walls, or every material spawns the same generic spark"* | **Impact Effects** | Offset impact spawns slightly along the surface normal (`HitLocation + HitNormal * offset`); use `Auto Destroy = True`, `Auto Activate = True`, or pooled spawning. Read the Environment agent's `Physical Material / Surface Type` to route the VFX + Decal + Audio triad (metal -> sparks, stone -> dust/chips, flesh -> blood, water -> splash). |
| *"Screen-space ripple/damage turns pure black in Unity URP, blows out pure white in HDRP, or UE5 fisheye fails"* | **Screen-Space Effects** | **Unity URP:** Enable **`Opaque Texture = ON`** on the URP Renderer Asset (otherwise `Scene Color` returns black). **Unity HDRP:** Use **`HD Scene Color`** instead of `Scene Color` and check **`Exposure = ON`** (otherwise output blows out white). **Built-In:** Secondary camera -> `RenderTexture` on a separate layer. **UE5 Post-Process Lens (Fisheye/Bodycam):** `Material Domain = Post Process`, `ViewportUV - 0.5 -> RadialGradientExponential -> Multiply(Intensity) -> Subtract from UV -> SceneTexture: PostProcessInput0 -> Emissive Color`, assigned to an unbound `PostProcessVolume`. |

---

## 2. Quick Calibration & Budget Table

| System / Parameter | 2D / Mobile / Switch | Mid PC / Console (60 FPS) | High-End PC / AAA | Critical Warning |
|---|---|---|---|---|
| **Active CPU Particles** | `<= 250` | `<= 1,000` | `<= 2,500` | Game Thread bottleneck; move excess to GPU |
| **Active GPU Particles** | `<= 2,000` (or none) | `<= 25,000` | `<= 100,000+` | Overdraw > 4 layers chokes fill-rate |
| **Niagara / VFX GT Budget** | `<= 0.5 ms` | `<= 1.5 ms` | `<= 2.5 ms` | Watch `stat NiagaraOverview` -> GT Concurrent |
| **Flipbook Motion Vector Size** | `64–128 px` | `128–256 px` | `256 px` (~683 KB) | `sRGB = OFF`, Straight Alpha, `Phase <= 0.98` |
| **3D Fluid Grid (`Res Max Axis`)** | Skip (2D Flipbook) | `64–128` | `128–192` | `200–250+` hangs VRAM & GPU |
| **Active Fracture Shards (Concurrent)** | `<= 15` (2D sprites) | `30–60` | `80–150` | `Disable` below `vel < 2–5` or `Kill` at `5s` |
| **Physics Tick Budget** | `<= 1.0 ms` (60 Hz) | `<= 2.5 ms` (60 Hz) | `<= 4.0 ms` (60–120 Hz) | Fixed timestep mandatory; CCD on fast actors only |
| **Vehicle Suspension Damping (`zeta`)** | `0.10–0.20` (Arcade) | `0.20–0.45` (Simcade) | `0.45–1.00` (Sim) | Clamp `rayLen <= rest + wheelRadius` |

---

## 3. Implementation Checklist (Audit & Build)

- [ ] Are all particle systems bound to an Effect Type / Pool / Max Instance cap?
- [ ] Have dense non-gameplay-collision particles been moved to GPU Compute?
- [ ] Are Soft Particles (`Depth Fade` / `Proximity Fade`) enabled on smoke, fire, and magic?
- [ ] Are flipbooks exported as Straight Alpha with `Phase` clamped to `0.98`, and Optical Flow maps set to `sRGB = OFF` with correct Y-axis polarity?
- [ ] Is destruction debris disabled below velocity threshold (UE5 `FS_SleepDisable_Generic`) or freed after a timer (`queue_free()`), with `Pawn = Ignore`?
- [ ] Do Rigid Body, Vehicle, and Soft Body simulations run on a fixed timestep (`FixedUpdate` / `_physics_process`), with zero hidden high-poly cloth meshes left active?
- [ ] Do Impact VFX spawn offset along the surface normal and route via `Physical Material / Surface Type`?
- [ ] Do Screen-Space distortion/lens effects satisfy render pipeline requirements (URP `Opaque Texture`, HDRP `HD Scene Color + Exposure`, UE5 `PostProcessInput0`) and remain disabled in VR?
