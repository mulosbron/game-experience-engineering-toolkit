# Environment & Tech Art Game-Type Filter Matrix

`agents/environment-tech-artist.md` runs every game's **Dimension (2D / 2.5D / 3D)**, **Camera / Genre**, and **Platform** profile through these matrices before making recommendations or running audits.

**Legend:**
- `✅ MANDATORY / CORE` — Directly defines environment quality for this profile; must be planned.
- `🟡 CONDITIONAL` — Include if art style, scene content, or budget supports it.
- `❌ DO NOT USE / SKIP` — Unnecessary, visually harmful, or wasteful for this profile.

---

## 1. Dimension Matrix (Environment & Tech Art)

| Technology / Category | 2D (Hollow Knight, Celeste, Stardew) | 2.5D (Inside, Ori, Octopath, Diablo) | 3D (AAA / Indie 3D) |
|---|---|---|---|
| **PBR (Metallic/Roughness) & GGX BRDF** | ❌ (Stylized 2D / optional 2D Normal) | 🟡 (✅ if 3D-lit scene) | ✅ |
| **Detail Normal, POM, Displacement, Tessellation** | ❌ | 🟡 (Close-up hero floors/walls only) | ✅ (POM or Nanite Tessellation per genre) |
| **Trim Sheets, Texture Atlases, Modular Kits** | ✅ (Tilemap & Sprite Atlas) | ✅ | ✅ |
| **Anti-Tiling / Stochastic Texturing** | ❌ | 🟡 (Wide organic floors) | ✅ (Organic surfaces only; ❌ on bricks) |
| **Deferred / DBuffer Decals & Mesh Decals** | ❌ (Use 2D overlay sprites) | 🟡 | ✅ |
| **Virtual Geometry (Nanite) & Weighted Normals** | ❌ | ❌ (Clean LODs suffice) | ✅ (PC/Current-Gen: Nanite; low-end: LOD0–3) |
| **Hi-Z Occlusion, Distance Culling, HLOD** | ❌ (2D viewport culling suffices) | 🟡 (Distance Culling + simple occlusion) | ✅ |
| **Mipmapping & Anisotropic Filtering (8×–16×)** | ❌ Pixel Art: OFF (Nearest) / 🟡 HD-2D | ✅ | ✅ |
| **Physical Sky Atmosphere & Rayleigh/Mie** | ❌ (Parallax sky layers) | 🟡 (Sky Dome / light aerial perspective) | ✅ (Exteriors) |
| **Exponential Height Fog & Volumetric/Froxel Fog** | ❌ (2D fog sprite/shader) | 🟡 (Height Fog / light haze) | ✅ (With `Fog Inscattering = BLACK` rule) |
| **Volumetric Clouds & Cloud Shadows** | ❌ | ❌ (Light Function / 2D cloud shadow) | 🟡 (Open world / exterior — Half-Res) |
| **FFT Ocean / Gerstner Waves / Single Layer Water** | ❌ (2D sine shader + reflection flip) | 🟡 (Simple Depth Fade + Flow Map) | ✅ (Ocean: FFT/Gerstner; River: Flow Map) |
| **Pivot Painter / WPO Wind & Grass Interaction** | ❌ (2D vertex sway shader) | 🟡 (Simple WPO wind) | ✅ (With `LOD1+` interaction switch) |
| **Octahedral Impostors & RVT Terrain Blending** | ❌ | ❌ | 🟡 (✅ in large open worlds / forests) |
| **World Partition, OFPA, Data Layers, PCG Biomes** | ❌ (Room / Tilemap chunking) | ❌ (Additive Scene / Level Instance) | ✅ (Open world; Level Instances for linear) |
| **Environmental Storytelling, Value Hierarchy, 70/20/10** | ✅ | ✅ | ✅ |

---

## 2. Camera & Genre Modifiers

| Camera / Genre | Priority Environment Focus | Avoid |
|---|---|---|
| **FPS (First-Person)** | High Texel Density (`512–1024 px/m` — `texel_density_calc.py`); `Detail Normal`, `POM` or `Nanite Tessellation`, `DBuffer/Mesh Decals`; `Bevel/Chamfer + Weighted Normals`; true `1:1` ergonomic scale and rich `Clutter/Props` | Blurry low-res close-up textures; razor-sharp 90° unbeveled corners; `Stochastic Texturing` on bricks/tiles |
| **TPS (Third-Person)** | Balanced Texel Density (`384–512 px/m`); **Ergonomic scale trick:** widen/deepen chairs & doors slightly while keeping seat height `1:1` (prevents "mini-me"); `Grass Interaction` (`MPC_PlayerPosition`) and interactive water (`BP_FluidSim01`); strong `Leading Lines`, `Landmarks`, and `60%/40% Rest Areas` | Tight realistic doors/corridors (snags camera); leaving WPO/grass interaction running at distance (`LOD1+` switch required) |
| **Top-Down / Isometric** | Efficient Texel Density (`128–256 px/m`); readable overhead **Value Hierarchy**, `Silhouette Readability`, and `Color Proportion Pyramid (70/20/10)`; `Macro Anti-Tiling`, `Height-Based Blending`, clean `Depth-Based Water` & `Flow Maps`; cheap Light Function `Cloud Shadows` | `Physical Sky Atmosphere` & `Volumetric Clouds` (sky isn't visible); costly micro `Detail Normal`, `POM`, or `Micro-Displacement`; heavy transparent canopy overdraw |
| **Platformer (2D / 2.5D / 3D)** | Crisp `Value Hierarchy` and `Color Scripting` separating playable platforms from background; parallax depth, clear `Silhouette Detail`, and `Leading Lines`; `Mipmaps = Off` + `Nearest` for 2D Pixel Art | Noisy backgrounds obscuring playable ledges; heavy 3D `Volumetric Fog` or `World Partition` in 2D/2.5D |
| **VR (Virtual Reality)** | Clean `LOD0–3`, **`Hi-Z Occlusion`**, tight `Distance Culling`, and `ISM`; crisp silhouettes, `Anisotropic Filtering (8×–16×)`, strict `1:1` real-world scale; lightweight `Sky Dome` and `Height Fog` | Heavy `Volumetric Fog`, `POM` (stereo depth mismatch), screen-space `God Rays`; high-overdraw foliage and inconsistent scale references |
| **Racing / Cockpit Sim** | `Mipmapping + Anisotropic 16×` to prevent high-speed road blur; strong `Aerial Perspective` and aggressive `HLOD` / `Streaming`; `Spline`-built roads/barriers/cables and `Wetness / Rain Puddles` (`MPC_Weather`) | Late `Texture Streaming` pop-in; shimmering thin foliage at speed (use Alpha-to-Coverage + Impostors) |

---

## 3. Platform & Performance Tier Filter

| Target Platform | Geometry & Culling | Atmosphere & Fog | Water & Foliage | World & Textures |
|---|---|---|---|---|
| **High-End PC (RTX 4070+ / RX 7800+)** | Nanite + ISM + Nanite Tessellation (Hero) + HZB | Physical Sky + Froxel Fog (`GridPixelSize 8`) + Volumetric Clouds | FFT Ocean (3+ cascades) + `BP_FluidSim01` + Pivot Painter + RVT | World Partition + OFPA + PCG Biomes + `512–1024 px/m` (BC7) |
| **Current-Gen Console (PS5 / XSX) — 60 FPS** | Nanite + ISM + HLOD + HZB (`~2 ms` saved) | Physical Sky + Froxel Fog (`GridPixelSize 12–16`) + Half-Res Clouds | `Single Layer Water` + 6-wave Gerstner + WPO (`LOD1+` switch) + RVT | World Partition + PLA + PCG + `512 px/m` + SVT |
| **Mid-Range PC / Steam Deck / Handheld** | Clean `LOD0–3` (or selective Nanite) + `Hi-Z Occlusion` (`4.7 ms` Switch gain!) | Sky Dome / lightweight Physical Sky + Exponential Height Fog | `Single Layer Water` + 4-wave Gerstner + `Instanced` grass (`Cast Shadows OFF`) | Additive Scenes / compact World Partition + `256–384 px/m` + Trim Sheets |
| **Mobile (iOS / Android) / Web** | **No Nanite** — `LOD0–3` + `ISM` + tight `Distance Culling` + `Texture Atlas` | `Sky Dome` + simple `Height Fog` (No Volumetric) | Simple Depth Fade + `Flow Map` + `Vertex Wind` (static grass/impostors) | Compact chunks + `128–256 px/m` (ASTC/ETC2) + aggressive mipmaps |
