# Animation & Characters

> **Parent Agent:** `agents/character-animation-lead.md`  
> **Scope:** 24 concepts — Skeletal Animation & Skinning (LBS & DQS), Retargeting, Control Rig, IK / Full-Body IK / Foot Placement, Procedural Animation, Motion Matching (Sparse/GASP/Stitching), Root Motion, Motion Warping, Blending / Blend Spaces / State Machines / Additive Animation, Ragdoll, Physical Animation, Secondary Motion, Cloth Simulation, Hair/Groom, Strand Hair, Facial Animation, Morph Targets, Eye Shading, and Skin Shading.  
> **Game Type Note:** All 24 concepts apply in 3D. In 2.5D, Skeletal/IK, Blend Spaces, Layered Blends, and Secondary Motion dominate. In 2D, State Machines, `Discrete/Capture` Blend Space 2D, Secondary Motion, and 2D rig/sprite techniques apply; skip DQS, Groom, ARKit, and 3D Motion Matching.

---

## 1. Diagnostic & Intervention Matrix (Symptom -> Technical Concept -> Agent Intervention)

### A. Skeleton, Skinning (LBS / DQS) & Retargeting

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "My 3D character moves like a rigid statue or tears apart at the joints" | **Skeletal Animation** | Bind the mesh to a hierarchical skeleton with normalized per-vertex skin weights ($\sum w_i = 1$). Standard **LBS (Linear Blend Skinning)** is fast and supports translation, rotation, and scale. |
| "Wrists, shoulders, or waist collapse and pinch like a twisted candy wrapper when rotated" | **Skeletal Animation** (Dual Quaternion Skinning / DQS) | Replace or hybridize LBS with **Dual Quaternion Skinning (DQS)** to eliminate volume collapse under extreme twisting. DQS is `~2x` faster than Log Matrix / Spherical Blending, uses fewer GPU registers, and avoids candy-wrapper artifacts. |
| "Importing Mixamo or another rig's animations twists the arms or makes the character float/slide awkwardly" | **Retargeting** | In UE5, use **IK Rig + IK Retargeter** instead of legacy per-bone mapping: define matching bone **chains** (`Head`, `Spine`, `ArmL/R`, `LegL/R`) and align base poses via `Edit Pose` (`Auto Map Chains`). **Critical Tip:** When retargeting Mixamo `Hips` -> UE5 Manny/Quinn, set `Retarget Root` to **`pelvis`** instead of `root` to prevent root-height and stride distortion; disable `Retarget Root` translation for in-place clips. |

### B. Control Rig, IK, Full-Body IK, Foot Placement & Procedural Animation

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "I want to pose and fix animations directly inside the game engine without round-tripping to Blender/Maya" | **Control Rig** | Enable the UE5 Control Rig plugin; attach visible controls (e.g., `Circle Thick`) to bones (`Forward Solve` -> `Set Transform`). Enforce anatomical **`Min/Max` angle limits** (e.g., head Y `±50°`, X `-30°/+20°`; hand `±30°/±20°`) to prevent joint breaking. |
| "The character's hand misses the weapon/door handle, or spider/mech legs fail to reach targets" | **IK (Inverse Kinematics)** | Use **`Two-Bone IK`** for standard limbs (arms/legs) with a mandatory **Pole Target** (elbow back, knee forward). For multi-bone chains (spines, tails, spider legs), use **`FABRIK`** (vector-based, no heavy matrix/trig math). In Godot 4.6, enable **`Deterministic = ON`** for gameplay consistency and `OFF` for organic softness; add **`CopyTransformModifier3D`** to lock hand rotation to held weapons/props. |
| "When reaching or leaning, only the arm moves while the spine and torso stay stiff as a board" | **Full-Body IK** | Build a `Full Body IK` node in UE5 Control Rig (`Root = hips/pelvis`, effector controls must be **unparented**). Set `Use Preferred Angles` (e.g., `calf_l/r` Z `30–40°`), `Sub-Iterations ~20`, `Root Behavior = Free`, and `Global Pull Chain Alpha = 0`. |
| "On stairs or slopes one foot floats while the other sinks into the floor, or feet slide during turns" | **Foot IK / Foot Placement** | Use ground raycasts (`SpringArm3D` / `Line Trace`) or UE5's **`Foot Placement`** node (slope warping) to plant feet and drop pelvis height accordingly. Eliminate turn-in-place foot sliding by authoring a **Foot Lock curve** in the animation and feeding it into `Foot Placement`. |
| "Animating multi-legged creatures (spiders, wolves, mechs) across unpredictable terrain by hand is impossible" | **Procedural Animation** | Use UE5.6+ **`Locomotor`** + `Full Body IK` (`Chain Depth = 3`): 1 foot set for bipeds, 2 foot sets for quadrupeds (rear legs `Phase Offset = 0.75`), 4 foot sets for 8-legged spiders (`0 / 0.25 / 0.5 / 0.75`, small `Collision Radius 0.1–0.5`, `Max Collision Height 1–1.5`). **Rule:** Pure procedural IK loses emotional intent (weight, fear); combine **keyframed animation + procedural IK adaptation** for best results. |

### C. Motion Matching, Root Motion & Motion Warping

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Starts, stops, and turns feel robotic, and our State Machine has turned into unmaintainable spaghetti" | **Motion Matching** | Select the optimal frame from a Pose Search Database using past/current/future trajectory, foot distance/velocity, and pelvis data. **Bust the 500-clip myth:** Platformers (no strafing) need **`~13` clips**, strafing TPS needs **`~26` clips**, and a full GASP set (jump/crouch/sprint) needs **`~60–80` clips** (works with hand-keyed and stylized animation too!). Tune capsule movement first -> record trajectory via `Rewind Debugger`/`Take Recorder` -> author clips to match; wire the **4 procedural nodes** in exact order: **`Steering Node`** (first!) -> **`Offset Root Bone`** -> **`Foot Placement`** -> **`Mesh-Space Additive`**. Use `Blend Stack` / `Chooser Player` + **Stitching** for locomotion-to-combat/cinematic transitions. |
| "During attacks or rolls the character mesh moves forward, then snaps back because the collision capsule stayed behind" | **Root Motion** | Author translation directly on the `root` bone (verify the red trajectory line in UE5), enable **`Enable Root Motion = True`** (set `Root Motion Root Lock = Anim First Frame` if drifting off-axis), and play via `Anim Montage`. Lock **`Capsule-Driven` vs. `Root-Motion-Driven`** early in production. |
| "Mantling, vaulting, or melee finishers miss the ledge or target distance and strike thin air" | **Motion Warping** | Add a `Motion Warping` Notify State (`Skew Warp`, `Warp Target Name`) to a Root Motion montage; dynamically feed target position/rotation via `MotionWarpingComponent -> AddOrUpdateWarpTarget` to stretch or compress root motion cleanly onto the target. |

### D. Blending, Blend Spaces, State Machines & Additive Animation

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Attacking while running freezes the legs into a slide, or transitions pop harshly between clips" | **Animation Blending** | Split upper/lower body by caching locomotion (`Save Cached Pose`) -> **`Layered Blend per Bone`** (branch filter: **`spine_01`**) + `DefaultSlot` for upper-body montages. Use `Blend Stack` or inertialization/Hermite blending for fast transitions. |
| "Accelerating from 0 to 500 makes the character look like they are wading through water at half-speed" | **Blend Spaces** | Always place `Walk` and `Jog` thresholds between `Idle (0)` and `Run (500)`. In 2D Blend Spaces, map Y=`Speed` and X=`Direction (-180..180 wrap)`. **Godot 4 2D Sprite Rule:** Use **`Discrete`** or **`Capture`** mode instead of `Continuous` (and invert Y since `-1` is up in 2D). |
| "Idle, run, jump, and attack transitions have turned into a tangled `if/else` mess in code" | **State Machines** | Move state transitions into the engine's `Anim State Machine` / Godot `AnimationTree`. In Godot 4, use **`Advance Expression`** (e.g., `velocity`, `not velocity`, `attacking`) instead of manual boolean spam; wrap `StateMachine` inside an `AnimationNodeBlendTree` + `TimeScale` for global speed scaling. |
| "Characters stay plank-straight while banking around corners, and I don't want to animate hundreds of breathing/recoil variants" | **Additive Animation** | Layer 1-frame **`Local Space` Additive** poses (`LeanLeft`, `LeanRight`, `Neutral`; reference = `RunForward` frame 0) over base locomotion. Banking lean formula: `LeanAngle = clamp(((CurrentYaw - PrevYaw) / DeltaTime) / 200, -1, 1)` (`Smoothing Time ~0.3s`, `Apply Additive`). |

### E. Ragdoll, Physical Animation & Secondary Motion

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Dying enemies fall like stiff planks, clip through walls/floors, or leave an invisible wall after dying" | **Ragdoll** | On death, set `Set All Bodies Simulate Physics = True`, **DISABLE Capsule Collision** (prevents invisible walls), and apply the killing impulse after **`Delay Until Next Tick`** so the body flies backward naturally. **Godot 4 Rule:** Scale the model **BEFORE** running `Create Physical Skeleton` (scaling afterward breaks collider sizes); add `~0.05s await` on spawn and use **Jolt Physics** for stable joints. |
| "Characters don't flinch when shot, or they collapse into full dead ragdoll on the first bullet" | **Physical Animation** | UE5 **`Physics Control`**: create a dedicated `Bullet` trace channel (ignore Capsule, block Skeletal Mesh -> returns exact `Hit Bone Name`). Define limb chains (`neck_01`, `clavicle_l/r`, `thigh_l/r`, `spine_02`); keep **`pelvis` KINEMATIC until death** (`World Space Linear/Angular Strength ~3`, `Parent Space Angular ~10`). In Godot 4, build Active Ragdoll with `Generic6DOFJoint3D` + Hooke's Law (`F = k*dx - c*v`, `scripts/spring_damper_calc.py`). |
| "Capes, bags, earrings, tails, or arms freeze dead the instant the character stops moving—no weight or follow-through" | **Secondary Motion** | Add spring-damper bone chains that lag behind primary motion: tune `Pose Stiffness` ("animation glue", default `~10`, `0` = pure ragdoll) and `Damping` (fleshy/organic `~1.0`; low = robotic ringing). Add shoulder/torso `Overlap Groups` for self-collision and single-axis anatomical angle limits on knees/elbows. |

### F. Cloth Simulation, Hair / Groom & Strand Hair

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Capes/skirts clip through legs, explode into orbit, or jitter fighting the skeleton" | **Cloth Simulation** | UE5 **Chaos Cloth**: paint `MaxDistance` weight maps with **Pink/0 (pinned)** where cloth contacts bones/waist/shoulders and **White** on free edges. Calibrate `Density` (weight—leather high, silk low), `Bend Stiffness` (wrinkling), `Area/Edge Stiffness` (stretching), `Damping` (anti-jitter), and `Drag` (air resistance). For complex dresses, enable `Self Collide Against Kinematic Colliders` + `All Kinematic Vertices`, and set **`Anim Drive Stiffness 0.5–0.7`**, **`Anim Drive Damping 0.4`** so fully painted garments stay anchored. |
| "Hair, beards, or fur look like a rigid plastic helmet, or lag behind the head while running" | **Hair / Groom** | In UE5, enable `Groom` + `Alembic Groom Importer` + **`Support Compute Skin Cache = True`**. Blender Alembic export: `Scale 100`, frames `1–1`; UE5 import: Rotation `X=90`, Scale `(1, -1, 1)`. Always create a **`Binding Asset`** rather than parenting to a head socket. Use `Hair Card Generator` for **`LOD0–1` Strands -> `LOD2–4` Cards** (`Card Compact` packs 6 textures into 3 RGB maps; temporarily drop strand width `0.03 -> 0.008` during card baking). |
| "Hair cards look like flat cardboard strips up close, or translucent hair destroys FPS" | **Strand Hair** & Hair Card Shader | Use true **`Strand Hair`** (`Shading Model = Hair`, `Use with Hair Strands = True`) for hero close-ups and cinematics (`LOD0–1`). For gameplay and distance (`LOD2+`), use a **`Masked` (clip `0.3`) Hair Card Shader** (much cheaper than `Translucent`): drive anisotropic highlights with a `Tangent` map (`0,1,0` V-direction), `Scatter` (`0`=metallic, `1`=base color), root-to-tip gradient, **`Pixel Depth Offset (PDO)`** (`1 - DepthMap`) + **`DitherTemporalAA` (`- 0.5`)** for soft hairlines. |

### G. Facial Animation, Morph Targets, Eye & Skin Shading

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Talking characters have dead, robotic faces; I need fast, believable facial mocap" | **Facial Animation** | Even for non-MetaHuman rigs, use the iPhone Live Link Face **ARKit 52 Blend Shape** pipeline (`Apple ARKit` + `ARKit Face Support` + `Live Link`). Wire `Live Link Pose` in AnimGraph, `Evaluate Live Link Frame` in EventGraph, and capture via `Take Recorder`. |
| "Custom Blender facial morph targets vanish in UE5, or the face breaks when switching LODs" | **Blend Shapes / Morph Targets** | Sculpt shape keys on LOD0 and **transfer to all LODs**. **Blender -> UE5 Critical Rule:** UE5 derives FBX LOD order from **object creation time**, not naming; duplicate LODs in exact order under an `Empty` with `fbx_type = LODGroup`, and **UNCHECK `Apply Modifiers`** on export (leaving it on deletes all shape keys!). Regenerate all Groom `Binding Assets` whenever facial topology changes. |
| "Character eyes look like flat stickers or bulge out like a doll (uncanny valley)" | **Eye Shading** | Real refraction/caustics are too costly -> use single-mesh **Refraction-based Parallax Mapping** (`IOR = 1.33`, Snell's Law iris-depth UV offset) + concave iris normal map + `Height`/`AO` maps (**`sRGB = False` Grayscale!**). **2 Mandatory Meshes:** (1) Transparent **`Eye Shadow / Occlusion Mesh`** casting eyelid/lash shadow (without it, white sclera pops unnaturally) and (2) **`Tear Line / Lacrimal Fluid (Gasket)`**. Check mirrored eye UVs so pupils do not invert outward! |
| "Character skin looks like lifeless plaster/plastic, or pores look like ugly black speckles" | **Skin Shading** | **Shading** is the most critical pillar: (1) **Roughness Map** (base value + oilier/shinier **T-Zone** nose/forehead/lips + wet waterline), (2) **Subsurface Map** (lift thickness map toward mid-gray so pure black does not kill SSS; bright ears/nostrils, dark lips/eyelids), (3) **Dual Specular Lobe** (broad base lobe + narrow oily/Clear Coat lobe `IOR ~1.3`, slightly cool specular tint), (4) **Connect Cavity Map ONLY to `Specular Cavity`** (disable `Diffuse Cavity` so pores never turn black!). |

---

## 2. Quick Calibration & Budget Table

*(Run `scripts/animation_budget_calc.py` and `scripts/spring_damper_calc.py` for automated calculations.)*

| System / Parameter | Recommended Value / Range | Critical Warning |
|---|---|---|
| **Sparse Motion Matching Clip Count** | Non-strafing: `~13` · Strafing TPS: `~26` · Full Set: `60–80` | 500 mocap clips are not required; lock capsule movement first |
| **Motion Matching 4 Procedural Nodes** | `Steering` -> `Offset Root Bone` -> `Foot Placement` -> `Mesh-Space Additive` | `Steering` ALWAYS goes **before** `Offset Root Bone` |
| **Additive Lean Formula** | `clamp(((Yaw - PrevYaw) / dt) / 200, -1, 1)` · `Smooth ~0.3s` | `Local Space` additive, reference `RunForward` frame 0 |
| **Layered Blend (Upper/Lower Body)** | Branch Filter: `spine_01` + `Save Cached Pose` + `DefaultSlot` | Lets legs run while upper body plays attack montages |
| **Physics Control Hit React (UE5)** | World Str `~3`, Parent Ang `~10`, `pelvis` = **Kinematic** | On death: Capsule Collision **OFF** + `Delay Until Next Tick` impulse |
| **Chaos Cloth (UE5)** | Pinned = Pink (`0`), `Anim Drive Stiff 0.5–0.7`, `Damping 0.4` | Waist/shoulder bone contact zones must be pinned |
| **Hair LOD & Shader** | `LOD0–1` Strands · `LOD2–4` Cards (`Masked`, clip `0.3`, `PDO + Dither`) | `Support Compute Skin Cache = True` + `Binding Asset` mandatory |
| **Eye & Skin Shading** | Eye `IOR 1.33` + `Shadow Mesh` + `Tear Line` · Skin Dual Lobe (`IOR 1.3`) | Skin Cavity **ONLY in Specular Cavity** (Diffuse OFF!) |

---

## 3. Implementation Checklist (Audit & Build)

1. **Skinning & Scale Verification:** Switch to DQS or twist bones if LBS shows candy-wrapper collapse at wrists/shoulders; lock model scale before generating Godot ragdolls.
2. **Locomotion & Foot Grounding:** Lock movement model (Capsule vs. Root Motion); eliminate robotic turns using `Foot Lock` curves + `Foot Placement` and `Additive Lean`.
3. **Uncanny Valley Audit:** On close-up characters, verify `Eye Shadow Mesh` + `Tear Line`, `Dual Specular Lobe` skin, `Specular-Only Cavity`, and `DitherTemporalAA + PDO` hairline blending.
