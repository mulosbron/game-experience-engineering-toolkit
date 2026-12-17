# Screenshot & Scene Critique Rubric (Environment & Tech Art Audit)

Used by `agents/environment-tech-artist.md` in **Mode A (Audit Existing Game)** to systematically score a screenshot, video frame, or map/material setup and produce the top 3 prioritized fixes.

> **Prerequisite:** Verify the game profile via `tools/environment-game-type-filter.md` before scoring. Mark out-of-scope criteria as `N/A` and exclude them from the total score.

---

## 1. 10-Point Environment & Tech Art Rubric (0–10 per Criterion)

| # | Criterion | 0–3 (Critical Defect) | 4–6 (Mediocre / Artificial) | 7–10 (Production Quality) | Reference |
|---|---|---|---|---|---|
| **1** | **PBR & Material Accuracy** | Shadows baked into Albedo; wrong sRGB (Normal/Roughness not Linear); plastic metals; uniform roughness. | Basic Metallic/Roughness works, but micro-contrast, Detail Normals, or proper shading models are missing. | Energy-conserving PBR, rich Roughness storytelling, RNM normal blending, purposeful shading models (`Clear Coat`, `SSS`, `Cloth`). | `materials-and-surfaces.md` |
| **2** | **Texel Density & Modular Consistency** | Blurry and ultra-sharp textures side by side; stretched rock UVs; light leaks between modular seams. | Acceptable overall resolution, but Trim Sheet scale drifts or seams show. | Consistent `px/m` (`texel_density_calc.py`), Triplanar/Trim Sheet discipline, crisp grid snap, clean Asset Zoo transitions. | `materials-and-surfaces.md` |
| **3** | **Anti-Tiling, Weathering & Decals** | Obvious checkerboard tiling across terrain/walls; factory-fresh sterile assets; spotless corners/bases. | Mild macro variation, but edge wear, grime masks, or DBuffer/Mesh Decals feel weak. | Organic Stochastic/Cell Bombing, Curvature-driven wear, DBuffer/Mesh Decals, believable `Wetness`/`Weathering`. | `materials-and-surfaces.md` |
| **4** | **Silhouette, Geometry & Edge Catchlights** | Razor-sharp 90° edges; smoothing/gradient warps; torn Nanite Tessellation corners; glass inside Nanite. | Core shapes read, but outer silhouettes feel flat or LODs pop harshly. | Bold `Silhouette Detail`, `Bevel/Chamfer + Weighted Normals`, clean LOD/HLOD or optimized Nanite + separate Non-Nanite glass. | `geometry-and-detail.md` |
| **5** | **Atmosphere, Sky & Depth Separation** | Flat painted sky; glowing bright-blue night sky (additive Height Fog bug); distant peaks match foreground contrast; banding. | Basic Sky Atmosphere and fog exist, but Aerial Perspective, Mie haze, or cloud shadows feel weak. | Physical Rayleigh/Mie balance, black `Inscattering` Height Fog, clean Froxel Fog (`IGN`/blue noise), and `Cloud Shadows`. | `atmosphere-and-sky.md` |
| **6** | **Water, Shoreline & Wetness** | Hard razor shoreline seam (no Depth Fade); straight river panner; bone-dry shore rocks; red Shader Complexity Translucent water. | `Single Layer Water` or basic waves exist, but depth absorption, caustics, foam, or interactive ripples are missing. | `Depth Fade (~25–30 cm)`, `Depth-Based Color`, `IOR 1.333` refraction, 3-phase `Flow Maps`, wet shore bands, optimized FFT/Gerstner. | `water.md` |
| **7** | **Foliage, Wind & Translucency** | Frozen statue trees; pitch-black backlit leaves; heavy alpha overdraw; harsh LOD pop-in. | Basic WPO wind and instancing exist, but trees sway in lockstep or distant forests tank FPS. | `MPC_Wind` + position phase offset, `Pivot Painter`, `Two-Sided Foliage` translucency, `Alpha-to-Coverage`, `Dithered LOD`, and `Impostors`. | `foliage-and-nature.md` |
| **8** | **Terrain & Ground Blending** | Muddy gray grass-dirt blends; rocks and tree roots stab sharply into flat dirt; barren ground. | `Landscape Layers` exist, but `Height-Based Blend`, `Ground Cover`, or `Rocks & Debris` clustering is weak. | Crisp crevice-filling `LB_HeightBlend`, `RVT Terrain Blending` (proper normal transforms), rich `Ground Cover`, and `PCG Biomes`. | `foliage-and-nature.md` |
| **9** | **World Storytelling, Composition & Scale** | Empty showroom spaces; players lose orientation (no Leading Lines/Landmarks); "mini-me" scale errors; color chaos. | Basic prop layout exists, but behavioral traces (Mimesis), rest areas (`60%/40%`), or color hierarchy are weak. | Strong `Environmental Storytelling` (Mimesis + Semiotics), `70/20/10` color pyramid, ergonomic scale, clear `Leading Lines`. | `world-building.md` |
| **10** | **Streaming, Culling & Memory Health** | Blurry streaming textures (pool overflow); hundreds of unbatched meshes; broken `Cull Distance` on `Movable` meshes. | Basic frustum/LOD works, but missing `ISM/PLA`, `Hi-Z Occlusion`, `HLOD`, or `Data Layers` causes FPS swings. | Clean `ISM+Nanite`/`PLA`, `Hi-Z Occlusion`, `Static` mobility `Cull Distance`, `Mipmap + Anisotropic 8×–16×`, smooth World Partition. | `geometry-and-detail.md` + `world-building.md` |

---

## 2. Standard Audit Output Template

```markdown
### Game Profile Summary
- **Genre & Dimension:** [e.g., 3D Open-World TPS, Photorealistic]
- **Engine & Target:** [e.g., Unreal Engine 5.7, PS5 / 60 FPS (16.66 ms)]

### Environment & Tech Art Score: [X / 100] (Average of applicable criteria)
- **Strengths:** [Up to 2 concise bullets]
- **Primary Environment Bottlenecks:** [Up to 3 concise bullets — lowest-scoring criteria]

### Top 3 Prioritized Interventions (Highest Impact → Lowest Cost)

#### 1. [Intervention Title — e.g., Fixing Night Sky Exponential Height Fog Conflict]
- **Scene Symptom:** [What looks wrong on screen?]
- **Technical Root Cause:** [Concept from reference — e.g., Additive Fog Inscattering Color left blue]
- **Engine-Specific Action:** [Exact setting path, parameter value, and CVar if applicable]
- **Estimated Impact:** Visual [High/Medium] | Performance/VRAM [`0 ms` or `±X.X ms / MB`]
- **Verification:** [Which debug view confirms the fix? e.g., Shader Complexity / Buffer Visualization]

#### 2. [Intervention Title]
...

#### 3. [Intervention Title]
...
```

---

## 3. Instant Red Flags (Catch Immediately)
- Night sky stays artificially bright blue → `Fog Inscattering Color` and `Directional Inscattering Color` in `ExponentialHeightFog` are not **BLACK (`0,0,0`)**!
- Normal / Roughness / Mask maps shade weirdly → **`sRGB = False` (Linear)** forgotten or DirectX/OpenGL green channel inverted!
- Concrete/metal corners tear open under Nanite Tessellation → Missing **Weighted Normals**!
- `Subsurface Profile` skin effect is invisible → `Opacity` inverted (**`Opacity = 1`** turns `Subsurface Profile` ON)!
- `Cull Distance Volume` isn't culling actors → Meshes are `Movable`/`Stationary` (**only `Static`** meshes are culled)!
- Using RVT for per-frame footprints / dynamic ripples → Re-renders whole tiles every frame and tanks FPS (RVT is for static terrain/roads)!
- Unity Shader Graph shoreline won't fade transparently → `Preserve Specular Lighting` is still checked ON!
