> **Parent Agent:** `agents/gameplay-feel-vfx.md`  
> **Usage:** Mode B (Build from Scratch). An 8-stage roadmap to architect responsive controls, camera behavior, scalable VFX, and 60+ FPS-friendly physics from day one.

---

# VFX, Physics & Game Feel — From-Scratch Blueprint (8 Stages)

## Stage 1 — Profile Lock & Technology Filtering
1. Lock the 7-parameter Game Profile (`Dimension`, `Camera/Genre`, `Engine`, `Art/Feel`, `Platform & Target FPS`, `SP/MP`, `Mode B`).
2. Strip all `❌ DO NOT USE / SKIP` technologies upfront using `tools/vfx-feel-game-type-filter.md`.
3. Load the matching engine profile (`unreal-vfx-feel.md`, `unity-vfx-feel.md`, or `godot-vfx-feel.md`).
4. Run `scripts/game_feel_timing_calc.py` and `scripts/vfx_physics_budget_calc.py` to establish baseline prototype timings and ms ceilings.

## Stage 2 — Physics Core & Responsive Controls (Greybox)
*Lock the tactile feel with grey cubes before adding art or VFX:*
1. **Fixed Timestep:** Lock physics to `60 Hz` (`120 Hz` for competitive action/racing); enable `CCD / Sweep` on fast projectiles.
2. **Run & Jump Curves:** Replace default rigidbody behavior with custom accel/decel curves, **Fall Gravity (`1.5x–2.5x`)**, **Max Fall Speed**, **Variable Jump Height (`50%` Jump Cut)**, and **Apex Hang Time**.
3. **Snag Prevention:** In 2D, use Circle/Capsule Collider + `0`-friction material + `Never Sleep` + `Interpolate`.
4. **Vehicle Physics (if applicable):** 4-raycast Hooke suspension (`c = zeta * 2 * sqrt(m * k)`, `rayLen <= rest + wheelRadius`, clamped `maxGrip`).

## Stage 3 — Player Forgiveness & Combat Flow
1. **Coyote Time:** Keep jump open for `0.08–0.15s` after leaving a ledge.
2. **Input Buffering:** Buffer jump/attack/dodge presses for `0.10–0.15s` (plus motion shortcuts & toggleable Negative Edge in fighting games).
3. **Corner Correction & Wall Jump Grace:** Add 4 upward raycasts to nudge past ceiling corners; lerp horizontal input on wall jumps instead of hard-locking controls.
4. **Animation Canceling:** Tag every action with `Startup / Active / Recovery` phases and color-coded `Cancel Windows` (dodge/parry/special).

## Stage 4 — Camera Architecture (Scroll Back + Trauma²)
1. **Frame-Rate Independence:** Use `1 - exp(-speed * dt)` for all continuous camera tracking (never `lerp(a, b, 0.1)`).
2. **Dead Zone & Platform Snapping:** Use a ~`1/4` screen-width Dead Zone; in platformers, trigger vertical camera snap **only on landing**.
3. **Look-Ahead:** Shift `1/5–1/4` screen width in movement/aim direction (`~0.5s` ease) with **dual-anchor hysteresis** to prevent whiplash.
4. **Trauma² Screen Shake:** `trauma in [0, 1]`, linear decay, `shake = trauma² * PerlinNoise`, applied strictly to the camera render transform (**HUD stationary**).

## Stage 5 — Hit Weight, Juice & Animation Principles
1. **Hit Stop:** Scale with damage + upper cap (`40–150 ms`; local actor freeze only in MP).
2. **Celebrate Hits, Keep Misses Quiet:** Layer 7-element Juice (Hit Flash, Penner Tweens, volume-preserving Squash & Stretch on visual child nodes only, Trauma² + Hit Stop, 14–20 crisp particles, dark debris, trails).
3. **Anticipation & Follow-Through:** Ultra-short player wind-up (`33–83 ms`), readable enemy telegraphs (`150–400 ms`), momentum follow-through, and post-damage i-frames.
4. **Haptics & Audio Sync:** Dual-motor ERM (`lowFreq` / `highFreq`) gated on active `Gamepad` + guaranteed auto-stop; sync low thump + crisp mid + pitch variation with `agents/audio-immersion-architect.md` on the exact impact frame.

## Stage 6 — Scalable VFX Architecture (Pooling, GPU, Soft & Flipbooks)
1. **Pooling & Effect Types:** Never ship bare emitters—enforce Effect Types, `Max Distance`, `Max Instances`, `Visibility Culling` (`0s` one-shot / `1.0s` loop), `Pooling` (`AutoRelease` / `ManualRelease`), or `Data Channels` / `Lightweight Emitters`.
2. **CPU vs. GPU Split:** Move dense non-collision VFX to GPU Compute (Niagara GPU / VFX Graph / GPUParticles) with `Fixed Bounds`.
3. **Mobile/Indie Batching:** Build a `4x4` 2K Single-Shader Atlas (`sRGB = OFF`, `Point`, Green channel, Custom Vertex Streams HDR).
4. **Soft Particles & Flipbooks:** Enable `Depth Fade` / `Proximity Fade` on all smoke/fire/magic; export Straight Alpha flipbooks with `Phase <= 0.98` (plus `128–256px` `sRGB = OFF` Optical Flow MV where needed).
5. **Impact VFX Table:** Read the Environment agent's `Physical Material / Surface Type` to spawn surface-matched VFX + Decal + Audio offset along the hit normal (`HitPos + HitNormal * offset`).

## Stage 7 — Destruction, Fluids, Soft Body & Screen-Space VFX
1. **Destruction & Fracture:** Split Destroyable (gameplay logic) from Destructible (physics). Match fracture mode to material (`Uniform`, `Radial`, `Slice`), set `Pawn = Ignore`, and clean shards via UE5 `FS_SleepDisable_Generic` (`Disable`, `vel < 2–5`) or Godot/Unity Jolt + Model Swapping + `5s` cleanup.
2. **Fluids & Smoke (Optional):** If real-time, cap 3D grid resolution (`Res Max <= 128–192`, `Use Streaking = True`, `Blackbody`); otherwise bake flipbooks/VAT from Houdini FLIP/EmberGen.
3. **Soft Body:** Use explosion-proof Verlet/PBD constraints; verify zero hidden high-poly cloth meshes remain active.
4. **Screen-Space VFX:** Satisfy render pipeline requirements (URP `Opaque Texture`, HDRP `HD Scene Color + Exposure`, UE5 `PostProcessInput0`); keep disabled in VR.

## Stage 8 — Accessibility, Profiling & QA Lock
1. **Accessibility Menu:** Expose global **Juice Dial (`0.0–1.0`, default `0.8`)**, **Screen Shake Off**, **Hit Flash / Reduced Motion**, and **Haptics Intensity (`0–100%`)**.
2. **30 vs. 60 vs. 120 FPS Parity Test:** Verify camera smoothing speed, jump height, and physics stability remain identical across frame rates.
3. **Performance & Veto Sign-Off:** Submit `stat NiagaraOverview` / Profiler / `Overdraw` metrics to `agents/performance-qa-auditor.md` for final approval.
