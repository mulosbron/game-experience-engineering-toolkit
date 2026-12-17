> **Owner Agent:** `performance-qa-auditor`
> **Scope:** Frame Budget, GPU Profiling, Draw Call Batching, Async Compute, Shader Caching, PSO Precaching, Variable Rate Shading, Overdraw Reduction, Memory Streaming, Bindless Rendering, Render Graph (11/11 concepts)
> **Game-Type Note:** Before applying any intervention below, verify the game's dimension (2D/2.5D/3D), camera/genre, and platform filter in `tools/performance-game-type-filter.md`.

# Performance, Profiling & QA Reference Guide

---

## 1. Diagnosis & Intervention Matrix (Symptom → Technical Concept → Agent Intervention)

### A. Frame Budget & GPU Profiling (Bottleneck Isolation)

| Symptom / Problem | Technical Concept | Agent Intervention & Verification |
|---|---|---|
| FPS drops without a clear culprit; CPU and GPU times are naively summed for budget math | **Frame Budget** | Switch from FPS to millisecond (`ms`) budgets (`30 FPS = 33.33 ms`, `60 FPS = 16.67 ms`, `90 FPS VR = 11.11 ms`, `120 FPS = 8.33 ms`). Use `stat unit` (`Frame`, `Game`, `Draw`, `GPU`) to isolate the **slowest parallel thread**; never sum thread times. Profile exclusively in **Standalone / Packaged** builds with `VSync=0`. |
| `stat GPU`, `profileGPU`, and Insights disagree, or multi-queue GPU timings (Graphics + Async Compute) are misread | **GPU Profiling** | Use the UE5.6+ **RHI Breadcrumbs** unified GPU profiler: read the **Busy / Wait / Idle** columns in `stat GPU`. High **Idle** = GPU starved by CPU (CPU-bound); high **Wait** = cross-queue fence stall. Total frame GPU time is the **union of Busy times** across queues (which drives Dynamic Resolution), never their sum. |
| A GPU pass is slow, but profiler duration alone doesn't explain why (state, shader, blend, overdraw) | **GPU Profiling** | Capture a single frame in **RenderDoc** (DX12/Vulkan/OpenGL; Xcode Metal Debugger on macOS). Inspect **Event Browser** (debug markers), **Pipeline State** (VS In/Out, blend/depth/stencil, live shader editing), and **Texture Viewer** (Overdraw overlay, Pixel History, Mipmaps) to find root cause. |
| Game Thread or Render/RHI Thread spikes (`Game > GPU` or `Draw > GPU`); debug draws or Ticks stall the frame | **Frame Budget** | Audit `stat game` and `dumpticks` to eliminate heavy Blueprint `Tick`, `GetAllActorsOfClass` on tick, and unpooled runtime `SpawnActor`. Replace `DrawDebugPoint/Line` (`FBatchedElements`, can hit `110 ms`) with `InstancedStaticMeshComponent`. In UE5.5+, remove `FRHICommandListImmediate` calls to prevent single-threaded **RHI Parallel Translate** bubbles. |
| GPU crash (TDR / Device Lost) occurs without identifying the faulting pass | **GPU Profiling** | Launch with `-gpucrashdebugging -gpubreadcrumbs` (`r.GPUCrashDebugging 1`, `r.GPUCrashDebugging.Breadcrumbs 1`) to isolate the exact faulting RHI Breadcrumb pass from crash logs. |

### B. Draw Call Batching & Instancing

| Symptom / Problem | Technical Concept | Agent Intervention & Verification |
|---|---|---|
| Unity URP SetPass / Draw Call counts hit thousands and choke the CPU Render Thread | **Draw Call Batching** | Keep **SRP Batcher = ON** (2,000 uniquely shaded cubes dropped `>4,000 SetPass → 49`). Keep **Dynamic Batching = OFF** in URP (CPU overhead outweighs gain). Inspect **Frame Debugger** for exact batch-break reasons (e.g., Emission enabled on half of props = different shader keywords). Use `sharedMaterial` instead of `renderer.material`; avoid `MaterialPropertyBlock` (breaks SRP Batcher). |
| Thousands of identical objects (trees, grass, projectiles, debris) draw individually, or Static Batching bloats VRAM | **Draw Call Batching** | **Never** use Static Batching on repeated foliage/props (duplicates mesh memory). In Unity, use `Graphics.RenderMeshInstanced` (up to 1,023 instances/batch; `8,000 draws → 30`) or Unity 6 **GPU Resident Drawer** (`Instanced Drawing` + `Forward+`). Pack 2D sprites into a **Sprite Atlas**. |
| Modular kits in UE5 are needlessly hand-merged, or auto-instancing silently breaks | **Draw Call Batching** | UE5's **Mesh Drawing Pipeline** (`FMeshDrawCommand`) already **auto-instances** identical static meshes (manual merging often yields zero gain). Remove auto-instancing breakers: **per-component vertex color painting**, unique lightmaps, and unique material instances. Use non-destructive **HLOD** for distant modular kits. |
| Custom OpenGL/Vulkan/DX12 renderer suffers extreme driver CPU overhead | **Draw Call Batching** | Adopt **AZDO (Approaching Zero Driver Overhead)**: `glMultiDrawElementsIndirect` / `vkCmdDrawIndexedIndirect` + `GL_DRAW_INDIRECT_BUFFER` SSBO + per-object transform SSBO indexed by `gl_DrawID`. |

### C. Shader Caching & PSO Precaching (Zero-Stutter Pipeline)

| Symptom / Problem | Technical Concept | Agent Intervention & Verification |
|---|---|---|
| First appearance of a new effect, enemy, or area triggers a `100–200+ ms` (6–12 frame) hitch | **PSO Precaching** | Synchronous DX12/Vulkan PSO compilation (shader bytecode + blend/rasterizer/depth/RT state) is stalling the main thread. Keep **PSO Precaching** ON (default in UE5.3+, improved in 5.5), gate initial startup behind a Global Shader **loading screen** (polling pending PSO count), and test every build cold via **`-clearPSODriverCache`**. |
| Pre-UE5.3 projects or complex materials still stutter on first run despite background precaching | **Shader Caching** | Set up a **Bundled PSO Cache** (`.upipelinecache` + `.shk`): enable `bNeedsShaderStableKeys=True`, `bShareMaterialShaderCode=True`, `r.ShaderPipelineCache.Enabled=1`. Record with `-logpso`, expand via `ShaderPipelineCacheTools expand`, and drive `Precompile / Fast / Background / Paused` states. |
| Shader compile time and PSO RAM footprint (e.g., `900 MB`–GBs in Fortnite) spiral out of control | **Shader Caching** / **PSO Precaching** | Aggressively prune **Static Switches** ($N$ switches = $2^N$ permutations); prefer runtime parameters where register occupancy allows, and enforce Master Material + Material Instance discipline. Configure **Memory Buckets** CVars so driver-cached PSOs are evicted from RAM. Verify Vulkan **GPL** / Steam Deck **Fossilize** compatibility. |

### D. Variable Rate Shading (VRS) & Overdraw Reduction

| Symptom / Problem | Technical Concept | Agent Intervention & Verification |
|---|---|---|
| Pixel-shader-heavy (shading-bound) scenes need GPU headroom without dropping display resolution | **Variable Rate Shading** | Enable **VRS Tier 1** (per-draw/material) or **Tier 2** (image-based `8×8` / `16×16` tiles) to shade homogeneous, dark, blurred, or fast-moving areas at `2×2`, `2×1`, or `1×2`. Using **Intel VALAR** (Weber-Fechner MSE vs JND: `T=0.31` Standard / `0.50` Aggressive, `K=2.13`, `E=0.05`) delivers `+10–16%` FPS; lock to `2×2 Only` if `4×4` causes aliasing. |
| Enabling VRS blurs the HUD or introduces black-pixel corruption on alpha-tested foliage | **Variable Rate Shading** | Always exclude **HUD/UI** passes from VRS. Exclude `discard`-based alpha-tested foliage via a **Pass-Through / Pass-Through VRS Combiner**. Confirm the pass is truly shading-bound (not bandwidth-bound) and properly LOD'd. |
| Distant or dense geometry runs unexpectedly slow in pixel shading and shimmers temporally | **Overdraw Reduction** | GPUs shade in **2×2 pixel quads**; sub-pixel triangles waste up to **75% of GPU pixel-shader power**. Inspect UE `Quad Overdraw` (light green = 75% wasted) and enforce aggressive LODs (or Nanite for heavy static geometry). |
| Transparent particles, glass, and foliage push GPU time to `10 ms`; `Shader Complexity` glows white/magenta | **Overdraw Reduction** | Inspect RenderDoc Overdraw / Pixel History. Fix **back-to-front sorting**, disable transparent depth writes, and simplify custom blends (real case: `10 ms → 4 ms`). Trim empty transparent pixels on foliage/particle cards using **tight cutout meshes**. |
| Dozens of dynamic lights overflow the VSM/CSM shadow pool and double frame time | **Overdraw Reduction** | Audit light overlap in `Shader Complexity` and VSM/Shadow debug views. Set `Cast Shadows = OFF` on fill lights (real UE5 case: disabling shadows on 60 movable fill lights cut frame time `37.5 ms → 21 ms`). |

### E. Memory Streaming (VRAM & Mipmap Management)

| Symptom / Problem | Technical Concept | Agent Intervention & Verification |
|---|---|---|
| `Texture Streaming Pool Over X MiB` warning appears and textures blur (mip drops) | **Memory Streaming** | **Never** blindly raise `r.Streaming.PoolSize` past target GPU VRAM (causes OOM crashes). Audit via `stat streaming` (`Required Pool < 100%`), `Texture Stats`, and `Required Texture Resolution`; cap oversized assets via **Property Matrix**. |
| Certain textures refuse to stream, lack mipmaps, and bloat VRAM | **Memory Streaming** | Enforce **Power-of-Two (PoT)** dimensions (`512, 1024, 2048, 4096`) on all streamed world textures (non-PoT disables mipmaps and streaming). Apply **Albedo = 1× (Full), Normal = 0.5× (Half), Roughness/ORM/Mask = 0.25× (Quarter)**. |
| Massive open worlds exhaust traditional texture pools, or custom renderers suffer heap fragmentation | **Memory Streaming** | Adopt **Virtual Textures (RVT/SVT)** for expansive terrains and dense environments. In custom DX12/Vulkan engines, replace general heap allocators with level/chunk-scoped **Arena / Bump Allocators**. |

### F. Async Compute, Bindless Rendering & Render Graph

| Symptom / Problem | Technical Concept | Agent Intervention & Verification |
|---|---|---|
| Render Target VRAM hits `1 GB` at 4K, or manual pass barriers cause visual corruption | **Render Graph** | Use a 3-phase **Render Graph / FrameGraph** (**Setup → Compile [dead-pass culling, lifetime analysis, memory aliasing, auto-barriers] → Execute**) such as UE5 RDG or Unity RenderGraph. **Transient Resource Aliasing** cuts RT VRAM by `50%+` (Frostbite BF4: `147 MB → 76–80 MB` @ 720p, `1 GB → 472 MB` @ 4K). Protect aliased resources with **Aliasing Barriers** + `DiscardResource`. |
| GPU Compute units sit idle during heavy Graphics rasterization passes | **Async Compute** | Enable opt-in per pass only for complementary workloads: e.g., **SSAO + Blur** or **RT BVH Build** (Alan Wake 2) overlapping Shadow Map rasterization. Monitor transient VRAM lifetime expansion, and disable via `r.RDG.AsyncCompute 0` when profiling a single pass. |
| High material/mesh counts choke descriptor binding on CPU, or hundreds of millions of triangles stall culling | **Bindless Rendering** | Bind large descriptor arrays/heaps once per frame and index via integer IDs (`NonUniformResourceIndex`; use `WaveReadLaneFirst` when uniform to avoid AMD wave-read loops). Combine with **Vertex Pulling**, **Bindless G-Buffer**, and **Two-Pass Hi-Z GPU-Driven Meshlet Culling** (Alan Wake 2: `200M → 10.6M` tris; Frustum `-31.8 ms`, Hi-Z `-2.2 ms`, small-primitive cull `-0.8 / -1.67 ms`). |

---

## 2. Quick Calibration & Budget Tables

| Target FPS | Total Frame Budget | Recommended CPU (Game + Render) Cap | Recommended GPU Cap | 1% Low Acceptance Floor | Safe Transparent Overdraw Cap |
|---|---|---|---|---|---|
| **30 FPS** (Quality Mode) | `33.33 ms` | `<= 28.0 ms` | `<= 30.0 ms` | `>= 27 FPS (37.0 ms)` | `<= 4.5 ms` |
| **60 FPS** (Standard Target) | `16.67 ms` | `<= 14.0 ms` | `<= 15.0 ms` | `>= 55 FPS (18.2 ms)` | `<= 2.5 ms` |
| **90 FPS** (VR Comfort) | `11.11 ms` | `<= 9.2 ms` | `<= 9.8 ms` | `>= 88 FPS (11.4 ms)` | `<= 1.5 ms` |
| **120 FPS** (Competitive / Perf) | `8.33 ms` | `<= 7.0 ms` | `<= 7.5 ms` | `>= 110 FPS (9.1 ms)` | `<= 1.0 ms` |

### Platform VRAM & Draw Call Starting Ceilings

| Platform Tier | Texture Streaming Pool Ceiling | Render Target + Transient Budget | Target Draw Calls / SetPass (Per Frame) | PSO / Shader Stutter Tolerance |
|---|---|---|---|---|
| **High-End PC (12–24 GB VRAM)** | `3000–6000 MiB` | `<= 1000 MiB` (Aliased) | `<= 3500` Draw / `<= 800` SetPass | `0` synchronous hitches (PSO Precaching ON) |
| **PS5 / Xbox Series X (16 GB Unified)** | `2500–4000 MiB` | `<= 600 MiB` | `<= 2500` Draw / `<= 600` SetPass | `0` (Fixed hardware precompiled) |
| **Mid-Range PC / Steam Deck / Series S** | `1000–2000 MiB` | `<= 400 MiB` | `<= 1500` Draw / `<= 350` SetPass | `0` (Fossilize / PSO Precaching ON) |
| **Mobile (iOS / Android)** | `300–700 MiB` | `<= 150 MiB` | `<= 300` Draw / `<= 120` SetPass | `0` (Warmup / Precompiled) |

---

## 3. Execution Checklist (Audit & Build)

- [ ] **Measurement Hygiene:** All profiling captured in a **Standalone / Packaged Development** build with `VSync=0` and frame-rate smoothing disabled.
- [ ] **Bottleneck Isolation:** `Game`, `Draw/Render`, `RHI`, and `GPU` (`Busy / Wait / Idle`) separated; slowest parallel thread targeted first.
- [ ] **RenderDoc / Frame Debugger Verification:** Top 3 heaviest passes inspected for GPU state, overdraw depth, and batch-break causes (shader keywords, material clones, vertex color).
- [ ] **PSO & Shader Stutter Gate:** Cold cache test (`-clearPSODriverCache`) passed; Global Shader loading screen and Static Switch permutation limits verified.
- [ ] **VRAM & Mipmap Discipline:** `Required Pool < 100%`; all world textures are Power-of-Two; Albedo `1×` / Normal `0.5×` / Roughness `0.25×` enforced.
- [ ] **Overdraw & VRS Safety:** `Quad Overdraw` and `Shader Complexity` clean; if VRS is enabled, HUD and `discard` foliage are excluded via Pass-Through Combiner.
- [ ] **Render Graph & Async Compute:** Transient Resource Aliasing active (Aliasing Barrier + `DiscardResource` verified); Async Compute enabled only on profiled complementary passes.
- [ ] **Cross-Agent Veto Sign-Off:** Combined `ms` and `MiB` across all 5 peer agents (Lookdev, Environment, Character, VFX, Audio) sit within target platform budgets.
