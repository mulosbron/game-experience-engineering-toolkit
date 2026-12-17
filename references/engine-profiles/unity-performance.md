> **Engine Profile:** Unity 6 (URP / HDRP — SRP Batcher, GPU Resident Drawer, RenderGraph)
> **Owner Agent:** `performance-qa-auditor`

# Unity 6 — Performance, Profiling & QA Profile

---

## 1. Project & Render Pipeline Settings (URP / HDRP)

### Universal Render Pipeline (URP) — Core Settings
- **SRP Batcher:** `URP Asset → Advanced → SRP Batcher = ON` (Mandatory; 2,000 uniquely shaded cubes dropped `>4,000 SetPass → 49`).
- **Dynamic Batching:** Keep `OFF` in URP (CPU overhead exceeds savings).
- **GPU Resident Drawer (Unity 6):**
  - `URP Asset → Rendering → GPU Resident Drawer = Instanced Drawing`
  - `URP Global Settings → Shader Stripping → BatchRendererGroup Variants = Keep All`
  - `Universal Renderer → Rendering Path = Forward+` (required for GPU Resident Drawer).
- **RenderGraph:** Enabled by default in Unity 6 (`Compatibility Mode = OFF`). Implement custom `ScriptableRenderPass` via `RecordRenderGraph` to gain automatic **Transient Resource Aliasing** and dead-pass culling.
- **Shader Warmup & PSO Caching:** Use `ShaderVariantCollection` + `GraphicsStateCollection` (Unity 6) under `Project Settings → Graphics → Shader Loading` to warm up PSOs during initial loading screens.

### Batching & Instancing Rules
- **Static Batching Trap:** Effective for distinct static architectural meshes sharing a material, but **duplicates mesh memory**. **Never** use Static Batching on thousands of repeated trees, grass, or props.
- **GPU Instancing / `Graphics.RenderMeshInstanced`:** Draw up to 1,023 identical instances per batch (`8,000 draw calls → 30`).
- **No Material Cloning:** Accessing `renderer.material` at runtime clones the material and leaks memory; always use `renderer.sharedMaterial`.
- **`MaterialPropertyBlock` Warning:** Breaks SRP Batcher; reserve exclusively for GPU Instancing (`RenderMeshInstanced`) paths.
- **2D Sprite Atlas:** Pack all 2D sprites and UI elements into **Sprite Atlases**.

---

## 2. Profiling Commands & Code Markers

```csharp
// Explicit CPU & GPU markers for Unity Profiler, Frame Debugger, and RenderDoc
using UnityEngine.Profiling;
using UnityEngine.Rendering;

Profiler.BeginSample("VFX_Explosion_Update");
// ...
Profiler.EndSample();

// RenderGraph / CommandBuffer GPU Breadcrumb
using (new ProfilingScope(cmd, new ProfilingSampler("Custom_VRS_OverlayPass")))
{
    // GPU pass commands
}
```

### Measurement Hygiene (Unity)
1. **Never sign off on Editor Play Mode timings:** Build a Standalone `Development Build` with `Autoconnect Profiler`.
2. **Disable VSync during capture:** `QualitySettings.vSyncCount = 0; Application.targetFrameRate = -1;`.
3. **Prune Shader Variants:** Enable `Project Settings → Graphics → Log Shader Compilation` to catch runtime shader hitches; strip unused variants via `IPreprocessShaders`.

---

## 3. Debug Views & Profiling Tools

| Tool / View | Location | What to Look For |
|---|---|---|
| **Unity Profiler (CPU / GPU / Memory)** | `Window → Analysis → Profiler` | Separate `Main Thread` (`PlayerLoop`, `GC.Alloc`), `Render Thread` (`Gfx.WaitForPresentOnGfxThread` = GPU-bound, `WaitForJobGroupID` = CPU-bound), and `Memory` spikes. |
| **Frame Debugger** | `Window → Analysis → Frame Debugger` | Read the exact reason every draw call breaks batching (e.g., `"Objects have different shader keywords"` when Emission is left enabled on half of props). |
| **RenderGraph Viewer** | `Window → Analysis → Render Graph Viewer` | Inspect pass dependencies, culled passes, transient RenderTexture aliasing pools, and VRAM lifetimes. |
| **Memory Profiler Package** | `Window → Analysis → Memory Profiler` | Detect mipmap streaming issues, non-PoT textures, duplicated Static Batching meshes, and `renderer.material` leaks. |
| **RenderDoc Integration** | Game View right-click → `Load RenderDoc` | Audit transparent overdraw, Pixel History, mipmap bias, and blend state errors per frame. |

---

## 4. Unity-Specific Veto Traps

1. **Emission / Detail Map Keyword Fragmentation:** Leaving `EMISSION` enabled on half of otherwise identical props splits SRP Batcher / GPU Instancing batches in two.
2. **Per-Frame `GC.Alloc` (LINQ / `GetComponent` / Boxing):** Enforce `0 B GC.Alloc` inside `Update()`; GC pauses destroy 1% Low frame times.
3. **Leftover `Read/Write Enabled = true`:** Keeps duplicate copies of meshes/textures in both CPU RAM and GPU VRAM.
4. **Disabled Texture Streaming:** On 3D projects, enable `QualitySettings.streamingMipmapsActive = true` and lock `streamingMipmapsMemoryBudget` to the target platform ceiling.
