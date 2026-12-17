# Character & Animation Game-Type Filter

> **Parent Agent:** `agents/character-animation-lead.md`  
> **Usage:** Once Game Profile Intake (Step 0) is complete, filter every character/animation technology to be recommended or audited through the 3 matrices below. Eliminate technologies that conflict with the profile; if the user explicitly requests one, clearly state the performance or genre mismatch.

### Legend
- **`✅ REQUIRED / CORE`:** Standard or high-priority foundational technology for this profile.
- **`🟡 CONDITIONAL`:** Use only if art style (e.g., photorealistic vs. stylized), close-up frequency, or budget allows.
- **`❌ DO NOT USE / SKIP`:** Pointless, visually detrimental, or unnecessarily expensive for this profile—do not recommend.

---

## 1. Dimension Matrix

| Technology / Technique | 2D (Sprite / 2D Skeletal) | 2.5D (3D Character + 2D Plane) | 3D (Full 3D World) |
|---|---|---|---|
| **Skeletal Animation (3D Rig + LBS)** | ❌ DO NOT USE / SKIP *(use 2D Spine/Sprite Skinning)* | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE |
| **Dual Quaternion Skinning (DQS) / Twist Bones** | ❌ DO NOT USE / SKIP | 🟡 CONDITIONAL *(close camera / muscular style)* | ✅ REQUIRED / CORE *(hero characters)* |
| **IK Retargeting (IK Rig / Humanoid Avatar)** | ❌ DO NOT USE / SKIP | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE |
| **Control Rig & Full-Body IK (FBIK)** | ❌ DO NOT USE / SKIP *(use 2D Limb/FABRIK2D)* | 🟡 CONDITIONAL *(ladders/ledge grabs)* | ✅ REQUIRED / CORE |
| **Foot IK / Foot Placement (Slope + Lock)** | ❌ DO NOT USE / SKIP | ✅ REQUIRED / CORE *(sloped platforms)* | ✅ REQUIRED / CORE |
| **Motion Matching (Sparse / GASP)** | ❌ DO NOT USE / SKIP | 🟡 CONDITIONAL *(13-clip Sparse Platformer)* | ✅ REQUIRED / CORE *(realistic TPS/Action)* |
| **State Machines & Blend Spaces** | ✅ REQUIRED / CORE *(`Discrete`/`Capture`!)* | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE |
| **Root Motion & Motion Warping** | ❌ DO NOT USE / SKIP *(code/curve-driven motion)* | 🟡 CONDITIONAL *(ledge climb/vaulting)* | ✅ REQUIRED / CORE *(climbing, finishers, cover)* |
| **Additive Animation (Lean, Recoil, Breathing)** | 🟡 CONDITIONAL *(if 2D skeletal layered)* | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE |
| **Ragdoll & Physical Animation (Hit React)** | ❌ DO NOT USE / SKIP *(2D physics/breakables)* | 🟡 CONDITIONAL *(plane-constrained 2D ragdoll)* | ✅ REQUIRED / CORE |
| **Chaos Cloth / Real-Time Cloth** | ❌ DO NOT USE / SKIP | 🟡 CONDITIONAL *(capes/scarves)* | ✅ REQUIRED / CORE *(hero cape/skirt)* |
| **Groom / Strand Hair** | ❌ DO NOT USE / SKIP | ❌ DO NOT USE / SKIP *(Hair Cards suffice)* | 🟡 CONDITIONAL *(photorealistic hero + PC/Console only)* |
| **Hair Cards (Anisotropic + PDO/Dither)** | ❌ DO NOT USE / SKIP | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE |
| **Facial Animation & ARKit 52 Blend Shapes** | ❌ DO NOT USE / SKIP *(2D facial sprite frames)* | 🟡 CONDITIONAL *(if cinematic close-ups exist)* | 🟡 CONDITIONAL *(dialogue/close-up driven)* |
| **Eye Shading (Parallax + Tear Line + Shadow Mesh)** | ❌ DO NOT USE / SKIP | ❌ DO NOT USE / SKIP | 🟡 CONDITIONAL *(photorealistic close-ups)* |
| **Skin Shading (Dual-Lobe SSS + Specular Cavity)** | ❌ DO NOT USE / SKIP | 🟡 CONDITIONAL *(close photorealistic camera)* | 🟡 CONDITIONAL *(photorealistic / semi-stylized)* |
| **Secondary Motion (Spring-Damper / Jiggle)** | 🟡 CONDITIONAL *(2D bone springs)* | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE |

---

## 2. Camera & Genre Matrix

| Technology / Technique | FPS | TPS (Action / Adventure) | Top-Down / Isometric | Platformer | VR | Fighting / Hack & Slash |
|---|---|---|---|---|---|---|
| **Motion Matching (Sparse / GASP)** | 🟡 CONDITIONAL *(3rd-person shadow/MP)* | ✅ REQUIRED / CORE | 🟡 CONDITIONAL *(Blend Space usually suffices)* | 🟡 CONDITIONAL *(~13 clips, responsiveness first)* | ❌ DO NOT USE / SKIP | ❌ DO NOT USE / SKIP *(frame-exact State Machine!)* |
| **Foot IK / Foot Placement** | 🟡 CONDITIONAL *(if feet visible looking down)* | ✅ REQUIRED / CORE | 🟡 CONDITIONAL *(sloped terrain)* | ✅ REQUIRED / CORE *(slopes/ledges)* | ✅ REQUIRED / CORE *(procedural body)* | 🟡 CONDITIONAL *(optional on flat arenas)* |
| **Full-Body IK & Hand/Weapon IK** | ✅ REQUIRED / CORE *(1st-person hands/weapons)* | ✅ REQUIRED / CORE | ❌ DO NOT USE / SKIP *(Aim look-at suffices)* | 🟡 CONDITIONAL *(ledge grabs)* | ✅ REQUIRED / CORE *(hand/head tracking required)* | 🟡 CONDITIONAL *(grabs/throws)* |
| **Root Motion & Motion Warping** | 🟡 CONDITIONAL *(mantle/executions only)* | ✅ REQUIRED / CORE | 🟡 CONDITIONAL *(dash/lunge attacks)* | ❌ DO NOT USE / SKIP *(breaks air control)* | ❌ DO NOT USE / SKIP *(motion sickness!)* | ✅ REQUIRED / CORE *(combo advance + finishers)* |
| **Layered Blend (Upper/Lower Body Split)** | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE *(run-and-gun)* | 🟡 CONDITIONAL | ✅ REQUIRED / CORE | 🟡 CONDITIONAL *(mostly full-body combos)* |
| **Additive Lean & Look-At** | 🟡 CONDITIONAL *(weapon sway)* | ✅ REQUIRED / CORE | 🟡 CONDITIONAL *(subtle torso lean)* | ✅ REQUIRED / CORE *(sense of speed)* | ❌ DO NOT USE / SKIP *(real head tracking)* | 🟡 CONDITIONAL |
| **Physics Control Hit React & Ragdoll** | ✅ REQUIRED / CORE *(enemies)* | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE *(light ragdoll)* | ❌ DO NOT USE / SKIP *(crisp death animation)* | ✅ REQUIRED / CORE *(physical interaction)* | 🟡 CONDITIONAL *(hit-stun priority; death only)* |
| **Chaos Cloth / Physical Cloth** | ❌ DO NOT USE / SKIP *(except NPC capes)* | ✅ REQUIRED / CORE *(hero cape/garments)* | 🟡 CONDITIONAL *(simple spring bone suffices)* | 🟡 CONDITIONAL *(scarf/cape)* | 🟡 CONDITIONAL *(watch arm/hand clipping)* | ✅ REQUIRED / CORE *(with high `Anim Drive`)* |
| **Groom / Strand Hair** | ❌ DO NOT USE / SKIP *(except cinematic NPCs)* | 🟡 CONDITIONAL *(hero + LOD2 Cards)* | ❌ DO NOT USE / SKIP *(never visible)* | ❌ DO NOT USE / SKIP | ❌ DO NOT USE / SKIP *(breaks 90+ FPS budget)* | 🟡 CONDITIONAL *(1v1 close-up fighters only)* |
| **ARKit 52 Facial + Eye Parallax + Dual-Lobe Skin** | 🟡 CONDITIONAL *(dialogue NPCs)* | ✅ REQUIRED / CORE *(narrative/cutscene heavy)* | ❌ DO NOT USE / SKIP *(camera too far)* | ❌ DO NOT USE / SKIP | 🟡 CONDITIONAL *(social VR / close NPCs)* | 🟡 CONDITIONAL *(intro/victory close-ups)* |

---

## 3. Platform & Hardware Budget Matrix

| Technology / Technique | High-End PC (RTX 4070+) | PS5 / Xbox Series X | Mid PC / Handheld (Steam Deck / Switch 2) | Mobile (iOS / Android) |
|---|---|---|---|---|
| **Max Bone Count (Hero / NPC)** | 120–250 (incl. face) / 60–90 | 100–180 / 50–75 | 75–120 / 35–55 | 45–75 / 20–35 |
| **Skin Weights & DQS** | 4–8 bones + Hero DQS / Twist | 4 bones + Twist / Corrective | 4 bones (Hero), 2 bones (NPC) | 2–4 bones (Hero), 1–2 bones (NPC) |
| **Motion Matching (GASP / Pose Search)** | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | 🟡 CONDITIONAL *(player only; NPC State Machine)* | ❌ DO NOT USE / SKIP *(memory & CPU cost)* |
| **Full-Body IK & Locomotor** | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | 🟡 CONDITIONAL *(Hero + nearest 3 NPCs)* | ❌ DO NOT USE / SKIP *(simple 2-Bone Foot IK only)* |
| **Physics Control Hit React & Active Ragdoll** | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | 🟡 CONDITIONAL *(max 3–5 concurrent ragdolls)* | ❌ DO NOT USE / SKIP *(baked death anim or max 2 ragdolls)* |
| **Chaos Cloth (Real-Time)** | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE *(Hero + Boss)* | 🟡 CONDITIONAL *(Hero only; NPC spring bone)* | ❌ DO NOT USE / SKIP *(baked anim or 3–5 bone spring)* |
| **Groom / Strand Hair** | 🟡 CONDITIONAL *(LOD0–1 Strands, LOD2+ Cards)* | 🟡 CONDITIONAL *(Hero/Cutscenes only)* | ❌ DO NOT USE / SKIP *(Hair Cards)* | ❌ DO NOT USE / SKIP *(Hair Cards / solid mesh)* |
| **Hair Cards (PDO + DitherTAA)** | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE *(Alpha Clip, low overdraw)* | ✅ REQUIRED / CORE *(simple Alpha Test, PDO off)* |
| **ARKit 52 Morph Targets** | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | 🟡 CONDITIONAL *(15–25 primary shapes or bone face)* | 🟡 CONDITIONAL *(bone-driven face or 8–12 shapes)* |
| **Eye Parallax + Dual-Lobe Skin SSS** | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | 🟡 CONDITIONAL *(simplified SSS + single specular)* | ❌ DO NOT USE / SKIP *(pre-integrated skin LUT + matcap eye)* |
| **Update Rate Optimization (URO / Anim Culling)** | 🟡 CONDITIONAL *(crowds)* | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE | ✅ REQUIRED / CORE |
