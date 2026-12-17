# Engine Profile: Godot 4 (4.3–4.6+) — Character & Animation

> **Parent Agent:** `agents/character-animation-lead.md`  
> **Engine:** Godot 4.3 / 4.4 / 4.6+ (`Skeleton3D`, `AnimationTree`, `FABRIK3D`, `TwoBoneIK3D`, `LookAtModifier3D`, `PhysicalBoneSimulator3D`, Jolt Physics)  
> **Scope:** Godot 4 skeleton/retargeting, 2D/3D `AnimationTree` (including the Discrete/Capture rule), Godot 4.6 native IK modifiers, Hooke's Law Active Ragdoll, SoftBody/SpringBone, BlendShape facial animation, and Forward+/Mobile skin-eye shader setup.

---

## 1. Project Settings, Physics Engine & Skeleton/Retargeting Pipeline

### Critical Project Settings (`project.godot`)
```ini
[physics]
3d/physics_engine="Jolt Physics"         ; Strongly recommended for ragdoll, joint stability, and PhysicalBone3D
common/physics_ticks_per_second=60       ; Fixed 60 Hz for Hooke's Law spring-damper and IK stability

[rendering]
lights_and_shadows/directional_shadow/soft_shadow_filter_quality=3
anti_aliasing/quality/msaa_3d=2          ; MSAA or TAA for Hair Cards alpha-to-coverage edges
```

### Skeleton, Skinning & Retargeting Rules
- **glTF 2.0 (`.glb`) Import & Retargeting:**
  1. Import the model as `.glb` and open **`Advanced...`** in the Import tab.
  2. Select the `Skeleton3D` node -> create a **`Retarget -> Bone Map`** and assign `SkeletonProfileHumanoid`.
  3. Map non-standard bone names (Mixamo / Blender Rigify) in the `BoneMap` UI; run `Rest Fixer -> Fix Silhouette` to align T-Pose / A-Pose automatically.
- **2D Characters (Critical Warning):**
  - In 2D sprite `AnimationTree` BlendSpace2D nodes, **NEVER leave mode on `Continuous`**—always select **`Discrete`** or **`Capture`**! `Continuous` mode interpolates frames/pixels awkwardly and causes animation stutters.
  - Godot 2D uses Y-down (`-1` is up); invert the Y input when feeding directional vectors into BlendSpace2D.
  - Inside `StateMachine`, prefer **`Advance Expression`** (`velocity`, `not velocity`, `attacking`) over manual boolean spam; wrap `StateMachine` inside an **`AnimationNodeBlendTree`** with `TimeScale` for global playback speed control.

---

## 2. Locomotion, Godot 4.6 IK & Procedural Node Order

### Godot 4.6 Native `SkeletonModifier3D` IK Pipeline
Godot 4.6 replaces legacy `SkeletonIK3D` with stackable, deterministic `SkeletonModifier3D` nodes. Child nodes under `Skeleton3D` evaluate **top-to-bottom**:

1. **`TwoBoneIK3D` (Arms & Legs):**
   - Place a **Pole Target** in front of knees and behind elbows to prevent joint inversion.
   - Drive foot target positions with a per-foot `SpringArm3D` (or `RayCast3D`) ground check.
2. **`FABRIK3D` (Multi-Bone Chains — Spines, Tails, Tentacles):**
   - Vector-based (avoids expensive matrix/trig overhead), but always assign angle limits and pole targets so joints do not spin 360°.
3. **`LookAtModifier3D` (Head & Eye Tracking):**
   - Smoothly rotates toward a look target; blend on/off seamlessly via the `Influence` slider.
4. **`CopyTransformModifier3D` (Weapon / Prop Hand Rotation):**
   - Locks the character's hand bone rotation to a weapon grip or interactive prop.
5. **`BoneAttachment3D`:**
   - Attaches weapons, shields, armor pieces, or camera sockets to bones.

- **`Deterministic` Toggle (Critical):**
  - **ON:** Enable on every gameplay-critical IK chain requiring reproducibility (netcode, speedruns, exact hitboxes).
  - **OFF:** Use on cosmetic/secondary limbs where softer organic follow-through is desired.
- **`Influence` Slider:** Drive `Influence` (`0.0 -> 1.0`) via `lerp` / `Tween` on all modifiers to prevent animation-to-IK pops.

### Root Motion & Upper/Lower Body Split
- Assign `Skeleton3D:root` (or `Hips`) to `AnimationTree -> Root Motion -> Track`. In GDScript `_physics_process`, convert `get_root_motion_position()` and `get_root_motion_rotation()` into `CharacterBody3D.velocity`.
- For upper/lower body splits, enable **Filter** on a **`Blend2` / `Add2`** node inside `AnimationNodeBlendTree` and check only upper-body bones (`Spine`, `Chest`, `Arm`, `Head`).

---

## 3. Physics, Active Ragdoll, Cloth/Hair & Facial/Skin/Eye Setup

### Ragdoll & Active Ragdoll (Hooke's Law + Jolt Physics)
- **Scaling Rule (CRITICAL):** Scale the model/skeleton to its final size **BEFORE** running **`Create Physical Skeleton`**! Scaling afterward corrupts `PhysicalBone3D` joints and centers of mass.
- **Active Ragdoll (Physical Animation):**
  - Use a dual-skeleton setup (invisible `AnimSkeleton` + physics `PhysSkeleton`) connected via **`Generic6DOFJoint3D`**.
  - Apply Hooke's Law force/torque each `_physics_process`:
    ```gdscript
    var force = stiffness * displacement - damping * velocity
    ```
  - Always multiply `anim_skeleton.get_bone_global_pose(bone_idx)` by **`anim_skeleton.global_transform`** (`anim_skeleton.global_transform * pose`) to prevent world-space drift.
- **Death Ragdoll Transition:**
  - Disable the main `CharacterBody3D` collision shape (`CollisionShape3D.disabled = true`).
  - Call `PhysicalBoneSimulator3D.physical_bones_start_simulation()`.
  - Wait **`await get_tree().create_timer(0.05).timeout`** (~0.05s) so physics bodies wake cleanly, then apply the killing impulse (`apply_central_impulse`).

### Cloth, Hair & Facial/Skin/Eye Shader Setup
- **Secondary Motion & Cloth:** Full-character `SoftBody3D` can be heavy and unstable in Godot; use `SpringBoneSimulator3D` (Godot 4.4+) or a custom `SkeletonModifier3D` spring-damper (`scripts/spring_damper_calc.py`) for capes, skirts, and ponytails.
- **Hair (Hair Cards):** Godot has no built-in GPU Groom Strand Hair—**Hair Cards** are standard. On `StandardMaterial3D`, set `Transparency = Alpha Scissor` (`0.3` threshold) or `Alpha Hash` (with TAA), `Anisotropy = Enabled`, and `Backlight`.
- **Facial (BlendShapes):** Drive ARKit 52 (or stylized 12–20) shapes via `MeshInstance3D.set_blend_shape_value(idx, weight)` from `AnimationPlayer` tracks or an external OSC/LiveLink bridge.
- **Eye & Skin Shaders (`StandardMaterial3D` / `ShaderMaterial`):**
  - **Skin:** Enable `Subsurface Scattering` (`Subsurface Scattering Skin Mode` ON in Forward+), author a `Roughness` map with a shinier T-zone + `Clearcoat` (secondary narrow specular lobe, `Clearcoat Roughness ~0.15–0.25`). Keep AO/Cavity out of Diffuse albedo.
  - **Eye:** Author a custom `ShaderMaterial` with `IOR = 1.33` Parallax UV offset; import `Height` and `AO` textures as **Linear (sRGB disabled)**. Place separate `Eye Shadow` and `Tear Line` strip meshes in the socket.

---

## 4. Debug Views & Budget Control

| Tool / View | What to Inspect |
|---|---|
| `Debug -> Visible Collision Shapes` | Overlap between ragdoll `PhysicalBone3D` capsules and `CharacterBody3D` capsule, plus `SpringArm3D` foot raycasts. |
| `Debugger -> Monitors -> Physics / Process` | `Physics Frame Time` (Jolt + Active Ragdoll cost) and `Process` (`AnimationTree` + IK evaluation ms). |
| `Debugger -> Profiler` | Per-frame ms cost of `Skeleton3D` and GDScript IK / Hooke's Law scripts. |
| `Viewport -> Display Overdraw` | Detects Hair Cards transparency overdraw spikes (validates `Alpha Scissor` / `Alpha Hash`). |
| `AnimationTree` Editor (Live) | Live visualization of active State Machine transitions, `Advance Expression` results, and `BlendSpace` cursor position. |
| `VisibleOnScreenNotifier3D` | Disables `AnimationTree.active = false` and sets IK `Influence = 0` on off-screen NPCs to protect CPU budget. |
