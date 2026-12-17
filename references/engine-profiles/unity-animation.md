# Engine Profile: Unity (URP / HDRP) — Character & Animation

> **Parent Agent:** `agents/character-animation-lead.md`  
> **Engine:** Unity 2022 LTS / Unity 6 (Mecanim, Humanoid Avatar, Animation Rigging, Playables API, HDRP Hair/Eye/Skin, Ragdoll)  
> **Scope:** Unity character skeletons, Humanoid Retargeting, Animator State Machine & Blend Trees, Animation Rigging (Two-Bone / Multi-Aim / FBIK), Active Ragdoll, Cloth/Spring Bones, ARKit BlendShapes, Eye/Skin HDRP-URP shading, and Profiler auditing.

---

## 1. Project Settings, Packages & Skeleton/Retargeting Pipeline

### Required Packages (Package Manager)
| Feature | Package Name | Notes |
|---|---|---|
| Procedural IK & Rigging | `com.unity.animation.rigging` | `TwoBoneIKConstraint`, `MultiAimConstraint`, `MultiParentConstraint`, `DampedTransform`, `ChainIKConstraint`. |
| Advanced Blending / MM | `Playables API` (built-in) + Optional `Kinemation` / `MxM` | Unity has no built-in Motion Matching; use `AnimationClipPlayable` + `AnimationMixerPlayable` for custom pose search or a third-party package. |
| 2D Skeletal Animation | `com.unity.2d.animation` + `com.unity.2d.ik` | Sprite Skinning, `LimbSolver2D` / `FABRIKSolver2D`, and bone weight painting for 2D characters. |
| Cloth & Secondary Motion | Built-in `Cloth` / `Magica Cloth 2` / `Dynamic Bone` | Built-in `Cloth` is CPU-heavy; prefer spring-damper bone chains or Job System solvers for hair/capes/accessories. |
| Facial Capture | `com.unity.live-capture` (ARKit Face) | 52 ARKit BlendShape live streaming and `AnimationClip` recording. |

### Import, Skinning & Humanoid Retargeting Rules
- **Skinning Quality:** `Project Settings -> Quality -> Skin Weights`: **4 Bones** on hero characters (or Unlimited if heavy shoulder/hip deformation requires it), **2 Bones** on distant NPCs (or 1 Bone at LOD2+). Fix LBS candy-wrapper twisting with DCC twist bones; if DQS is required, use GPU Compute Shader skinning or corrective BlendShape drivers.
- **Humanoid Avatar Retargeting:**
  1. Model Import -> `Rig -> Animation Type = Humanoid`, `Avatar Definition = Create From This Model`.
  2. In `Configure...`, run `Pose -> Enforce T-Pose` and verify all mandatory bones map green with `Hips` properly assigned as root.
  3. Enable **`Foot IK`** (on `AnimatorState`) and tune `Avatar -> Muscle & Settings` angle limits to minimize foot sliding across differently proportioned rigs.
  4. **Root Motion:** Enable `Animator.applyRootMotion = true`; configure clip `Bake Into Pose` flags (Rotation, Root Transform Position Y, XZ) deliberately—XZ `Bake Into Pose` ON for in-place walks, OFF for Root Motion attacks/climbs.
- **Morph Targets (BlendShapes):** Import -> `Model -> Import BlendShapes = True`, select **`Import`** or **`Calculate Blend Shape Normals`** instead of legacy `Calculate Normals` to prevent facial lighting seams.

---

## 2. Locomotion, IK, Blend Trees & Procedural Layers

### Animator Controller, Blend Trees & Upper/Lower Body Split
- **1D / 2D Blend Trees:** Always place `Walk (0.35)` and `Jog (0.7)` thresholds between `Idle (0)` and `Run (1)`; blending directly from `Idle -> Run` produces unnatural wading motion. For strafing TPS, use `2D Freeform Directional` (`MoveX`, `MoveY`).
- **Transition Settings:** For responsive action/combat games, set `Has Exit Time = False` and `Transition Duration = 0.08–0.15s` (fixed duration). Reserve `Has Exit Time = True` strictly for animations that must finish (attack follow-through, landing recovery).
- **Upper / Lower Body Split:** Create a second Animator layer (`UpperBody`, `Blending = Override`) with an `AvatarMask` enabling only `Spine` and above.
- **Additive Layer (Lean & Recoil):** Add a layer with `Blending = Additive`, `Weight = 0.6–1.0`. Drive 1-frame `LeanLeft` / `LeanRight` clips (reference pose = `RunForward`) using angular yaw velocity (`YawDelta / Time.deltaTime`).

### Animation Rigging (IK & Procedural Motion)
Attach `RigBuilder` to the character and keep `Rig Layers` evaluation order deterministic:
1. **Foot Placement / Ground IK:** `TwoBoneIKConstraint` (legs) + knee-front `Hint` (pole target). Cast `Physics.Raycast` each frame for ground height and normal; lower `pelvis` via `Mathf.SmoothDamp` toward the lowest foot so legs never hyper-extend.
2. **Weapon / Prop Grip & Look-At:** `TwoBoneIKConstraint` (left hand on foregrip) + `MultiAimConstraint` (chest/head aim tracking, splitting `Weight` e.g., `0.3` chest / `0.7` head).
3. **Motion Warping Equivalent:** Unity lacks built-in Motion Warping; during a Root Motion clip, use `Animator.MatchTarget(targetPos, targetRot, AvatarTarget.RightHand, new MatchTargetWeightMask(Vector3.one, 1f), startNormTime, endNormTime)` or interpolate remaining offset inside `OnAnimatorMove()`.

---

## 3. Physics, Ragdoll, Cloth, Hair & Facial/Skin/Eye Setup

### Hit React & Ragdoll Transition
- **Hitbox Detection:** Keep the main `CharacterController` / `CapsuleCollider` on a dedicated layer (`PlayerCapsule`) and bone-attached ragdoll colliders on `Hitbox`. Raycast weapons/melee exclusively against `Hitbox` to retrieve the exact struck bone `Transform`.
- **Active Ragdoll (Physical Animation):** Drive `ConfigurableJoint` targets with `slerpDrive` (`positionSpring` = stiffness, `positionDamper` = damping) matching target animation rotations. Keep `pelvis` kinematic until death; on death:
  1. Set `Animator.enabled = false`.
  2. Disable the main `CharacterController` / `CapsuleCollider`.
  3. Set all limb `Rigidbody.isKinematic = false`.
  4. Wait one `FixedUpdate` (`WaitForFixedUpdate`), then apply the death impulse via `AddForceAtPosition`.

### Cloth, Hair & Facial/Skin/Eye Shader Setup
- **Cloth & Secondary Motion:** On long capes, paint `Cloth` `Max Distance` to `0` at shoulders/waist and list only thigh/torso `CapsuleColliders` (excess colliders spike CPU cost). For hair strands, earrings, bags, and chains, use `DampedTransform` or a Job System spring-damper chain (calibrate critical damping with `scripts/spring_damper_calc.py`).
- **Hair (Hair Cards & HDRP Hair):** Use `HDRP/Hair` (Kajiya-Kay / Marschner dual highlight) in HDRP or a custom Anisotropic Hair Shader Graph in URP. Enable Alpha Clipping (`~0.3`) + Dithered Alpha / Depth Prepass to control sorting artifacts. Reserve strand-based hair (`Unity Hair System`) strictly for High-End PC HDRP hero characters.
- **Eye Shader (`HDRP/Eye` or URP Shader Graph):** Apply Parallax/Refraction UV offset for cornea refraction (`IOR = 1.33`); set **`sRGB (Color Texture) = False`** on `Height` and `AO` textures. Add separate `Eye Occlusion Mesh` and `Tear Line` meshes for eyelid shadow and lower-lid wetness.
- **Skin Shader (`HDRP/Lit` Subsurface Scattering or URP SSS):** Set `Material Type = Subsurface Scattering` with a skin `Diffusion Profile`. Author the Smoothness/Roughness map with an oilier T-zone (nose/forehead) and shinier lips. Add `Coat Mask` (Clear Coat) for the secondary narrow specular lobe (`IOR ~1.3`); **route Cavity / AO strictly to Specular Occlusion**, never darkening Diffuse albedo.

---

## 4. Debug Views, Profiling & Budget Control

### Unity Profiler & Runtime Optimization Settings
| Setting / Tool | Purpose |
|---|---|
| `Animator.cullingMode = CullUpdateTransforms` | Stops bone matrix updates for off-screen NPCs (`AlwaysAnimate` only for hero/cinematics). |
| `SkinnedMeshRenderer.updateWhenOffscreen = false` | Disables off-screen bounds recalculation (manually pad local bounds for extreme animation offsets). |
| `Unity Profiler -> Animation` module | Breaks down `Animator.Update`, `Animators.WriteJob`, and `MeshSkinning.Update` ms cost. |
| `Frame Debugger` | Inspects Hair Cards alpha overdraw, Skin SSS pass, and Eye Refraction draw-call costs. |
| `Scene View -> Gizmos (RigBuilder / IK)` | Live-draws `TwoBoneIKConstraint` targets/hints, bone chains, and ground raycast contacts. |
| `Optimize Game Objects` (Model Import -> Rig) | Strips unused bone `Transform` hierarchies for 30–50% CPU savings (expose only weapon/hand sockets via `Extra Transforms to Expose`). |
