# Character & Animation Critique Rubric (Mode A — Audit Scorecard)

> **Parent Agent:** `agents/character-animation-lead.md`  
> **Usage:** When auditing an existing game's character quality, animation fluidity, IK/locomotion responsiveness, physics/cloth/hair simulation, and facial/skin/eye believability, score each of the 10 criteria below from `0–10`. Mark criteria eliminated (`❌`) by `tools/character-game-type-filter.md` as `N/A` and normalize the remaining criteria to `100`.

---

## 10-Criterion Audit Rubric

| # | Criterion | 0–3 Critical Failure | 4–6 Mediocre / Artificial | 7–10 Production Quality | Reference |
|---|---|---|---|---|---|
| **1** | **Skeleton, Skinning & Retargeting Cleanliness** | Candy-wrapper collapse at shoulders/wrists; floating feet or broken hip height after Mixamo/retargeting. | Acceptable baseline deformation, but extreme bends lose volume or pop joints. | LBS + twist bones (or DQS) preserve volume cleanly; `pelvis` retarget root and bone chains match proportions accurately. | `references/animation-and-characters.md` §1A |
| **2** | **Locomotion Fluidity & Responsiveness (State Machine / MM)** | `Idle -> Run` blends look like wading through water; keyboard direction snaps cause clip thrashing or sluggish input lag. | Basic walk/run works, but starts/stops/pivots pop harshly or capsule feels disconnected from visuals. | Intermediate speed thresholds complete; Motion Matching (or clean Blend Space) follows `Steering Node -> Offset Root -> Foot Placement -> Additive` smoothly and responsively. | `references/animation-and-characters.md` §1C, §1D |
| **3** | **Foot Grounding, Slope Adaptation & Foot IK** | Feet sink into or float above stairs/slopes; visible foot sliding during turns. | Acceptable on flat ground, but knees hyper-extend on slopes or foot lock slips. | `Foot Placement` + curve-driven Foot Lock + `pelvis` drop and knee pole target/preferred angles plant feet solidly on all slopes. | `references/animation-and-characters.md` §1B, §1C |
| **4** | **Procedural Layers, Upper/Lower Split & Motion Warping** | Attacking/shooting while running freezes the legs; mantling or finishers miss targets and punch thin air. | Upper/lower split works, but lacks cornering lean or head/eye look-at; movement feels robotic. | `Layered Blend per Bone` + angular-velocity `Additive Lean` + `LookAt` + `Motion Warping` (`Skew Warp`) lock cleanly onto targets. | `references/animation-and-characters.md` §1C, §1D |
| **5** | **Hit Reactions & Ragdoll Transitions** | Shot/struck enemies show zero flinch, or dying enemies collide with an invisible capsule and rocket away / jitter. | Death ragdoll works, but live physical hit-react is absent or transition pops for 1 frame. | Custom `Bullet` channel hits exact bone; `pelvis` stays kinematic during hit-react; death disables capsule + waits 1 tick before impulse. | `references/animation-and-characters.md` §1E |
| **6** | **Cloth & Secondary Motion** | Capes/skirts clip through legs, stretch like rubber, or character runs like a rigid statue with zero follow-through. | Basic cloth/spring bones exist, but explode during fast attacks, oscillate robotically from low damping, or burn excess CPU. | `MaxDistance` weight map + kinematic collision + `Anim Drive` (0.5–0.7) and critically damped spring-dampers deliver believable weight and zero clipping. | `references/animation-and-characters.md` §1E, §1F |
| **7** | **Hair Quality & LOD Switching (Groom / Hair Cards)** | Hair looks like a solid plastic helmet, card edges show harsh alpha cutouts, or transparency overdraw shimmers heavily. | Hair Cards are passable, but root/tip gradients are flat, depth is weak, or distant NPCs keep heavy Groom enabled. | `Shading Model = Hair` + Root/Tip gradient + `PDO` (`1 - DepthMap`) + `DitherTemporalAA` (or seamless `LOD0–1` Groom -> `LOD2+` Hair Cards). | `references/animation-and-characters.md` §1F |
| **8** | **Facial Animation & Morph Target Integrity** | Talking characters only flap their jaw; no blinks/brow motion; morph targets break or vanish across LODs. | Basic lip-sync exists, but upper face (brows/eyelids/cheeks) is frozen and expressions feel wooden. | ARKit 52 Blend Shapes (or stylized equivalent) transferred across all LODs, lively eye/brow micro-motion, and synchronized `Binding Assets`. | `references/animation-and-characters.md` §1G |
| **9** | **Eye & Skin Shading Realism** | "Dead doll" stare (flat eyeball, missing shadow/tear line) or uniform waxy/clay-like lifeless skin. | Basic SSS and eye gloss present, but missing T-zone oiliness, Clear Coat, or corneal parallax; Diffuse Cavity dirties skin. | `IOR 1.33` Eye Parallax + `Eye Shadow Mesh` + `Tear Line` + Dual-Lobe Skin SSS (oily T-zone + **Specular-Only Cavity**). | `references/animation-and-characters.md` §1G |
| **10** | **Animation & Simulation Performance Budget** | Off-screen NPCs run full-rate IK/Cloth/Groom; Game Thread anim eval or Hair/Physics blows frame budget. | Hero budget is reasonable, but crowd scenes lack URO/culling or LOD bone reduction. | Within `animation_budget_calc.py` limits; URO / `CullUpdateTransforms` / LOD bone & card transitions active; parallel anim eval enabled. | `references/engine-profiles/*-animation.md` §4 |

---

## Standard Audit Output Template (Mode A)

Always present audit findings in this structure:

```markdown
### Character & Animation Audit Summary
- **Game Profile:** [Dimension] | [Camera/Genre] | [Art Style] | [Engine] | [Platform & Target FPS] | [Concurrent Characters]
- **Total Score:** **X / 100** *(Active Criteria: Y/10)*
- **Executive Diagnosis:** [1–2 sentence summary of the primary bottleneck and believability gap]

### Top 3 Prioritized Interventions
1. **[Issue Title — e.g., Death Ragdoll Capsule Explosion]**
   - **Scene Symptom:** [What the user sees in-game]
   - **Technical Root Cause:** [Underlying cause — e.g., enabling ragdoll physics before disabling capsule collision]
   - **Engine-Specific Action:** [Exact node, CVar, setting path, or code step]
   - **Expected Impact:** [Visual/gameplay feel and ms budget impact]
   - **Verification:** [Exact debug view or profiler tool to confirm the fix]

2. **[Second Critical Issue]** ...
3. **[Third Critical Issue]** ...
```

---

## Instant Red Flags (Catch Immediately)

If any of the following symptoms appear, flag immediately as `0–3 Critical Failure` and promote to Priority 1:
- **Capsule Launch:** Ragdoll enabled on death without disabling `Capsule Collision`, or impulse applied without `Delay Until Next Tick` / `0.05s await`.
- **Godot 2D `Continuous` Trap:** 2D sprite `AnimationTree` BlendSpace left in `Continuous` mode (stuttering/missing frames).
- **Wrong Motion Matching Node Order:** `Steering Node` not placed first, or `Additive Lean` applied before `Foot Placement`.
- **Diffuse Cavity Dirt:** Skin shader routes Cavity map into Diffuse/Albedo (making skin look dirty/diseased).
- **Eye `sRGB` & Missing Mesh Error:** Eye `Height`/`AO` textures left with `sRGB` enabled, or `Eye Shadow Mesh` / `Tear Line` omitted.
- **Blender `Apply Modifiers` Disaster:** FBX exported with `Apply Modifiers` enabled, silently wiping all Morph Targets (Shape Keys).
- **Godot Post-Ragdoll Scaling:** Model scaled after running `Create Physical Skeleton` (corrupting joint/collider sizes).
- **Groom `Support Compute Skin Cache` Disabled:** UE5 Groom imported without Compute Skin Cache enabled or missing its `Binding Asset`.
