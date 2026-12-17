# Foliage & Nature

> **Owner Agent:** `agents/environment-tech-artist.md`  
> **Scope:** 16 concepts — Foliage Wind Animation, Vertex Wind, Pivot Painter, Grass Instancing, Grass Interaction, Tree Impostors, Foliage Translucency, Leaf Backlighting, Alpha-to-Coverage, Dithered LOD Transition, Procedural Scattering, Biome Rules, Ground Cover, Rocks & Debris Scattering, Terrain Blending, and Landscape Layers.  
> **Game-Type Note:** Full scope in 3D outdoor/open-world scenes. Skip RVT, Pivot Painter, and Octahedral Impostors in 2.5D/2D; use layered 2D sway shaders.

---

## 1. Diagnosis & Intervention Matrix (Symptom → Technical Concept → Agent Intervention)

### A. Wind Animation & Plant Interaction

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Trees and grass stand frozen like statues; the world feels dead" | **Foliage Wind Animation** | Drive all foliage from a global `MPC_Wind` direction/strength vector. Break synchronized swaying with world-position phase offsets (`sin(X/10) + sin(Y/10)`). |
| "Skeletal animation on hundreds of trees kills the CPU" | **Vertex Wind** | Replace skeletons with WPO (`World Position Offset`) shader motion: pin roots using **green vertex color** or local `Z` gradients; use `Simple Grass Wind` for grass and `Rotate About Axis` (`sway intensity ~0.02`) for trunks. |
| "Whole trees sway as one rigid block; branches and leaves don't flutter independently" | **Pivot Painter** | Bake SpeedTree/USD 4-level hierarchies (trunk → main branch → twig → leaf) into pivot textures (`Pivot Painter`) for independent hierarchical shader motion. |
| "Grass ignores the player or clips rigidly through character legs" | **Grass Interaction** | Lightweight: radial WPO push via `MPC_PlayerPosition` (`Radius ~100`, `Z offset -50`, `bend strength 50`). Advanced: 6 virtual-particle spring trail in an `MPC`; **disable on `LOD1+` via static switch** to protect GPU budget! |

---

### B. Rendering, Instancing, Shading & LOD

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Wide meadows cut frame rate in half" | **Grass Instancing** | Enable GPU Instancing (`Instanced`). Unity URP Terrain: `Detail Resolution per Patch 16–32`, disable `Cast Shadows` on dense blades where needed, and sample ground color from an orthographic `Render Texture` for seamless blending. |
| "Distant forests burn millions of triangles and choke the horizon" | **Tree Impostors** | Swap distant 3D trees to **Octahedral Impostors** (multi-angle single atlas, only `2` triangles) with dithered transitions. |
| "Backlit leaves and grass collapse into black silhouettes" | **Foliage Translucency** | Use a `Two-Sided Foliage` shader + leaf opacity/translucency mask (**keep trunks and branches opaque!**). |
| "Sunlight behind foliage doesn't warm or illuminate leaf edges" | **Leaf Backlighting** | Boost the view-vs-light transmission term ($-\vec{L}\cdot\vec{V}$) with a vibrant yellow-green `Subsurface Color`. |
| "Leaf cards look jagged/aliased, or alpha blending explodes overdraw" | **Alpha-to-Coverage** | Replace translucent `Blend` with **`Alpha Cutout / Alpha Testing`** (`clip`, `AlphaTest` queue, depth write + shadow casting) paired with MSAA/TAA-friendly `Alpha-to-Coverage`. |
| "Trees and grass visibly pop when switching LODs" | **Dithered LOD Transition** | Smooth LOD and camera-distance fades using `Bayer Matrix` stipple dithering (`Dither Temporal AA` / `Dither Fade`). |

---

### C. Procedural Scattering, Biomes & Terrain Blending

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Hand-placing thousands of trees and rocks takes forever and looks artificial" | **Procedural Scattering** | Scatter via slope, height, and water-distance rules. UE5.4–5.7 **`PCG Biomes`**: biome color map (`No Mips`, `sRGB = False`, `Clamp`), `VectorDisplacementmap` for texture data nodes. On slopes, set **`Orient Upwards ~0.8`** for trees/cacti and **`0`** for rocks. |
| "Desert, forest, and snow biomes bleed incoherently with illogical flora" | **Biome Rules** | Define per-biome texture + flora + rock density rule tables blended by mask falloff maps. |
| "Terrain has only big trees and bare grass texture—ground feels empty" | **Ground Cover** | Layer dry leaves, pebbles, twigs, and mushrooms with aggressive `Distance Culling` so detail vanishes cleanly beyond close range. |
| "Rocks and fallen logs look randomly dropped on top of flat dirt" | **Rocks & Debris Scattering** | Apply Large → Medium → Small clustering: surround hero rocks with matching rubble, gravel, and leaf litter. |
| "Razor-sharp seam where rocks or tree roots intersect terrain" | **Terrain Blending** | Configure **RVT (Runtime Virtual Texturing)**: Set 1 = `BaseColor/Specular/Roughness/Normal`, Set 2 = `World Height`. **Hard Rules:** Never use RVT for per-frame changing footprints (re-renders whole tiles); `Panner`, `Camera Distance`, and `POM` do not work inside RVT! Transform normals `Tangent → World` when writing and `World → Tangent` when reading; use `Vertex Interpolator` to cut pixel cost. |
| "Painted grass, mud, rock, and snow layers blur together unnaturally" | **Landscape Layers** | Use `Landscape Layer Blend (LB_HeightBlend)` so lower materials fill crevices first. For 3D caves/overhangs in UE5.8+, evaluate experimental **Mesh Terrain** (`Brush`, `Remesh`, `Tessellate`, `Boolean`, `Noise` modifier stack). |

---

## 2. Quick Foliage, PCG & RVT Calibration Table

| System | Reference Value / Rule | Critical Warning |
|---|---|---|
| **Wind Phase & Sway** | `Rotate About Axis` (`~0.02`), phase `sin(X/10)+sin(Y/10)`, `MPC_Wind` | Pin roots via green vertex color or local `Z` gradient |
| **Grass Interaction (WPO)** | `MPC_PlayerPosition` (`Radius ~100`, `Z -50`, `bend 50`) | **Disable 6-particle spring trail on `LOD1+` via static switch!** |
| **Unity URP Terrain Grass** | `Instanced`, GPU Instancing ON, `Detail Resolution per Patch 16–32` | Disable `Cast Shadows` on dense grass; use Ortho RT for ground tint |
| **PCG Biomes (UE5.4–5.7)** | Biome Map: `No Mips`, `sRGB=False`, `Clamp` (`VectorDisplacementmap`) | `Orient Upwards ~0.8` (trees/cacti), `0` (rocks) |
| **RVT Terrain Blending** | Set 1: Base/Spec/Rough/Normal · Set 2: World Height | Not for per-frame updates; no `Panner`/`POM`/`Camera Distance`; `Tangent↔World` normal transform required |

---

## 3. Execution Checklist (Audit & Build)
1. **Overdraw & Cutout Check:** Use `Alpha Cutout` + `Alpha-to-Coverage` and tight card geometry instead of translucent `Blend`.
2. **LOD & WPO Budget:** Verify `Octahedral Impostors` + `Dithered LOD` on distant trees and `WPO Disable Distance` / `LOD1+` switches on grass.
3. **Seamless Grounding:** Blend rock/root bases into terrain with `RVT` (UE5) or `Ortho Render Texture` (Unity) + `LB_HeightBlend`.
