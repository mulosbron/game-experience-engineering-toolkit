> **Owner Agent:** `performance-qa-auditor`
> **Usage:** Used in Mode A (Existing Game / Scene Performance Audit & Veto) to score builds from `0–100`, prioritize the top 3 highest-impact fixes, and document the formal **APPROVED / CONDITIONAL / VETO** verdict.

# Performance & QA Critique Rubric (10 Criteria × 10 Points = 100)

| # | Criterion | 0–3 Critical Defect (Veto Candidate) | 4–6 Mediocre / Imbalanced | 7–10 Production Quality | Related Reference |
|---|---|---|---|---|---|
| 1 | **Measurement Hygiene & Frame Budget** | Decisions based on in-Editor FPS; frame-time (`ms`) budget consistently exceeded or `1% Low` drops `> 20%` below target. | Standalone build used, but VSync/smoothing left enabled or only average FPS tracked; unstable `1% Low`. | Packaged build, `VSync=0`, fixed benchmark cameras; `Frame/Game/Draw/GPU` and `1% Low` cleanly inside target budget. | `performance-and-qa.md` §1A, §2 |
| 2 | **Bottleneck Isolation & GPU Profiling Depth** | Unclear whether CPU-bound or GPU-bound; no `stat GPU` Busy/Wait/Idle split or RenderDoc capture performed. | Basic `stat unit` / Profiler checked, but heaviest passes lack root-cause inspection (state, blend, fence wait) in RenderDoc/Insights. | `stat GPU` (Busy/Wait/Idle), `profileGPU` (isolated with Async Compute off), Insights fence analysis, and RenderDoc Pixel History verified. | `performance-and-qa.md` §1A |
| 3 | **Game Thread & RHI / Render Thread Health** | Heavy Blueprint `Tick`, `GetAllActorsOfClass`, unpooled `SpawnActor`, per-frame `GC.Alloc`, or `DrawDebug` (`FBatchedElements`) stalls frames. | Core systems optimized, but combat/streaming triggers CPU or RHI Parallel Translate bubbles. | Clean Game Thread (`0 B` Unity Update `GC.Alloc`, pooled spawns, clean `dumpticks`), parallel RHI translate active, CPU well under cap. | `performance-and-qa.md` §1A, Engine Profiles |
| 4 | **Draw Call Batching & Instancing Discipline** | SRP Batcher off or broken via `MaterialPropertyBlock`/`renderer.material`; identical trees/props drawn individually or Static Batching bloats VRAM. | Basic batching active, but shader keyword splits (e.g., Emission) or per-component Vertex Color silently break auto-instancing. | Clean Frame Debugger / Mesh Draw Commands; SRP Batcher / GPU Resident Drawer / `MultiMesh` / HLOD properly applied within platform draw caps. | `performance-and-qa.md` §1B |
| 5 | **PSO Precaching & Shader Caching (Zero-Stutter)** | DX12/Vulkan PC hits `100–200+ ms` synchronous PSO hitches on new effects/areas; no cold cache test (`-clearPSODriverCache`) executed. | PSO Precaching enabled, but no Global Shader loading screen or unchecked Static Switch ($2^N$) explosions inflate compile time and RAM. | `0` gameplay hitches on cold cache test; PSO Precaching + Memory Buckets (or Bundled `.upipelinecache` / Ubershader) + strict Static Switch cap. | `performance-and-qa.md` §1C |
| 6 | **Overdraw & 2×2 Quad Overdraw Control** | `Quad Overdraw` bright green/red (un-LOD'd sub-pixel triangles); transparent VFX/foliage overdraw `> 4 ms`; 20+ overlapping shadow lights. | Coarse LODs present, but transparent sorting/depth write is wrong or foliage cards carry huge empty alpha regions (no cutout). | Clean `Quad Overdraw` and `Shader Complexity`; tight cutout meshes, proper back-to-front sorting, `Cast Shadows = OFF` on fill lights. | `performance-and-qa.md` §1D |
| 7 | **Memory Streaming & VRAM / Mipmap Management** | `Texture Streaming Pool Over X MiB` warning; pool blindly raised past GPU VRAM; non-PoT or 4K Roughness maps overflow VRAM. | Pool does not overflow, but `Required Texture Resolution` shows red; Normal and Roughness maps sit at wasteful full resolution. | `Required Pool < 100%`, all world textures PoT, Albedo `1×` / Normal `0.5×` / Roughness `0.25×` enforced; Virtual Textures / Arena Allocator where needed. | `performance-and-qa.md` §1E |
| 8 | **Variable Rate Shading (VRS) Safety** | VRS blurs HUD/UI, causes black-pixel corruption on alpha-tested foliage, or runs pointlessly on a bandwidth-bound scene. | VRS enabled, but `4×4` aliasing remains or default settings were never profiled for real ms gains. | Active only on shading-bound scenes (off for unsuitable genres); HUD and `discard` foliage protected via Pass-Through Combiner; `2×2` / VALAR verified. | `performance-and-qa.md` §1D |
| 9 | **Render Graph, Transient Aliasing & Async Compute** | Unaliased Render Target VRAM bloats (`> 1 GB`), missing manual barriers corrupt output, or Async Compute blindly enabled everywhere inflating VRAM/fences. | Engine Render Graph active, but custom passes remain on legacy paths or Async Compute was never benchmarked against `r.RDG.AsyncCompute 0`. | Full Render Graph + Transient Resource Aliasing (`50%+` RT VRAM savings, Aliasing Barrier + `DiscardResource`), Async Compute opt-in only on profiled complementary passes. | `performance-and-qa.md` §1F |
| 10 | **Bindless / GPU-Driven Scaling & Cross-Agent Alignment** | Millions of triangles choke CPU culling, or one of the 5 peer agents (Lighting, Env, Char, VFX, Audio) blows its quota and breaks total budget. | Per-agent budgets exist on paper, but worst-case stress scenes (combat + open vista) breach total frame time. | Where applicable, GPU-driven culling / Bindless is clean (`WaveReadLaneFirst` discipline); combined `ms` and `MiB` across all 5 peer agents pass stress tests. | `performance-and-qa.md` §1F, Agent §4 |

---

## Standard Audit Output Template

```markdown
### Performance & QA Audit Report — [Game / Scene Name]
- **Profile:** [Dimension / Genre] | [Engine] | [Platform] | **Target:** [60 FPS = 16.67 ms]
- **Capture Hygiene:** [Packaged Build / VSync=0 / Cold PSO Cache Test Status]
- **Primary Bottleneck:** [Game Thread / Render Thread / RHI / GPU (Busy-Wait-Idle)]
- **Total Score:** **XX / 100**
- **Final Veto Verdict:** `APPROVED (PASS)` / `CONDITIONAL (WARN)` / `VETO (BLOCK)`

#### Criterion Scores
1. Measurement Hygiene & Frame Budget: X/10
2. Bottleneck Isolation & GPU Profiling: X/10
3. Game Thread & RHI Health: X/10
4. Draw Call Batching & Instancing: X/10
5. PSO Precaching & Shader Caching: X/10
6. Overdraw & Quad Overdraw: X/10
7. Memory Streaming & VRAM: X/10
8. Variable Rate Shading Safety: X/10
9. Render Graph & Async Compute: X/10
10. Bindless & Cross-Agent Alignment: X/10

#### Top 3 Highest-Impact Fixes (Prioritized)
1. **[Fix 1 — Target Agent]:** Root cause + Verification tool + Exact setting/CVar → **Expected Gain:** `-X.X ms` / `-XXX MiB`
2. **[Fix 2 — Target Agent]:** Root cause + Verification tool + Exact setting/CVar → **Expected Gain:** `-X.X ms` / `-XXX MiB`
3. **[Fix 3 — Target Agent]:** Root cause + Verification tool + Exact setting/CVar → **Expected Gain:** `-X.X ms` / `-XXX MiB`
```

---

## Instant Red Flags (Catch & Veto Immediately)

- 🚩 **Sign-off requested using in-Editor FPS screenshots** → Reject capture; require Packaged build + `VSync=0`.
- 🚩 **Single-frame hitch `> 50 ms` during cold PSO cache run (`-clearPSODriverCache`)** → Automatic VETO.
- 🚩 **`r.Streaming.PoolSize` raised above `50%+` of target GPU VRAM** → OOM crash risk; automatic VETO.
- 🚩 **Non-Power-of-Two (e.g., `1920×1080`, `1500×1500`) 3D world textures** → Breaks mipmaps/streaming; VETO.
- 🚩 **Unity URP SRP Batcher disabled or `GC.Alloc > 0 B` inside `Update()`** → VETO.
- 🚩 **`> 4` overlapping movable shadow-casting fill lights in the same volume** → VSM/CSM overflow; VETO Lookdev agent.
- 🚩 **VRS applied to HUD/UI or `discard` alpha-tested foliage** → Visual corruption; VETO.
- 🚩 **Transparent VFX/particle pass exceeding `> 2.5 ms` at 60 FPS target** → VETO VFX agent.
