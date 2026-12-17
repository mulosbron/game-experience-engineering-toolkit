> **Owner Agent:** `performance-qa-auditor`
> **Usage:** 8-stage roadmap for Mode B (Ground-Up Performance Architecture, Budget Allocation & Continuous QA Setup) to establish production-grade performance discipline from Day 1.

# Ground-Up Performance Architecture & Continuous QA Blueprint (8 Stages)

---

## Stage 1 — Frame Budget & Hardware Contract
- Lock down per-platform (min-spec + recommended) **Frame Time (ms)** caps (`33.33 / 16.67 / 11.11 / 8.33 ms`), **`1% Low` floor**, **VRAM ceiling**, and **Draw Call / SetPass** limits in writing.
- Run `scripts/frame_budget_auditor.py` to allocate explicit `ms` and `MiB` quotas across all 5 peer agents (Lookdev, Environment, Character, VFX, Audio).
- **Acceptance Gate:** Every agent has a signed `ms` and `MiB` budget; combined allocation stays `<= 90%` of target frame time (`10%` safety margin).

## Stage 2 — Game-Type & Technology Selection
- Run `tools/performance-game-type-filter.md` to record which of the 11 technologies are `✅ MANDATORY`, `🟡 CONDITIONAL`, or `❌ SKIP` in the technical design doc.
- Lock the engine's render path (UE5 RDG DX12/Vulkan; Unity 6 URP Forward+ / HDRP + RenderGraph; Godot 4 Forward+ / Mobile / Compatibility).
- **Acceptance Gate:** Zero mismatched technologies; engine config files (`DefaultEngine.ini` / `URP Asset` / `project.godot`) locked cleanly.

## Stage 3 — Clean Profiling & Benchmark Harness
- Build a **fixed-camera worst-case stress map** (heavy combat + foliage + VFX + lighting) in Week 1.
- Automate **Standalone / Packaged Development Build** profiling captures (`VSync=0`, frame smoothing OFF, Insights/Profiler/RenderDoc markers enabled).
- **Acceptance Gate:** One command produces clean `Frame / Game / Draw / RHI / GPU (Busy-Wait-Idle)` and `1% Low` telemetry.

## Stage 4 — Draw Call Batching, Instancing & Culling Pipeline
- **UE5:** Enforce auto-instancing rules (no per-component Vertex Color painting, Master Material discipline, HLOD for modular kits).
- **Unity 6:** Standardize SRP Batcher ON, Dynamic Batching OFF, GPU Resident Drawer (`Forward+` + `Keep All`), and `Graphics.RenderMeshInstanced`; ban `renderer.material` and SRP-breaking `MaterialPropertyBlock`.
- **Godot 4:** Standardize `MultiMeshInstance3D` for repeated props/foliage and `OccluderInstance3D` + `visibility_range` for static architecture.
- **AAA / Custom:** Deploy Bindless + Two-Pass Hi-Z GPU-Driven Meshlet Culling or AZDO `MultiDrawIndirect` where geometry scale demands it.
- **Acceptance Gate:** Stress scene stays under platform Draw Call / SetPass caps with zero unexplained batch breaks in Frame Debugger.

## Stage 5 — PSO Precaching & Shader Stutter Defense
- Enable **PSO Precaching** + **Memory Buckets** on DX12/Vulkan targets (plus **Bundled PSO Cache** `.upipelinecache` + `.shk`, Godot Ubershaders, or Unity `GraphicsStateCollection` as applicable).
- Gate startup behind a Global Shader **Loading Screen** polling pending PSO counts.
- Cap Master Material **Static Switches** (e.g., `<= 4` switches per material) and add a `-clearPSODriverCache` cold-cache stutter test to CI/CD.
- **Acceptance Gate:** `0` shader/PSO hitches `> 33 ms` during a cold driver-cache playthrough.

## Stage 6 — Memory Streaming & Texture Budget Discipline
- Enforce **Power-of-Two (PoT)** import validation and the **Albedo `1×` / Normal `0.5×` / Roughness-Mask `0.25×`** rule in the asset import pipeline.
- Run `scripts/vram_streaming_drawcall_calc.py` to lock platform-specific `r.Streaming.PoolSize` / `streamingMipmapsMemoryBudget` caps (`LimitPoolSizeToVRAM=1`).
- Deploy Virtual Textures (RVT/SVT) for expansive open worlds; use chunk-scoped Arena/Bump Allocators in custom engines.
- **Acceptance Gate:** Stress scene maintains `Required Pool < 100%`, zero non-PoT world textures, and zero mip-drop blurriness.

## Stage 7 — Overdraw, VRS, Render Graph & Async Compute Tuning
- Audit `Quad Overdraw` and `Shader Complexity` to lock LOD distances, tight cutout foliage/particle meshes, back-to-front transparent sorting, and `Cast Shadows = OFF` on fill lights.
- Verify Render Graph **Transient Resource Aliasing** (Aliasing Barriers + `DiscardResource`, `50%+` RT VRAM reduction).
- Enable **VRS Tier 2** (`2×2 Only` / Intel VALAR) only when **shading-bound**, excluding **HUD** and **`discard` foliage** via Pass-Through Combiners.
- Enable Async Compute opt-in only on profiled complementary passes (e.g., Shadow + SSAO/BVH); verify isolated timings with `r.RDG.AsyncCompute 0`.
- **Acceptance Gate:** Transparent overdraw sits under platform cap; VRS delivers verified ms gains with zero visual artifacts.

## Stage 8 — Continuous QA Gate & 5-Agent Veto Loop
- Execute a full `0–100` rubric audit (`tools/performance-critique-rubric.md`) before every milestone (Pre-Alpha, Vertical Slice, Beta, Gold Master).
- Issue quantitative **VETO** notices to any peer agent (Lookdev, Environment, Character, VFX, Audio) breaching its quota and re-verify after remediation.
- **Acceptance Gate:** `>= 85 / 100` rubric score in stress scenes, zero red flags, formal `APPROVED (PASS)` sign-off.
