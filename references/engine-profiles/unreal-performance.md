> **Engine Profile:** Unreal Engine 5.3 – 5.6+ (DX12 / Vulkan / Metal, RDG)
> **Owner Agent:** `performance-qa-auditor`

# Unreal Engine 5 — Performance, Profiling & QA Profile

---

## 1. Project & Renderer Settings (`DefaultEngine.ini` / `DefaultScalability.ini`)

```ini
[/Script/Engine.RendererSettings]
; PSO Precaching (Default ON since UE5.3, improved in UE5.5+)
r.PSOPrecaching=1
r.PSOPrecache.GlobalShaders=1
r.PSOPrecache.Resources=1
; Bundled PSO Cache (hybrid or pre-5.3 projects)
r.ShaderPipelineCache.Enabled=1
r.ShaderPipelineCache.BatchSize=50
r.ShaderPipelineCache.BackgroundBatchSize=1

; Render Graph (RDG) & Async Compute
r.RDG.AsyncCompute=1
r.RDG.TransientAllocator=1

; RHI Parallel Translate (UE5.5+)
r.RHICmd.ParallelTranslate.MaxCommandsPerTranslate=128
r.RHICmd.ParallelTranslate.CombineSingleAndParallel=1

; Texture Streaming Pool (Tune to target GPU VRAM; never exceed VRAM ceiling!)
r.Streaming.PoolSize=2000
r.Streaming.LimitPoolSizeToVRAM=1

; Variable Rate Shading (Optional for shading-bound scenes)
r.VRS.Enable=1
r.VRS.EnableImage=1
; Ensure HUD/UI and alpha-tested foliage are excluded via Pass-Through combiner

[/Script/UnrealEd.ProjectPackagingSettings]
bShareMaterialShaderCode=True
bNeedsShaderStableKeys=True
```

### Core Architectural Rules (UE5)
- **Mesh Drawing Pipeline & Auto-Instancing:** UE5 automatically instances identical `StaticMesh` components via `FMeshDrawCommand`. Avoid needless manual merging; instead, eliminate auto-instancing breakers such as **per-component Vertex Color painting**, unique lightmaps, and unique material copies. Use non-destructive **HLOD** or `Merge Actors` (`Merge Materials`) for distant modular kits.
- **Nanite + VSM vs. Traditional LOD + CSM:** Nanite carries a higher base overhead and does **not** fix excessive dynamic shadow-casting lights, transparent overdraw, or heavy Blueprint `Tick`s. Always benchmark against traditional LOD + CSM on mid-range/handheld targets.
- **PSO Memory Buckets:** Never hold all compiled PSOs in RAM indefinitely (`900 MB`+ at Fortnite scale); configure memory bucket CVars so compiled PSOs flush to the driver disk cache and release RAM.

---

## 2. Profiling Commands & Launch Flags

### Standalone / Packaged Capture Flags
```bash
# Clean CPU + GPU Unreal Insights trace
MyGame.exe -trace=default,cpu,gpu -NoVSync

# Cold PSO cache stutter test (mandatory QA gate)
MyGame.exe -clearPSODriverCache -logpso

# GPU Crash (TDR) diagnostics
MyGame.exe -gpucrashdebugging -gpubreadcrumbs
```

### Runtime Console Commands
```text
r.VSync 0                      ; Mandatory before profiling
stat unit                      ; Frame / Game / Draw / GPU / Prims (slowest thread = bottleneck)
stat GPU                       ; UE5.6+ RHI Breadcrumbs: Busy / Wait / Idle columns
profileGPU                     ; Exclusive + Inclusive pass breakdown
r.RDG.AsyncCompute 0           ; Disable overlap when tuning a single pass
r.ProfileGPU.Root ShadowDepths ; Filter a specific RDG pass subtree
r.ProfileGPU.UnicodeOutput 0   ; Clean ASCII output for logs
stat streaming                 ; Texture Streaming Pool & Required Pool % audit
stat game                      ; Game Thread / Blueprint / Physics breakdown
dumpticks                      ; Dump all active Ticks to log
```

### Bundled PSO Cache Expansion (CI/CD Step)
```bash
UnrealEditor-Cmd.exe MyProject.uproject -run=ShaderPipelineCacheTools expand \
  Saved/CollectedPSOs/*.rec.upipelinecache \
  Saved/Cooked/Windows/MyProject/Metadata/ShaderLibraries/*.shk \
  Build/Windows/PipelineCaches/MyProject_PCD3D_SM6.spc
```

---

## 3. Debug Views & Visual Audits

| View / Tool | Location / Command | What to Look For |
|---|---|---|
| **Quad Overdraw** | `Viewport → Optimization Viewmodes → Quad Overdraw` | Light green/yellow/red areas = sub-pixel triangles (75% GPU pixel-shader waste). Requires tighter LODs or Nanite. |
| **Shader Complexity** | `Alt + 8` (`viewmode shadercomplexity`) | White/magenta regions = severe transparent overdraw or heavy pixel shaders. Apply tight cutout foliage/particle meshes. |
| **Required Texture Resolution** | `Optimization Viewmodes → Required Texture Resolution` | Red/blue ratio map exposing oversized mips relative to screen coverage; bulk-cap via Property Matrix. |
| **Texture Stats** | `Window → Statistics → Texture Stats` | Spot non-PoT textures, top MiB consumers, and Albedo/Normal/Roughness resolution violations. |
| **Unreal Insights (Timing)** | `UnrealInsights.exe` | Inspect cross-queue fence arrows (GPU Wait), **RHI Submission Thread** and **RHI Interrupt Thread** stalls, and `FRHICommandListImmediate` bubbles. |

---

## 4. UE5-Specific Veto Traps

1. **Blindly Increasing `r.Streaming.PoolSize`:** Setting a `6000 MiB` pool on an 8 GB GPU to silence warnings triggers driver/OOM crashes. Enforce `r.Streaming.LimitPoolSizeToVRAM=1` and the Albedo `1×` / Normal `0.5×` / Roughness `0.25×` rule first.
2. **60+ Movable Shadow-Casting Lights:** Overflows the VSM page pool (`37.5 ms → 21 ms` real case). Set `Cast Shadows = OFF` on fill lights.
3. **Forgotten `DrawDebugLine/Point` Calls:** `FBatchedElements` can spike frames to `110 ms`; replace with `InstancedStaticMeshComponent`.
4. **Static Switch Explosion:** 10+ unchecked Static Switches in a Master Material exponentially explode PSO compile time and cache size.
