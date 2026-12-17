> **Engine Profile:** Godot 4.3 – 4.4+ (Vulkan / D3D12 / Metal — Forward+ / Mobile / Compatibility)
> **Owner Agent:** `performance-qa-auditor`

# Godot 4 — Performance, Profiling & QA Profile

---

## 1. Project & Renderer Settings (`project.godot`)

```ini
[rendering]
; Match renderer to target hardware:
; PC/Console 3D = "forward_plus" | Mobile/Handheld 3D = "mobile" | 2D/Low-End = "gl_compatibility"
renderer/rendering_method="forward_plus"

; VRS (Variable Rate Shading — Vulkan/D3D12 Forward+ and VR)
vrs/mode=1

; Occlusion Culling (heavy 3D scenes)
occlusion_culling/use_occlusion_culling=true

; Texture Mipmap & VRAM Compression (PC: S3TC/BPTC, Mobile: ETC2/ASTC)
textures/vram_compression/import_s3tc_bptc=true
textures/vram_compression/import_etc2_astc=true

; Shader Caching & Ubershader (Godot 4.4+ PSO stutter mitigation)
shader_compiler/shader_cache/enabled=true
shader_compiler/shader_cache/use_zstd_compression=true

[display]
; Disable VSync during profiling (0=Disabled, 1=Enabled)
window/vsync/vsync_mode=0
```

### Core Architectural Rules (Godot 4)
- **Draw Call Batching & Instancing:** Use **`MultiMeshInstance3D`** (or **`MultiMeshInstance2D`** in 2D) for thousands of identical objects; spawning thousands of individual `MeshInstance3D` nodes chokes SceneTree + RenderingServer CPU time. In 2D, group `Sprite2D` nodes sharing an atlas/material (or use `CanvasGroup`) to preserve automatic batching.
- **Shader Caching & Ubershader (Godot 4.4+):** Godot 4.4+ Ubershaders and background pipeline compilation mitigate Vulkan/D3D12 PSO stutters. Still include a brief off-screen 1-frame **warmup scene** at startup for heavy particle/material combinations.
- **VRS (Variable Rate Shading):** Configure via `Viewport.vrs_mode` (`VRS_TEXTURE` or `VRS_XR`). Keep HUD `CanvasLayer` excluded from VRS and verify alpha-scissor foliage edges for artifacts.
- **Occlusion Culling & Visibility Range (HLOD):** Bake `OccluderInstance3D` for static architecture and configure `visibility_range_begin / end` + `visibility_range_fade_mode` on `GeometryInstance3D` for distance culling and LOD transitions.

---

## 2. Profiling Commands & Runtime Metrics

```gdscript
# Read runtime performance monitors (Standalone / Exported build)
func _process(_delta: float) -> void:
    var frame_ms := 1000.0 / maxf(Engine.get_frames_per_second(), 1.0)
    var draw_calls := Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
    var primitives := Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
    var vram_mb := Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / (1024.0 * 1024.0)
    var tex_mb := Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / (1024.0 * 1024.0)
    # Log to benchmark CSV or HUD overlay
```

### Command-Line Flags (Standalone Capture)
```bash
# Run with VSync disabled and verbose Vulkan/D3D12 diagnostics
./MyGame.x86_64 --rendering-driver vulkan --disable-vsync --verbose
```

---

## 3. Debug Views & Profiling Tools

| Tool / View | Location | What to Look For |
|---|---|---|
| **Visual Profiler (GPU + CPU)** | `Debugger → Visual Profiler` | Exact per-pass `ms` breakdown (`Opaque`, `Shadow`, `Transparent`, `SDFGI`, `Volumetric Fog`, `Post-Process`). |
| **Profiler & Monitors** | `Debugger → Profiler / Monitors` | GDScript function hotspots, `Physics Process` spikes, `Total Draw Calls`, `Video Mem Used`, and `Object/Node Count` leaks. |
| **Overdraw Debug View** | 3D Viewport Menu → `Display Overdraw` | Overlapping transparent particles, glass, and foliage layers shown by brightness intensity. |
| **Wireframe & Occlusion View** | 3D Viewport Menu → `Display Wireframe` / `Occlusion Culling Buffer` | Sub-pixel triangle density (Quad Overdraw) and Occluder bake coverage. |
| **RenderDoc** | Launch against exported Vulkan/D3D12 binary | Audit `RenderingDevice` (RD) compute/graphics barriers, transient memory usage, and Pixel History costs. |

---

## 4. Godot 4-Specific Veto Traps

1. **Thousands of Individual `Node3D / MeshInstance3D` Nodes:** SceneTree transform overhead saturates CPU; switch to `MultiMeshInstance3D` or direct `RenderingServer` calls.
2. **Heavy GDScript `_process` Loops / Allocations:** Per-frame `Array`/`Dictionary` allocations across thousands of nodes spike the Game Thread; move hot loops to `MultiMesh`, C#, or GDExtension.
3. **Uncompressed (`Lossless`) 4K Textures:** Leaving textures as `Lossless` instead of `VRAM Compressed` bloats VRAM by 4–6×. Enforce Albedo `1×` / Normal `0.5×` / Roughness `0.25×` + PoT dimensions.
4. **`Forward+` + SDFGI/Volumetric Fog on Mobile:** Immediately saturates mobile GPU bandwidth and registers; use the `Mobile` renderer with baked LightmapGI.
