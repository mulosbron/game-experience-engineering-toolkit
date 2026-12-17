# Character & Animation Blueprint (Mode B — From-Scratch Architecture Template)

> **Parent Agent:** `agents/character-animation-lead.md`  
> **Usage:** When building a new game (`Mode B`), complete Game Profile Intake (Step 0) and filter via `tools/character-game-type-filter.md` first; then fill out the 8-section production plan below tailored to the game's profile, engine, and target FPS budget.

---

## 1. Character Profile, Budget & Bone/LOD Architecture
- **Game Profile:** `[Dimension]` | `[Camera/Genre]` | `[Art Style]` | `[Engine]` | `[Platform & Target FPS]`
- **Concurrent Character Density:** `[Hero: 1 | Near NPCs: X | Mid/Far NPCs: Y]`
- **Bone & Skinning Budget (validated via `scripts/animation_budget_calc.py`):**
  - Hero LOD0: `[Max bones]` | Skin Weights: `[4/8 bones + Twist or DQS]`
  - NPC LOD0 / LOD1 / LOD2: `[Bone reduction steps]`
  - Animation Evaluation Budget (Game Thread): `[Target ms]` | URO / Culling rules: `[Distance thresholds]`

## 2. Skeleton, Retargeting & Asset Import Standard
- **Master Skeleton Standard:** `[UE5 Manny/Quinn | Unity Humanoid | Godot SkeletonProfileHumanoid | 2D Spine/Rig]`
- **Retargeting Strategy:** `[Retarget Root = pelvis, bone chains, T-Pose/A-Pose alignment rule]`
- **DCC -> Engine Export Rules:**
  - Scale & axis standard (Godot: scale before `Create Physical Skeleton`; UE5 Alembic Groom: `Scale 100`, `Rot X=90`, `Scale (1,-1,1)`).
  - Morph Target & LOD rule (Blender: `Apply Modifiers = OFF`, `fbx_type = LODGroup`, strict LOD creation order).

## 3. Locomotion Architecture (Motion Matching vs. State Machine / Blend Space)
- **Selected Locomotion Model:** `[Sparse Motion Matching (13/26/60 clips) | 2D/3D State Machine + Blend Space]`
- **Movement & Trajectory Calibration:** Capsule acceleration/braking/turn-rate parameters and clip speed thresholds (`Idle -> Walk -> Jog -> Run`; Godot 2D: `Discrete/Capture`).
- **Root Motion & Motion Warping Scope:** Which moves are capsule-driven (standard locomotion/platforming) vs. Root Motion + `Motion Warping` (`Skew Warp` / `MatchTarget` — mantling, cover, finishers).
- **Upper/Lower Body & Additive Layers:** `Layered Blend per Bone` (`spine_01`) / `AvatarMask` split + angular-velocity `Additive Lean` (`Smoothing ~0.3s`) + `LookAt` weight distribution.

## 4. IK, Control Rig & Procedural Motion Pipeline
- **Exact Evaluation Order:**
  - UE5 GASP: `Steering Node` -> `Offset Root Bone` -> `Foot Placement` -> `Mesh-Space Additive`
  - Godot 4.6: `TwoBoneIK3D` (Pole Target + `SpringArm3D`) -> `FABRIK3D` -> `LookAtModifier3D` -> `CopyTransformModifier3D` (`Deterministic` setting)
  - Unity: `RigBuilder` layer order (`Foot IK` -> `Hand/Weapon TwoBoneIK` -> `MultiAim`)
- **Multi-Legged / Creature Strategy (if applicable):** UE5.6+ `Locomotor` (`Phase Offset` 0.75 quadruped / 0-0.25-0.5-0.75 spider) or custom `FABRIK` + angle limits (`Use Preferred Angles`).

## 5. Hit Reactions, Ragdoll & Secondary Physics
- **Hitbox & Trace Architecture:** Dedicated `Bullet`/`Hitbox` channel (Capsule = Ignore, Skeletal Mesh = Block -> exact bone name).
- **Live Physical Response (Active Ragdoll / Physics Control):** Keep `pelvis` kinematic; limb spring/damper parameters (from `scripts/spring_damper_calc.py`).
- **Death Ragdoll Sequence:** Disable physics control -> disable capsule collision -> wait 1 tick (`Delay Until Next Tick` / `0.05s await`) -> apply killing impulse. Define max concurrent ragdolls and sleep/freeze timer.

## 6. Cloth & Hair (Groom / Hair Cards) Pipeline
- **Cloth Strategy:** `[Chaos Cloth + MaxDistance + Anim Drive 0.5–0.7 | SpringBone | Baked]` — specify which garments simulate vs. bone-driven/baked.
- **Hair Strategy & LOD Chain:**
  - `LOD0–1`: `[Groom Strands + Binding Asset + Compute Skin Cache | Hair Cards]`
  - `LOD2–4`: `[Hair Cards — Card Compact, Masked 0.3, PDO (1 - DepthMap) + DitherTemporalAA (-0.5)]`
- **Secondary Accessory Motion:** Critical damping parameters ($\zeta \approx 0.7\text{–}1.0$) for accessory bone chains.

## 7. Facial Animation, Eye & Skin Shading (When Visible)
- **Facial System:** `[ARKit 52 Blend Shapes + Live Link | Bone-Driven Face | Stylized 12–20 Morphs | Skipped (Top-Down/2D)]`
- **Eye Shader Standard:** `IOR = 1.33` Parallax UV + `Height/AO (sRGB = False)` + **`Eye Shadow Mesh`** + **`Tear Line (Gasket)`** + mirrored UV verification.
- **Skin Shader Standard:** `Subsurface Profile` (thin ears/nostrils, thick lips/lids) + oily T-zone Roughness + Dual Specular Lobe (`Clear Coat IOR ~1.3`) + **Specular-Only Cavity (Diffuse Cavity OFF)**.

## 8. Verification, Debug Views & Cross-Agent Handoff
- **Mandatory Verification Tests:**
  1. Walk/turn test on 30° slopes and stairs (zero foot sliding or knee inversion).
  2. Sharp 180° keyboard snap and run-and-attack test (zero thrashing or upper/lower disconnect).
  3. Full-sprint death ragdoll and bullet hit-react test (zero capsule launch or cloth clipping).
  4. Max-crowd stress test in `stat Anim` / `Profiler` / `Display Overdraw`.
- **Cross-Agent Handoff:**
  - `agents/lookdev-lighting-director.md`: Validate Skin SSS, Hair anisotropic highlights, Eye parallax lighting, and TAA ghosting.
  - `agents/gameplay-feel-vfx.md`: Sync hit-stop, attack cancel windows, and impact VFX/impulses.
  - `agents/performance-qa-auditor.md`: Final sign-off on bone counts, Groom/Cloth, and Game Thread animation ms (veto authority).
