# Build-from-Scratch Blueprint — Environment & Tech Art

Used by `agents/environment-tech-artist.md` in **Mode B (Build from Scratch)** to produce an end-to-end, conflict-free, budgeted environment, material, atmosphere, and world-building plan.

---

## 1. Project Profile & Constraints (Mandatory Start)

- **Game Name / Concept:** `[Project name]`
- **Dimension:** `[2D / 2.5D / 3D]`
- **Camera & Genre:** `[FPS / TPS / Top-Down / Platformer / VR / Racing]`
- **Art Style & Color Pyramid:** `[Photorealistic / Semi-Stylized / Stylized / Pixel Art]` — `70%` base/neutral `[...]` | `20%` secondary `[...]` | `10%` accent `[...]`
- **Engine & Target Platform:** `[UE5 / Unity URP-HDRP / Godot 4 / Custom]` — `[Platform / 30–60–90–120 FPS]`
- **Standard Texel Density:** `[px/m]` *(Verify via `scripts/texel_density_calc.py`)*
- **Modular Kit Grid & Naming:** `[4m / 2m / 1m snap]` · Alphabetic variants (`_A`, `_B`, `_C`) · **Asset Zoo:** Yes

---

## 2. Material & Surface Architecture (`references/materials-and-surfaces.md`)

- **Workflow:** `PBR Metallic/Roughness` (Albedo `sRGB=True`; Normal/Roughness/Metallic/AO/Height/Mask **`sRGB=False`**)
- **Normal Blending Standard:** `RNM (Reoriented Normal Mapping)` (`Whiteout` on budget tiers) — *never linear `lerp`*
- **Master Material Library:**
  - `M_Standard_Opaque`: Base PBR + `Detail Normal` + `MPC_Weather` wetness + `Curvature` edge wear/grime
  - `M_Trim_Architectural`: `Trim Sheet` (`512 px/m`: 4m=2K, 2m=1K, 1m=512) + `Bevel/Weighted Normals`
  - `M_Organic_Terrain`: `LB_HeightBlend` + `Stochastic / Cell Bombing` (organic only) + `RVT` output
  - `M_Special_Surfaces`: `[Clear Coat / Anisotropy / Cloth (Sheen) / Subsurface Profile (Opacity=1) / Thin Translucent]`
- **Depth & Decal Policy:** `[POM (Min 8–16 / Max 32–64, Height Ratio 0.05–0.1) / Nanite Tessellation]` + `DBuffer Decals` + `Mesh Decals`

---

## 3. Geometry, LOD, Instancing & Culling (`references/geometry-and-detail.md`)

- **Geometry Path:** `[Nanite (PC/Console) / Clean LOD0–3 (Mobile/VR/Handheld)]`
- **Nanite Red Lines:** **`Weighted Normals` mandatory** if Nanite Tessellation is used; **glass/translucent surfaces kept as separate Non-Nanite meshes**
- **Instancing & Variation:** `[ISM + Nanite / HISM (legacy) / MultiMeshInstance3D / GPU Resident Drawer]` + `Per-Instance Custom Data`
- **Culling Stack:**
  - `Frustum Culling` (automatic)
  - `Hi-Z / HZB Occlusion Culling` (2-pass GPU culling)
  - `Distance Culling` (**`Static` mobility** meshes only in UE5)
  - `HLOD`: Trees/rocks = `Instancing`, distant buildings = `Merged`/`Simplified`/`Approximate`; HLOD collision **OFF**
- **Texture Memory & Streaming:** `Mipmapping (+33.3%)` + `Trilinear + Anisotropic (8×–16×)` + `[SVT / DirectStorage / Texture Streaming Pool]` *(Disable Mipmaps + `Nearest` for 2D Pixel Art!)*

---

## 4. Atmosphere, Sky & Weather (`references/atmosphere-and-sky.md`)

- **Sky:** `[Physical Sky Atmosphere (Rayleigh/Mie/Ozone) / Sky Dome / Godot shader_type sky / 2D Parallax]`
- **Fog Architecture:** `Exponential Height Fog` (**`Fog Inscattering` & `Directional Inscattering = BLACK`**) + `[Volumetric/Froxel Fog — GridPixelSize: 8 / 12 / 16]` + `IGN / Blue Noise` dithering
- **Clouds & Shafts:** `[Volumetric Clouds (Half-Res, Tracing Max Distance = POV) + Cast Cloud Shadows / Light Function]`
- **Central Weather & Wind Controllers:** `MPC_Weather` (`RainWetness` + delayed puddle timeline + Niagara `NS_Rain` roof collision) + `MPC_Wind`

---

## 5. Water & Foliage (`references/water.md` + `references/foliage-and-nature.md`)

| System | Selected Technology | Critical Parameter / Constraint |
|---|---|---|
| **Open Water / Ocean** | `[FFT Ocean (N cascades) / Gerstner (4–6 waves) / 2D Sine / None]` | `Single Layer Water`, `IOR 1.333`, `LEAN mapping`, `Vertex Interpolator` |
| **Rivers / Shorelines** | `[Flow Map (3-phase) + Depth Fade (~25–30 cm) + Wet Surfaces]` | Unity: `Preserve Specular Lighting = OFF`; underwater triplanar `Caustics` |
| **Interactive Water** | `[BP_FluidSim01 (Follow Player) / None]` | Character foot/calf/pelvis sockets + `VInterpTo` |
| **Foliage & Wind** | `[Two-Sided Foliage + Pivot Painter / Vertex Wind + Octahedral Impostors]` | `Alpha Cutout` + `Alpha-to-Coverage` + `Dithered LOD` + **`LOD1+` WPO/Interaction switch** |
| **Scattering & Terrain Blend** | `[PCG Biomes + RVT (BaseColor/Normal + World Height) / Ortho RT]` | Never update RVT per frame; transform normals `Tangent→World` write / `World→Tangent` read |

---

## 6. World Architecture & Environmental Storytelling (`references/world-building.md`)

- **Landscape / Map Sizing:** *(Verify via `scripts/landscape_streaming_calc.py`)*
  - Size: `[X × X km]` | Quads/Sections/Components: `[63×63 / 2×2 / 32×32, etc.]` | Partition Grid Size: `[2]`
- **Streaming & Layers:** `[World Partition + OFPA + Data Layers (Unloaded→Loaded→Activated) / Additive Scenes / Room Chunks]`
- **Prefabs & Reuse:** Editable structures = `Level Instance`; high-draw-call static clusters = **`Packed Level Actor (PLA)`**
- **Roads & Procedural Layout:** `[UE5.7 PCG Splines (Difference Binary to clear foliage) / Unity Splines]`
- **Set Dressing & Storytelling:**
  - `Large → Medium → Small` clustering + skirt meshes + odd-number groupings (`3, 5`) + `60%/40% Rest Areas`
  - **Mimesis** (behavioral traces, identity, mood, affordances) + **Semiotics** (icon / index / symbol) + `Leading Lines` + `Landmarks`
  - TPS ergonomic scale: slightly wider/deeper chairs & doors, **`1:1` seat height**

---

## 7. Implementation Milestones
1. Greybox & Ergonomic Scale Validation (`1:1` heights, door/corridor clearances, camera sweep)
2. Texel Density Lock (`texel_density_calc.py`) + Master Materials + Asset Zoo
3. Atmosphere, Fog (`Inscattering = BLACK`), Base Water & `MPC_Weather` / `MPC_Wind`
4. Foliage, `LB_HeightBlend`, `PCG Biomes` & `RVT Terrain Blending`
5. Set Dressing, `Clutter/Props`, `Leading Lines` & `Color Scripting (70/20/10)`
6. `HLOD`, `Hi-Z`, `Cull Distance`, `Texture Streaming` & `agents/performance-qa-auditor.md` Veto Sign-Off

---

## 8. Engine Startup Checklist & Verification
1. Apply baseline project settings and CVars from `references/engine-profiles/{engine}-environment.md`.
2. Audit the Asset Zoo map using `Texel Density`, `Shader Complexity`, `Buffer Visualization (BaseColor / Roughness / WorldNormal)`, and `Nanite Overview` (if applicable).
3. Submit `scripts/texel_density_calc.py` and `scripts/landscape_streaming_calc.py` outputs to `agents/performance-qa-auditor.md`.
