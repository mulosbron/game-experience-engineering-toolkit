# Geometry & Detail

> **Owner Agent:** `agents/environment-tech-artist.md`  
> **Scope:** 27 concepts — Nanite Virtual Geometry, Meshlets, GPU-Driven/Indirect Draw, LOD/HLOD, ISM vs HISM, Octahedral Impostors, Bevel/Weighted Normals, Frustum/Occlusion/Hi-Z/Distance Culling, Streaming, Virtual Texturing, and Mipmapping.  
> **Game-Type Note:** Full scope in 3D. 2.5D emphasizes clean LODs, Distance Culling, and Instancing. Skip Nanite/HLOD/Hi-Z in 2D/Pixel Art, and **disable Mipmaps (`Nearest`) in Pixel Art**.

---

## 1. Diagnosis & Intervention Matrix (Symptom → Technical Concept → Agent Intervention)

### A. Virtual Geometry, GPU-Driven Pipeline & Meshlets

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Imported multi-million-poly scans/film assets, but authoring manual LODs takes too long" | **Virtual Geometry (Nanite-style)** | UE5 Nanite (Karis SIGGRAPH 2021): Cluster-DAG (`128` tris/cluster), staggered seam pinning (crack-free), screen-pixel error threshold (`parent > 1px && own <= 1px`). **Warning:** Keep glass/translucent surfaces out of Nanite! |
| "Small triangles are expensive to rasterize, or huge meshes render even when off-screen" | **Meshlets / Cluster Culling** | Partition meshes into small triangle clusters so only visible clusters rasterize. Nanite routes `< 32 px` edges to its **Software Rasterizer** (`~3×` faster) and larger triangles to Hardware Rasterization. |
| "CPU render thread is draw-call bound while the GPU sits idle" | **GPU-Driven Rendering** | Move visibility culling and LOD selection into GPU compute shaders (`Visibility Buffer` 64-bit atomic: 30-bit depth, 27-bit clusterID, 7-bit triID; analytic derivatives ~2% cost, custom HLSL falls back to numeric quad derivatives). |
| "Thousands of individual draw commands choke the CPU" | **Indirect Draw** | Execute batches directly from GPU-populated argument buffers (`DrawIndexedInstancedIndirect`). |

---

### B. LOD, HLOD, Instancing & Impostors

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Distant assets render full close-up triangle counts" | **Level of Detail (LOD)** | Build screen-size LOD chains (`LOD0 → LOD3`) for all Non-Nanite assets. |
| "Distant towns/cities explode draw calls with hundreds of separate buildings" | **HLOD (Hierarchical LOD)** | Configure World Partition HLOD layers: **`Instancing`** for trees/rocks, **`Merged` / `Simplified` / `Approximate (voxel)`** for distant buildings; **disable HLOD collision**. |
| "Hundreds of identical tables, poles, or rocks spike draw calls" | **Instancing** | Group identical static meshes into `ISM` (`Instanced Static Mesh`). Drive color/wear variation via **`Per-Instance Custom Data`** instead of unique materials! |
| "Thousands of legacy/Non-Nanite trees get stuck on one distant LOD" | **Hierarchical Instanced Meshes** | **Rule:** On UE5.4+ Nanite projects, prefer **`ISM + Nanite`** (per-instance LOD/culling is fast). Reserve `HISM` for legacy Non-Nanite distant foliage or low-end hardware. |
| "Distant mountain props are too heavy in 3D, but deleting them leaves bare slopes" | **Impostors** | Replace ultra-distant 3D props with multi-angle 2D `Impostor` cards. |
| "2D distant tree cards visibly look flat as the camera orbits" | **Octahedral Impostors** | Use full-hemisphere captured 2D image atlases (`2` triangles) for smooth view-angle interpolation. |
| "Need ultra-cheap vertical quads for distant effects or simple sprites" | **Billboards** | Use camera-facing 2D quads (axis-lock vertical tree cards). |
| "Need to decimate a heavy scan/kitbash model without ruining its silhouette" | **Mesh Simplification** | Run Quadric Error Metric (QEM) simplification preserving silhouette edges and UV seams. |

---

### C. Topology, Edge Catchlights & Modular Production

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Razor-sharp 90° metal/concrete corners look CG with zero edge highlights" | **Bevel / Chamfer Edges** | Add small chamfers/bevels to 90° edges to catch realistic specular highlights. |
| "Adding bevels on mid-poly architecture causes shading gradient warps" | **Weighted Normals** | Use single smoothing groups + `Weighted Normals` for clean mid-poly shading without high-poly bakes. **Mandatory for UE5 Nanite Tessellation to prevent corner tearing!** |
| "Curved surfaces look faceted, or sharp mechanical edges look pillowy" | **Smoothing Groups** | Assign smooth shading across organic curves and hard normal splits across mechanical angles (`> 45–60°` or UV seams). |
| "Models waste polygons on flat interiors while outer edges look blocky" | **Silhouette Detail** | Spend triangle budgets on outer silhouettes (roof eaves, railings, curves) rather than flat interior faces. |
| "Modeling complex sci-fi/industrial structures from scratch is too slow" | **Kitbashing** | Build reusable libraries of pipes, panels, vents, and fasteners for rapid variation. |
| "Modular rooms, walls, and roofs misalign and leak light" | **Modular Assets** | Snap strictly to metric grids (`4m/2m/1m`, `512 px/m`), anchor pivots to corners/bases, and validate every piece in an **Asset Zoo** map. |

---

### D. Culling & Streaming / Texture Memory

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Objects behind the camera still add draw overhead" | **Frustum Culling** | Keep view-frustum culling enabled and ensure mesh bounding boxes/spheres are not artificially inflated. |
| "Interior props behind solid walls still burn GPU time" | **Occlusion Culling** | Enable hardware or software occlusion culling and mark thick solid walls as watertight occluders. |
| "Occlusion queries stall CPU readbacks and cause FPS jitter" | **Hi-Z Occlusion** | Use 2-pass **HZB (Hierarchical Z-Buffer) Occlusion Culling** (test against previous-frame depth, re-test culled objects against new depth). Reference ROI: **`0.03 ms`** cost saves `4.7 ms` on Switch, `~2 ms` on PS5, `~1.8 ms` on PC. |
| "Tiny rocks, trash, and weeds render from kilometers away" | **Distance Culling** | Set strict draw-distance caps on small props. **UE5 Warning:** `Cull Distance Volume` affects **`Static` mobility meshes only** (never culls `Stationary`/`Movable`/`Physics`). Distance is measured from the nearest bound point. |
| "Huge maps overflow RAM or hitch during loading" | **Streaming** | Partition maps into spatial grid cells loaded/unloaded asynchronously as the player moves (see `references/world-building.md` + `scripts/landscape_streaming_calc.py`). |
| "Ultra-high-resolution textures fill VRAM completely" | **Virtual Texturing** | Stream only visible texture tiles into VRAM (**SVT / DirectStorage / Sampler Feedback**). |
| "Multi-layer terrain, roads, and decals run overly heavy pixel shaders every frame" | **Runtime Virtual Texturing** | Cache static terrain layers and roads at runtime (observe constraints in `references/foliage-and-nature.md`). |
| "Distant patterned floors shimmer and alias in motion" | **Mipmapping** | Generate mipmaps on all 3D/tiling textures (`+33.3%` memory: $1 + 1/4 + 1/16 = 4/3$, boosts cache hits and kills shimmering). Fix grazing-angle blur with **Trilinear + Anisotropic Filtering (`8×–16×`)**. |
| "Textures turn muddy/blurry when turning rapidly or teleporting" | **Texture Streaming** | Tune the Texture Streaming Pool within VRAM limits; reserve `Never Stream` strictly for critical hero assets. |

---

## 2. Quick Geometry, Culling & Memory Reference Table

| System | Reference Value / Rule | Performance / Quality Note |
|---|---|---|
| **Nanite Cluster-DAG** | `128` tris/cluster, `parent > 1px && own <= 1px`, `< 32 px` SW Raster (`3×` faster) | Exclude glass/translucent surfaces from Nanite |
| **Hi-Z Occlusion (2-Pass HZB)** | `~0.03 ms` cost | Saves `4.7 ms` Switch, `~2 ms` PS5, `~1.8 ms` PC |
| **ISM vs HISM (UE5.4+)** | **`ISM + Nanite`** · `HISM` for legacy Non-Nanite distant foliage | Use `Per-Instance Custom Data` for variation |
| **Cull Distance Volume (UE5)** | **`Static` mobility** meshes only | Ignores `Movable`/`Stationary`/`Physics` |
| **Mipmapping & Aniso** | `+33.3%` memory ($1 + 1/4 + 1/16 = 4/3$) + `Trilinear + Anisotropic 8×–16×` | Eliminates distant shimmer, improves cache hits |

---

## 3. Execution Checklist (Audit & Build)
1. **Nanite & Glass Separation:** Verify in `Nanite Overview` that glass/translucent meshes are Non-Nanite and tessellated meshes carry Weighted Normals.
2. **Draw Call & Instancing:** Group repeated props/kits into `ISM` / `Packed Level Actors (PLA)`; disable `HLOD` collision.
3. **Culling Health:** Verify solid walls actually occlude interiors via `stat initviews` (UE5) or Occlusion Debug (Unity/Godot).
