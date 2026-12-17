> **Owner Agent:** `performance-qa-auditor`
> **Purpose:** Filters the 11 performance and QA technologies into mandatory, conditional, or forbidden buckets based on game dimension, camera/genre, and target platform.

# Performance & QA Game-Type Filter Matrix

### Legend
- `✅ MANDATORY / CORE` — Must be configured and verified at QA gates for this profile.
- `🟡 CONDITIONAL` — Enable only when scene complexity or profiling data (ms/VRAM) warrants it.
- `❌ DO NOT USE / SKIP` — Adds needless complexity, base overhead, or hardware incompatibility for this profile.

---

## 1. Dimension Matrix (2D / 2.5D / 3D)

| Technology / Concept | 2D (Pixel / Vector / Spine) | 2.5D (Side-Scroller / Isometric 3D) | 3D (Full 3D Scene) |
|---|---|---|---|
| **Frame Budget** | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE |
| **GPU Profiling** | 🟡 CONDITIONAL (Heavy post-process / 2D lights) | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE |
| **Draw Call Batching** | ✅ MANDATORY / CORE (Sprite Atlas) | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE |
| **Async Compute** | ❌ DO NOT USE / SKIP | 🟡 CONDITIONAL (Heavy 3D shadows + post) | 🟡 CONDITIONAL (Complementary passes) |
| **Shader Caching** | 🟡 CONDITIONAL (Many 2D shader effects) | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE |
| **PSO Precaching** | ❌ DO NOT USE / SKIP (DX11/GL2D) | 🟡 CONDITIONAL (DX12/Vulkan UE5/Unity) | ✅ MANDATORY / CORE (DX12/Vulkan) |
| **Variable Rate Shading** | ❌ DO NOT USE / SKIP (Degrades crisp 2D/UI) | 🟡 CONDITIONAL (3D background only) | 🟡 CONDITIONAL (Shading-bound scenes) |
| **Overdraw Reduction** | ✅ MANDATORY / CORE (Parallax/Alpha) | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE |
| **Memory Streaming** | 🟡 CONDITIONAL (Huge 2D atlases/levels) | 🟡 CONDITIONAL (High-res 3D props) | ✅ MANDATORY / CORE |
| **Bindless Rendering** | ❌ DO NOT USE / SKIP | ❌ DO NOT USE / SKIP | 🟡 CONDITIONAL (AAA GPU-driven / RT) |
| **Render Graph** | ❌ DO NOT USE / SKIP | 🟡 CONDITIONAL (Engine default RDG/RG) | ✅ MANDATORY / CORE |

---

## 2. Camera & Genre Matrix

| Technology / Concept | FPS (60–120 FPS) | TPS / Open World | Top-Down / RTS / ARPG | Platformer | Racing (60–120 FPS) | VR (90–120 FPS) |
|---|---|---|---|---|---|---|
| **Frame Budget** | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE (`<=11.11 ms`) |
| **GPU Profiling** | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE | 🟡 CONDITIONAL | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE |
| **Draw Call Batching** | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE (Unit instancing) | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE (Single-Pass Stereo) |
| **Async Compute** | 🟡 CONDITIONAL | ✅ MANDATORY / CORE | 🟡 CONDITIONAL | ❌ DO NOT USE / SKIP | 🟡 CONDITIONAL | 🟡 CONDITIONAL (Watch reprojection overlap) |
| **Shader Caching** | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE | 🟡 CONDITIONAL | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE (Stutter = Motion Sickness) |
| **PSO Precaching** | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE | 🟡 CONDITIONAL | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE |
| **Variable Rate Shading** | 🟡 CONDITIONAL (Shading-bound, exclude HUD) | ✅ MANDATORY / CORE (Exclude foliage) | ❌ DO NOT USE / SKIP (Small text/units) | ❌ DO NOT USE / SKIP | ✅ MANDATORY / CORE (Peripheral motion blur) | ✅ MANDATORY / CORE (Foveated VRS) |
| **Overdraw Reduction** | ✅ MANDATORY / CORE (VFX/Smoke) | ✅ MANDATORY / CORE (Foliage/Quad) | ✅ MANDATORY / CORE (Spells/AOE VFX) | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE (Particles/Reflections) | ✅ MANDATORY / CORE |
| **Memory Streaming** | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE (Virtual Textures) | 🟡 CONDITIONAL | 🟡 CONDITIONAL | ✅ MANDATORY / CORE (High-speed camera) | ✅ MANDATORY / CORE |
| **Bindless Rendering** | 🟡 CONDITIONAL (AAA/RT) | 🟡 CONDITIONAL (Meshlet / Hi-Z Culling) | 🟡 CONDITIONAL (Massive armies) | ❌ DO NOT USE / SKIP | 🟡 CONDITIONAL | 🟡 CONDITIONAL |
| **Render Graph** | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE (Transient Aliasing) | 🟡 CONDITIONAL | 🟡 CONDITIONAL | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE |

---

## 3. Platform Matrix

| Technology / Concept | High-End PC (DX12 / Vulkan) | PS5 / Xbox Series X | Mid-Range PC & Handheld (Steam Deck / Series S) | Mobile (iOS Metal / Android Vulkan-GLES) |
|---|---|---|---|---|
| **Frame Budget** | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE (Account for thermal throttling) |
| **GPU Profiling** | ✅ MANDATORY / CORE (RenderDoc / Insights) | ✅ MANDATORY / CORE (Razor / PIX) | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE (Xcode Metal / AGI / Snapdragon) |
| **Draw Call Batching** | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE (`<= 300 Draw`) |
| **Async Compute** | 🟡 CONDITIONAL | ✅ MANDATORY / CORE | 🟡 CONDITIONAL | ❌ DO NOT USE / SKIP (Limited on TBDR mobile) |
| **Shader Caching** | ✅ MANDATORY / CORE | ❌ DO NOT USE / SKIP (Fixed hardware precompiled) | ✅ MANDATORY / CORE (Steam Fossilize) | ✅ MANDATORY / CORE (Warmup / Binary Cache) |
| **PSO Precaching** | ✅ MANDATORY / CORE (`-clearPSODriverCache`) | ❌ DO NOT USE / SKIP (Precompiled) | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE |
| **Variable Rate Shading** | 🟡 CONDITIONAL (Tier 2 + Upscaling) | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE (`2×2 Only` recommended) | 🟡 CONDITIONAL (Modern VRS-capable SoCs only) |
| **Overdraw Reduction** | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE (TBDR fillrate critical) |
| **Memory Streaming** | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE (DirectStorage / SSD) | ✅ MANDATORY / CORE (`<= 2000 MiB` pool) | ✅ MANDATORY / CORE (`<= 700 MiB`, ASTC/ETC2) |
| **Bindless Rendering** | 🟡 CONDITIONAL (DX12 SM6.6 / Vulkan) | ✅ MANDATORY / CORE (AAA Mesh Shaders) | 🟡 CONDITIONAL | ❌ DO NOT USE / SKIP (Driver inconsistency) |
| **Render Graph** | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE | ✅ MANDATORY / CORE (VRAM aliasing critical) | 🟡 CONDITIONAL (TBDR subpass / RenderPass aware) |
