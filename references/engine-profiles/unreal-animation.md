# Engine Profile: Unreal Engine 5 — Character & Animation

> **Parent Agent:** `agents/character-animation-lead.md`  
> **Engine:** Unreal Engine 5.4 / 5.5 / 5.6+ (Control Rig, GASP / Motion Matching, Physics Control, Chaos Cloth, Groom, MetaHuman / ARKit)  
> **Scope:** Exact UE5 settings, node orderings, plugins, and console commands for skeletons, IK Retargeting, Sparse Motion Matching, Locomotor, Motion Warping, Physics Control Hit React, Chaos Cloth, Groom/Hair Cards, Morph Targets, and Eye & Skin Shading.

---

## 1. Project Settings, Plugins & Skeleton/Skinning Pipeline

### Mandatory Plugins
| Feature | Plugin Name | Notes |
|---|---|---|
| Motion Matching & GASP | `PoseSearch`, `MotionTrajectory`, `Chooser`, `AnimationWarping` | UE5.4+ Sparse Motion Matching + `Offset Root Bone` + `Foot Placement` + `Steering Node`. |
| Procedural Stepping (Experimental) | `AnimationLocomotionLibrary` / `Locomotor` (UE5.6+) | Procedural gaits for quadrupeds (wolf/horse) and multi-legged creatures (spider). |
| Physical Hit Reactions | `PhysicsControl` | Physical limb hit-react while keeping `pelvis` kinematic, plus clean ragdoll transition. |
| Interactive Cloth | `ChaosCloth`, `ChaosClothAssetEditor` | `MaxDistance` weight maps and kinematic body collision support. |
| Strand Hair & Hair Cards | `Groom`, `AlembicGroomImporter`, `HairCardGenerator` | **Project Settings -> Rendering -> Optimizations -> `Support Compute Skin Cache = True`** is mandatory. |
| Facial & Live Capture | `LiveLink`, `AppleARKitFaceSupport` | iOS Live Link Face (ARKit 52 Blend Shapes) + `Take Recorder`. |

### Skeleton, Skinning & IK Retargeting Rules
- **Skinning & Volume Preservation:** Standard GPU LBS is the default; if shoulders, wrists, or hips exhibit candy-wrapper collapse, add helper twist bones (`lowerarm_twist_01_l/r`, `upperarm_twist_01_l/r`, `thigh_twist_01_l/r`), **Dual Quaternion Skinning (DQS)**, or Pose-Space Corrective Morphs.
- **IK Rig & IK Retargeter (Mixamo -> Manny/Quinn):**
  1. Create an `IK Rig` for both skeletons and define matching bone chains (`Head`, `Spine`, `ArmL`, `ArmR`, `LegL`, `LegR`).
  2. Map Mixamo `Hips` to UE5 **`pelvis`** (NOT `root`) as the `Retarget Root` to avoid hip height and stride corruption.
  3. Run `Auto Map Chains` in `IK Retargeter` and align T-Pose / A-Pose arm angles via `Edit Pose`.
  4. For in-place clips, disable `Retarget Root` translation; for Root Motion clips, set **`Enable Root Motion = True`** and **`Root Motion Root Lock = Anim First Frame`** if directional drift occurs.
- **Blender -> UE5 Morph Target & LOD Export:**
  - Transfer shape keys across all LOD meshes.
  - UE5 reads FBX LOD order from **object creation time in Blender**; create LOD0 first, parent all LODs under an `Empty`, and add custom string property `fbx_type = LODGroup` to the `Empty`.
  - **UNCHECK `Apply Modifiers`** on FBX export (otherwise all Shape Keys / Morph Targets are stripped).
  - If facial mesh topology changes, regenerate all associated Groom **`Binding Assets`**.

---

## 2. Locomotion, IK, Motion Matching & Procedural Node Order

### Sparse Motion Matching (GASP) & 4-Node Procedural Order
Finalize capsule movement parameters (acceleration, braking, max turn rate) first; then export the capsule trajectory via `Rewind Debugger` (UE5.6) or `Take Recorder`. Keep `Spine_05` / chest mass centered over `root` when authoring clips.

In `AnimGraph`, wire the 4 procedural nodes in **this exact order**:
1. **`Steering Node` (FIRST):** Prevents pose-search thrashing during instant keyboard 0->1 direction snaps.
2. **`Offset Root Bone`:** Adds tunable spring lag between capsule rotation and visual torso rotation.
3. **`Foot Placement`:** Applies slope warping and curve-driven foot locking.
4. **`Mesh-Space Additive`:** Layers cornering lean and head/eye look-at last.

- **Clip Budget Targets:** Platformer (no strafing) ~13 clips | TPS (strafing) ~26 clips | Full GASP set (jump, land, crouch, sprint, turn-in-place) ~60–80 clips. Separate modes (unarmed/rifle/crouch) with `Blend Stack` and `Chooser Player`; use experimental **Stitching** (`Stitch Track`, `Start with Matching Pose`) for cinematic/special transitions.
- **Classic Blend Space & State Machine Rules:** Always insert `Walk` / `Jog` intermediate thresholds between `Idle (0)` and `Run (500)`. For upper/lower body split, use `Save Cached Pose` -> **`Layered Blend per Bone`** (`spine_01`) + `DefaultSlot` (Montage).
- **Additive Lean Formula:** Author 1-frame `Local Space` additive clips (`LeanLeft`, `LeanRight`, `Neutral`; ref pose = `RunForward` frame 0). In EventGraph:
  ```text
  LeanAngle = Clamp(((CurrentYaw - PrevYaw) / DeltaTime) / 200.0, -1.0, 1.0)
  ```
  Smooth with `Smoothing Time ~0.3s` and feed into `Apply Additive`.

### Control Rig, Full-Body IK & Locomotor
- **Control Rig Full-Body IK (FBIK):** Unparent effectors in `Forward Solve`; set `Root Behavior = Free`, `Global Pull Chain Alpha = 0`, `Sub-Iterations = 20`. Prevent knee/elbow inversion using `Min/Max` angle limits and **`Use Preferred Angles`** (`calf_l/r` Z axis `30–40°`).
- **UE5.6+ Locomotor (Procedural Multi-Legged):**
  - **Biped:** 1 foot set.
  - **Quadruped (Wolf/Dog):** 2 foot sets — rear legs `Phase Offset = 0.75`, `Speed Max = 200`, `Step Height = 20`, `Max Collision Height = 100`.
  - **Spider (8 Legs):** 4 foot sets — `Phase Offset = 0 / 0.25 / 0.5 / 0.75`, front/rear `Collision Radius = 0.5 / 0.1`, `Max Collision Height = 1.0–1.5`. Feed output into FBIK (`Chain Depth = 3`).
- **Motion Warping:** Add a `Motion Warping` Notify State (`Skew Warp`, `Warp Target Name = "LedgeTarget"`) to a Root Motion Montage and update the target in Blueprint/C++ via `MotionWarpingComponent -> AddOrUpdateWarpTarget`.

---

## 3. Physics, Ragdoll, Cloth, Hair & Facial/Skin/Eye Setup

### Physics Control Hit React & Death Ragdoll Sequence
1. **Custom Trace Channel:** In `Project Settings -> Collision`, create a `Bullet` (or `HitScan`) channel: **Capsule = Ignore**, **Skeletal Mesh = Block**. `LineTrace` now returns the exact `Hit Bone Name`.
2. **Physics Control Setup:** Configure limb sets (`neck_01`, `clavicle_l/r`, `thigh_l/r`, `spine_02`). Keep **`pelvis` kinematic until death!** Baseline tuning: World Linear/Angular Strength `~3`, Parent Angular Strength `~10`.
3. **Death Transition Sequence (Order Critical):**
   - Disable Physics Controls on the `whole` set.
   - Call `Set All Bodies Simulate Physics = True`.
   - **Disable Capsule Collision (`NoCollision`)** so the corpse does not collide with an invisible cylinder.
   - Wait **`Delay Until Next Tick`**, then apply the final impulse (`Add Impulse at Location`).

### Chaos Cloth & Groom / Hair Cards
- **Chaos Cloth:** Paint `MaxDistance` weight maps (Pink/`0` = pinned at waist/shoulders, White = free simulation). Raise `Drag` and `Lift` on capes; increase `Tether Stiffness` and `Area/Edge Stiffness` to stop rubbery stretching. Prevent body clipping with **`Self Collide Against Kinematic Colliders`** + **`All Kinematic Vertices`**; on fast action characters set `Anim Drive Stiffness = 0.5–0.7`, `Anim Drive Damping = 0.4`. Hide unused material slots with a `Blend Mode = Masked`, `Opacity Mask = 0` dummy material.
- **Groom (Strand Hair):** Blender Alembic export: `Scale = 100`, Frames `1–1`. UE5 import: `Rotation X = 90`, `Scale = (1, -1, 1)`. Always create a **`Binding Asset`**. Material: `Shading Model = Hair`, **`Use with Hair Strands = True`**.
- **Hair Cards & LOD Switching:** `LOD0–1` Strands, `LOD2–4` Cards (`Hair Card Generator` + `Card Compact` packs 6 textures into 3 RGB channels; temporarily narrow strand width `0.03 -> 0.008` during card generation). Hair Card material: `Masked` (clip `0.3`), `Shading Model = Hair`, `Scatter`, `Tangent = (0, 1, 0)`, Root/Tip `Lerp`, **`Pixel Depth Offset (PDO)`** (`1 - DepthMap`) + **`DitherTemporalAA` (`- 0.5`)**.

### Facial, Eye & Skin Shader Setup
- **Facial (ARKit 52):** Wire `Live Link Pose` -> `Evaluate Live Link Frame` in AnimBP; blend over body animation using `Layered Blend per Bone` (`head`/`neck_01`).
- **Eye Shader:** `Refraction`-based Parallax (`IOR = 1.33`, Snell's Law UV offset). Set **`sRGB = False` (Grayscale)** on `Height` and `AO` maps. Always include a separate **`Eye Shadow / Occlusion Mesh`** for socket depth and a **`Tear Line / Lacrimal Fluid (Gasket)`** mesh along the lower lid; verify mirrored UV orientation.
- **Skin Shader (`Subsurface Profile`):** Roughness map combines base skin + oilier T-zone (nose/forehead/lips) + wet lower eyelid waterline. Lift Subsurface thickness map toward mid-gray (bright ears/nostrils, dark lips/eyelids). Enable **Dual Specular Lobe** (broad base + narrow Clear Coat `IOR ~1.3`, slightly cool tint); **connect Cavity Map ONLY to Specular Cavity (Diffuse Cavity OFF)**.

---

## 4. Debug Views, CVars & Budget Control

```ini
; DefaultEngine.ini — Character & Animation Optimization
[/Script/Engine.RendererSettings]
r.SkinCache.CompileShaders=True          ; Mandatory for Groom & Compute Skin Cache
r.HairStrands.LODMode=1                  ; Automatic Groom -> Hair Cards LOD switching
r.HairStrands.Visibility.PPLL=0          ; Performance rasterizer mode
a.URO.Enable=1                           ; Update Rate Optimization (distant NPC tick reduction)
a.ParallelAnimEvaluation=1               ; Multi-threaded AnimGraph evaluation
a.ParallelAnimUpdate=1
```

### Console Commands & Visual Inspection Tools
| Command / Tool | What It Shows |
|---|---|
| `Rewind Debugger` (UE5.6) | Scrubs Motion Matching trajectories, chosen clips, cost scores, and Foot Placement locks frame-by-frame. |
| `ShowDebug Animation` | Displays active State Machine state, blend weights, slot montages, and Root Motion vectors. |
| `ShowDebug Bones` / `a.AnimNode.PoseSearch.DebugDraw 1` | Renders bone hierarchy, Pose Search candidates, and match distances in 3D. |
| `stat Anim` / `stat Physics` / `stat HairStrands` | Separates Game Thread animation evaluation (ms), Chaos Cloth/Ragdoll cost, and Groom GPU time. |
| `p.Chaos.Cloth.DebugDraw 1` | Visualizes Chaos Cloth `MaxDistance` spheres, tethers, and kinematic collision capsules. |
| `r.HairStrands.DebugMode 1..5` | Color-codes Groom LOD level, strand/card transition boundaries, and overdraw density. |
