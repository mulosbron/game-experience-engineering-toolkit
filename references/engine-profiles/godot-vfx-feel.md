> **Parent Agent:** `agents/gameplay-feel-vfx.md`  
> **Engine:** Godot 4 (4.3 / 4.4+ — Forward+, Mobile, Compatibility)  
> **Scope:** GPUParticles3D/2D & CPUParticles, Soft Particles (`Proximity Fade`), Jolt Physics & Model-Swap Destruction, Raycast Vehicles, Camera2D/3D Smoothing, Tweens & Joypad Haptics

---

# Godot 4 — VFX, Physics & Game Feel Engine Profile

## 1. Particle Systems, Flipbooks & Soft Particles Setup

### A. GPUParticles vs. CPUParticles & Shader Warm-Up
- **Dense 3D/2D Effects:** Use `GPUParticles3D` / `GPUParticles2D` (`ParticleProcessMaterial`) with `one_shot = true`, `explosiveness = 0.85–1.0` for explosions/impacts.
- **Web / Older Mobile (Compatibility / OpenGL3):** Fall back to `CPUParticles3D` / `CPUParticles2D` and cap `amount <= 150`.
- **First-Explosion Stutter (Shader Compilation Hitch):** Pre-warm every critical `GPUParticles3D` / `ParticleProcessMaterial` off-screen for 1 frame (`emitting = true`) during level load.
- **Fixed Bounds:** Manually size `GPUParticles3D -> visibility_aabb` to cover the full effect radius so effects never pop out at screen corners.

### B. Flipbooks, Soft Particles & Screen-Space Distortion
- **Flipbook (`StandardMaterial3D` / `CanvasItemMaterial`):** Set `billboard_mode = Particles`, configure `particles_anim_h_frames` & `v_frames`, and set `particles_anim_loop = false` (prevents frame-0 pop on one-shots). Export with **Straight Alpha** (`Compress -> Lossless` or `VRAM Compressed`; `sRGB = OFF` / `Linear` for motion vector maps).
- **Soft Particles (`Proximity Fade`):** Enable `StandardMaterial3D -> Proximity Fade -> Enabled = true`, `Distance = 0.3–1.0` (scaled to particle size). In custom Spatial shaders, read `DEPTH_TEXTURE` and multiply `ALPHA` by `smoothstep(0.0, fade_dist, scene_depth - VERTEX.z)`.
- **Screen-Space Distortion / Ripple:** Declare `uniform sampler2D screen_texture : hint_screen_texture, filter_linear_mipmap;` in `CanvasItem` or `Spatial` shaders and sample `SCREEN_UV + noise_offset * strength` (`cast_shadow = OFF`).

---

## 2. Jolt Physics, Destruction (Model Swapping) & Raycast Vehicles

### A. Switching to Jolt Physics (Mandatory for 3D Destruction & Stability)
Godot's default GodotPhysics3D can collapse to 2 FPS under heavy fracture/debris loads:
- `Project Settings -> Physics -> 3D -> Physics Engine = Jolt Physics` (built-in Godot 4.4+, `godot-jolt` addon in 4.3).
- `Physics -> Common -> Physics Ticks per Second = 60` (`120` for competitive action), `Physics Jitter Fix = 0.5`.
- Enable `RigidBody3D -> continuous_cd = true` on fast projectiles.

### B. Destruction & Debris (Model Swapping + Cell Fracture)
1. **Blender Prep:** Clean mesh (`Merge by Distance`), split via `Cell Fracture` into a sensible count (`~16–24` shards), and export intact + fractured `.glb` files.
2. **Runtime:** Keep only a single intact `StaticBody3D + MeshInstance3D` (`2–5` draw calls) until triggered.
3. **On Impact:** Hide/remove the intact node, spawn the fractured scene (`RigidBody3D` + convex `ConvexPolygonShape3D` shards), and apply `apply_central_impulse(dir * strength)` outward.
4. **Cleanup (FPS Guard):** Exclude the Player bit from shard `collision_mask`, set `freeze = true` once velocity drops, and free via `await get_tree().create_timer(5.0).timeout` -> `queue_free()`.

### C. Raycast Vehicle Physics
For predictable handling over `VehicleBody3D`, use `RigidBody3D` + 4 `RayCast3D` wheels:
- Per wheel: `v_point = linear_velocity + angular_velocity.cross(hit_pos - global_position)`.
- Hooke's Law: `spring_force = stiffness * (rest_len - cur_len)`, `damping_force = -damping * v_point.dot(up_dir)` (`damping = zeta * 2.0 * sqrt(mass * stiffness)`).
- Clamp `RayCast3D.target_position.y = -(rest_len + wheel_radius)` to prevent ramp suction; clamp lateral friction with `clampf(..., -max_grip, max_grip)`.

---

## 3. Game Feel Setup (Hit Stop, Camera, Controls, Tweens & Haptics)

| Game Feel System | Godot 4 Implementation Details |
|---|---|
| **Hit Stop** | Single-player brief freeze: `Engine.time_scale = 0.05` + `await get_tree().create_timer(0.05, true, false, true).timeout` (last arg `ignore_time_scale = true`!). **Multiplayer / Action (Recommended):** Set `AnimationPlayer.speed_scale = 0.0` and `set_physics_process(false)` strictly on attacker/defender (`0.04–0.12s`). |
| **Screen Shake (Trauma²)** | `FastNoiseLite` (Perlin/Simplex) + `trauma = clampf(trauma + amount, 0.0, 1.0)`; decay in `_process(delta)` via `trauma = maxf(trauma - decay * delta, 0.0)`; `shake = trauma * trauma * settings_shake_scale`. Apply only to `Camera2D.offset` / `Camera3D.h_offset, v_offset`—HUD inside `CanvasLayer` never shakes. |
| **Camera Lag & Look-Ahead** | `Camera2D`: `drag_horizontal_enabled = true`, `drag_left/right_margin = 0.25` (Dead Zone), `position_smoothing_enabled = true`. In custom scripts always use frame-rate independent `global_position = global_position.lerp(target, 1.0 - exp(-speed * delta))`. Implement Look-Ahead with `~0.5s` eased dual-anchor hysteresis. |
| **Responsive Controls & Forgiveness** | In `CharacterBody2D/3D` `_physics_process(delta)`: `coyote_timer` (`0.08–0.15s`), `jump_buffer_timer` (`0.10–0.15s`), falling `gravity * 1.8`, early release `if velocity.y < 0: velocity.y *= 0.5`, apex hang (`abs(velocity.y) < 40.0`) `gravity * 0.5`. Add 4 upward `RayCast2D` nodes for Corner Correction. |
| **Easing & Squash/Stretch** | Use **`create_tween().set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)`** instead of `Lerp` for one-shot UI/door/scale transitions. Apply Squash & Stretch strictly to visual child nodes (`Sprite2D` / `MeshInstance3D`) preserving volume (`scale = Vector2(1.0 / y, y)`). |
| **Haptics / Rumble** | `Input.start_joy_vibration(device_id, weak_magnitude, strong_magnitude, duration)` (`weak` = right sharp motor, `strong` = left heavy motor; always pass `duration > 0` for guaranteed auto-stop). Trigger only when the latest input event was `InputEventJoypadButton` / `Motion`. |

---

## 4. Profiling & Debug Tools

| Purpose | Tool / Menu | What to Monitor |
|---|---|---|
| **Frame & Physics Time** | `Debugger -> Profiler` & `Monitors` (`Physics Process`, `Time -> Physics Frame`) | `_physics_process` tick duration (`<= 2.5 ms`), active rigidbody count |
| **GPU & Overdraw** | `Debugger -> Visual Profiler` + 3D Viewport `Display Overdraw` | `GPUParticles3D` and `Proximity Fade` / `screen_texture` cost |
| **Collision & Raycasts** | `Debug -> Visible Collision Shapes` | 2D/3D collider snags, Corner Correction, and Vehicle raycast lengths |
| **Memory & Node Leaks** | `Monitors -> Object -> Orphan Nodes` | Immediately catches debris/VFX nodes missing `queue_free()` |
