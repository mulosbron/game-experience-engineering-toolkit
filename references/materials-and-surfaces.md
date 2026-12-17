# Materials & Surfaces

> **Owner Agent:** `agents/environment-tech-artist.md`  
> **Scope:** 44 concepts — PBR/GGX BRDF, Normal Blending (RNM/Whiteout/UDN), POM, Displacement/Tessellation, Triplanar, Layered/Height Blending, Shading Models (Clear Coat, Anisotropy, Sheen, SSS, Thin-Film), Trim Sheets, Anti-Tiling, Decals, Weathering, and Wetness.  
> **Game-Type Note:** Full scope in 3D. 2.5D emphasizes PBR/Trim Sheets and subtle Height Blending. 2D uses sprite shaders, palette/wet tinting, and optional 2D normal maps.

---

## 1. Diagnosis & Intervention Matrix (Symptom → Technical Concept → Agent Intervention)

### A. PBR Fundamentals, BRDF & Energy Conservation

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Materials look plastic in one light and blown out or too dark in another" | **PBR (Physically Based Rendering)** | Enforce physical energy conservation ($k_d + k_s \le 1$) instead of ad-hoc specular tweaks; calibrate all surfaces to real-world albedo/roughness ranges. |
| "Metal blends into paint/plastic, or metals look like matte stone" | **Metallic / Roughness Workflow** | Keep `Metallic` binary: `0` for pure dielectrics, `1` for pure metals (intermediate values only on rust/dust transitions). `Metallic=1` zeroes diffuse ($k_d \cdot (1-\text{metallic})$) and drives $F_0$ from Albedo. |
| "Baked shadows or highlights inside textures clash when lighting moves" | **Albedo / Base Color** | Delight photographs to strip shadows, AO, and specular highlights; `Albedo` must contain pure reflectance only (`sRGB = True`). |
| "Very rough surfaces (0.8–1.0) darken unnaturally" | **Multi-Scatter Energy Compensation** | Enable multi-scatter microfacet energy compensation to fix single-scatter energy loss (default in modern UE5/HDRP/Godot BRDFs). |
| "Highlights and grazing Fresnel look like dated Blinn-Phong" | **GGX / Microfacet BRDF** | Use Cook-Torrance specular ($\frac{D \cdot F \cdot G}{4(n\cdot l)(n\cdot v)}$) with GGX/Trowbridge-Reitz NDF ($\alpha = \text{roughness}^2$), Smith-Schlick GGX visibility, and Schlick Fresnel. |
| "Every surface has uniform glossiness, looking brand-new out of a factory" | **Roughness Maps** | Roughness carries 70% of surface storytelling. Author a Linear (`sRGB = False`) roughness map contrasting matte wear/dust (`0.65–0.9`) against polished edges/smudges (`0.15–0.4`). |

---

### B. Normal Maps, Surface Depth & Projection

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Flat walls/rocks look overly smooth, but polygon budget is tight" | **Normal Maps** | Bake high-poly surface detail into tangent-space normal maps. Verify **DirectX (-Y) vs OpenGL (+Y)** green channel orientation (`Flip Green Channel` in UE5 if inverted). |
| "Stacking two normal maps flattens and washes out surface detail" | **Detail Normal Maps** & Normal Blending | Never linearly `lerp`/`mix` normals! Use **RNM (Reoriented Normal Mapping) → Whiteout** (add XY, multiply Z) → **UDN** (add XY, keep base Z) → **Simple** (add XY, Z=1). Layer a tiling `Detail Normal Map` for close-up micro-grain. |
| "Brick or cobblestone looks like a flat sticker from above" | **Height Maps** & `Bump Offset` | Author a Linear (`sRGB = False`) `Height Map`. Use `Bump Offset` for cheap shallow depth (note: breaks at grazing angles). |
| "Need true view-dependent 3D depth/grout on flat surfaces" | **Parallax Occlusion Mapping (POM)** | Keep raymarch steps at `Min 8–16 / Max 32–64` and `Height Ratio 0.05–0.1`. Enable `Pixel Depth Offset (PDO)` for clean mesh intersections; if self-shadowing artifacts appear, set `Cast Shadows = False` or add a shadow-pass switch. |
| "POM still shows a flat silhouette from the side; need real geometry relief" | **Displacement** | Apply vertex/geometry `Displacement` driven by a `Height Map` to break flat silhouettes. |
| "Displacement looks faceted and jagged due to low mesh density" | **Tessellation** | Enable GPU dynamic triangle subdivision (`Tessellation`); on UE5.4+, migrate from legacy hardware tessellation to Nanite Tessellation. |
| "Want film-grade stone/brick micro-relief without exploding memory" | **Micro-Displacement** | Use Nanite Tessellation/Displacement for pixel-scale geometric relief; **Weighted Normals are mandatory** so hard corners never split apart. |
| "Textures stretch badly across cliffs, rocks, or UV-less terrain" | **Triplanar Mapping** | Project across X, Y, Z world/local axes instead of UVs. Cut texture-fetch cost with **UE5.7 Single-Sample Dithered Triplanar** (`World` / `Local` / `Periodic` / `Pre-Skinned` spaces). |

---

### C. Layered Materials & Transitions

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Need rust, paint, and bare metal on one asset without unique textures per piece" | **Layered Materials** | Combine independent PBR layers (base metal, paint, rust) via Material Attributes and masks inside one master shader. |
| "Blending grass and mud produces a muddy, blurry gray strip" | **Material Blending** | Replace soft linear opacity blends with high-contrast masks or height-driven transitions. |
| "Want to hand-paint rust, moss, or wetness onto specific corners" | **Vertex Color Blending** | Paint R/G/B/A masks on subdivided meshes. On low-poly (e.g., 4-vertex) planes, switch to **UE5.5–5.7 Virtual Texture Mesh Painting**. |
| "Mud coats the tops of cobblestones instead of filling cracks first" | **Height-Based Blending** | Use `Height Lerp` / `Landscape Layer Blend (LB_HeightBlend)` with 3-point levels so lower layers fill crevices before covering peaks. |

---

### D. Special Surfaces & Shading Models

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Car paint, lacquered wood, or oiled metal looks like single-layer plastic" | **Clear Coat** | Add a low-roughness (`0.05–0.15`) secondary specular layer (`Clear Coat` shading model) over the base metallic/wood layer. |
| "Brushed metal, vinyl records, pans, or hair show circular highlights instead of stretched streaks" | **Anisotropy** | Enable `Anisotropy` paired with a tangent direction map to stretch specular highlights along brushed grooves/strands. |
| "Velvet, upholstery, or peach skin looks hard and plastic at glancing angles" | **Sheen** | Enable UE5 `Cloth` / Disney Principled `Sheen` for soft grazing-angle micro-fiber scattering. |
| "Soap bubbles, oil slicks, or beetle shells look flat-colored" | **Thin-Film Iridescence** | Apply optical path-difference ($2 n t \cos\theta$) thin-film interference shaders with noise-varied film thickness. |
| "Wax, marble, ears, or fruit look like opaque stone" | **Subsurface Scattering (SSS)** | Use UE5 `Subsurface` for high-quality transmission (**Note: `Opacity = 0` turns it ON**). For cheap/mobile skin, use `Pre-Integrated Skin` (**`Opacity = 0` = ON**). |
| "Character skin looks waxy or flat matte; need fast realistic skin" | **Screen-Space Subsurface Scattering** | Use UE5 `Subsurface Profile` (separable screen-space Gaussian, `<0.4 ms`). **Inverted Rule: `Opacity = 1` turns it ON!** |
| "Frosted glass, thin curtains, or lampshades block light completely" | **Translucency** | Use `Translucent` / `Subsurface`, or UE5 `Thin Translucent` for physically tinted dual-sided glass. |
| "Tree leaves turn pitch black when backlit by the sun" | **Two-Sided Foliage Shading** | Assign `Two-Sided Foliage` + a leaf transmission mask (keep trunks and branches opaque!). |
| "Glass bottles, ice, or water show backgrounds without optical bending" | **Transmission** | Use `Thin Translucent` / `Refraction` shaders with physical `IOR` (glass `~1.5`, water `1.333`). |

---

### E. Anti-Tiling, Optimization & Reuse

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Large walls/floors look blurry up close, but 4K base textures blow VRAM" | **Detail Textures** | Keep base textures lean and layer a small (`512px`) high-frequency tiling `Detail Texture` for close-up crispness. |
| "Hundreds of small unique props explode draw calls" | **Texture Atlases** | Pack non-tiling prop textures into shared Texture Atlases so props share a single material. |
| "Authoring unique textures for every modular wall, trim, and window takes too long" | **Trim Sheets** | Build horizontal/vertical tiling trim strips (UVs may extend beyond `0–1`). Maintain `512 px/m` consistency on architectural kits (`4m=2K`, `2m=1K`, `1m=512`). |
| "Visible grid seams appear across tiled floors" | **Tileable Textures** | Make texture edges seamless via offset + clone/procedural authoring. |
| "Distant terrain screams obvious checkerboard tiling" | **Texture Bombing / Anti-Tiling** | Apply `Texture Variation` / `Cell Bombing` and macro HSV/noise breakup. **Never use on structured patterns like brick or tile!** |
| "Vast desert/forest floors must show zero tiling from any angle" | **Stochastic Texturing** | Use hex-grid/triangle **Stochastic Sampling** to eliminate organic repetition completely. |
| "Walls and floors look too clean; need cracks, graffiti, and bullet holes" | **Decals** | Project decals onto geometry for localized variation and edge wear without duplicating meshes. |
| "Too many decals drop frame rate" | **Deferred Decals** | Use G-Buffer / `DBuffer` Deferred Decals (writes directly to buffers without re-rendering underlying meshes). |
| "Edge damage and rivets on modular kits look blurry as projected decals" | **Mesh Decals** | Float thin 3D alpha-masked strips directly over surfaces for razor-sharp edge wear and fasteners. |

---

### F. Weathering, Environmental Interaction & Procedural Authoring

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Metal and wood props look untouched and factory-fresh" | **Wear & Tear / Edge Wear** | Add chipped paint, scratches, and exposed metallic/low-roughness wear along outer edges. |
| "Exterior buildings show no signs of rain, sun, or wind exposure" | **Weathering** | Layer top-down rain streaks, sun-bleached albedo desaturation, and bottom-up dirt splashes. |
| "Corners and wall bases look artificially clean" | **Grime / Dirt Masks** | Accumulate grime and rust in crevices and bases using AO and vertical World-Z masks. |
| "Hand-painting edge wear and cavity dirt on every asset is too slow" | **Curvature Maps** | Drive edge wear from bright convexities and grime from dark concavities using baked or procedural `Curvature` maps. |
| "Rain makes floors uniformly shiny without believable puddles or darkening" | **Wetness / Rain Puddles** | Drive via `MPC_Weather` (`RainWetness`): darken porous BaseColor `×0.5–0.75` + slight saturation boost; drop Roughness to `0.05–0.4` (puddles `~0.07`); set water film `Specular ~0.3`. |
| "Snow strangely coats the undersides or vertical sides of objects" | **Snow Accumulation** | Mask strictly upward-facing surfaces via World-Space Normal `Z` (`VertexNormalWS.Z`) + noise breakup. |
| "Ancient forest stones and statues look freshly quarried" | **Moss / Age Layers** | Blend high-roughness `Moss` into upward/north-facing shaded surfaces and AO cavities. |
| "Need endless material variations without storing massive unique texture libraries" | **Procedural Materials** | Author parametric node-based procedural materials in Substance Designer or engine material graphs. |

---

## 2. Quick Calibration & Shading Model Table

| Parameter / Topic | Correct Value / Rule | Critical Warning |
|---|---|---|
| **sRGB / Linear Rule** | Albedo: `sRGB=True` · Normal/Roughness/Metallic/AO/Height/Mask: **`sRGB=False`** | Forgetting Linear breaks roughness and normal angles |
| **Normal Blending Order** | `RNM` → `Whiteout` → `UDN` → `Simple` | Never use plain linear `lerp()` / `mix()` |
| **POM Tuning** | `Min 8–16 / Max 32–64` steps, `Height Ratio 0.05–0.1` | If `PDO` causes self-shadowing, add a shadow-pass switch |
| **UE5 SSS Opacity Rule** | `Subsurface` & `Pre-Integrated Skin`: `0=ON` · **`Subsurface Profile`: `1=ON`** | Inverted! `<0.4 ms` best skin model is `Subsurface Profile` |
| **Wet Surfaces (`MPC_Weather`)** | Porous BaseColor `×0.5–0.75`, Roughness `0.05–0.4` (puddle `~0.07`), `Specular ~0.3` | Fill puddles on a separate delayed timeline |
| **Trim Sheet Standard** | `512 px/m` → `4m=2K`, `2m=1K`, `1m=512` (`scripts/texel_density_calc.py`) | Never use Stochastic/Cell Bombing on bricks/tiles |

---

## 3. Execution Checklist (Audit & Build)
1. **Color Space Verification:** Audit `Buffer Visualization` for physical BaseColor (`0.02–0.85` sRGB) and Roughness contrast; confirm all technical maps are Linear (`sRGB=False`).
2. **Normal Handedness & Blending:** Confirm DirectX (`-Y`) vs OpenGL (`+Y`) green channels and RNM blending on Detail Normals.
3. **Nanite Tessellation Safety:** Enforce **Weighted Normals** on hard architectural corners using Micro-Displacement/Tessellation.
