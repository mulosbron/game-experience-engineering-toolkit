# Ray Tracing & Path Tracing

> **Owner Agent:** `agents/lookdev-lighting-director.md`  
> **Scope:** 15 concepts — Hardware Ray Tracing, Ray Queries (Inline RT), BVH/TLAS/BLAS, RTGI, RT Reflections/Shadows/Translucency/Caustics, Path Tracing, Denoising (SVGF, NRD, Ray Reconstruction), and Sampling (Importance & Blue Noise Sampling).  
> **Game-Type Note:** Reserved for High-End PC and Current-Gen Console **3D** titles. Disabled by default for 2D, 2.5D, Mobile, Steam Deck, and high-FPS competitive/VR projects (`tools/lookdev-game-type-filter.md`).

---

## 1. Diagnosis & Intervention Matrix (Symptom → Technical Concept → Agent Intervention)

### A. Hardware Pipeline & Acceleration Structures

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Want off-screen reflections, physical shadows, and true GI on RT-capable GPUs" | **Hardware Ray Tracing** | Enable DXR 1.1/1.2 or Vulkan Ray Tracing. Do not blindly ray-trace everything; pick the hybrid layer with the highest visual ROI (typically RT Shadows or RT Reflections + Lumen HWRT). |
| "Full RT Pipeline (SBT / Hit Shaders) is too complex and costly; want to trace rays inside existing compute shaders" | **Ray Queries / Inline Ray Tracing** | Bypass Shader Binding Table (SBT) and separate RayGen/ClosestHit/AnyHit/Miss dispatch overhead using **Ray Queries / Inline Ray Tracing** directly inside compute or fragment shaders (ideal for Lumen, RT Shadows, and RTAO). |
| "Dynamic objects cause RT CPU/GPU time and VRAM to explode" | **BVH (Bounding Volume Hierarchy)**, **TLAS / BLAS** | Optimize the two-level acceleration structure: **BLAS** (per-mesh triangles—share via instancing, build with SAH / Morton LBVH, and apply **compaction** to reclaim VRAM) + **TLAS** (scene instance list & 3×4 transforms—refit/rebuild only moving instances per frame). On DXR 1.2 / RTX Mega Geometry hardware, use clustered BLAS + partitioned TLAS. |

### B. Ray Tracing Effect Layers & Path Tracing

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Need accurate multi-bounce color bleeding and indirect light in a fully dynamic scene" | **RT Global Illumination (RTGI)** | Enable RTGI to overcome screen-space blind spots; pair half-resolution tracing with a Radiance Cache or ReSTIR GI to keep frame cost manageable. |
| "SSR breaks at edges; metal, glass, and water need full off-screen reflections" | **RT Reflections** | Trace RT Reflections only on `Roughness <= 0.4` surfaces; fall back to cheap Probes / Radiance Cache for rougher surfaces. |
| "Want zero bias/acne and physically accurate soft penumbras from light size" | **RT Shadows** | Trace 1 SPP stochastic shadow rays using physical light Source Radius/Angle paired with a temporal denoiser. |
| "Glass, crystal, and liquid bottles need real refraction and internal reflections" | **RT Translucency** | Enable **RT Translucency** for multi-layer refraction rasterization cannot solve. In UE 5.6+ (HWRT + Hit Lighting), enable `r.RayTracedTranslucency.Allowed 1` and `r.RayTracedTranslucency.UseRayTracedRefraction 1`. |
| "Need focused light patterns underwater or behind glass" | **RT Caustics** | Reserve ray/photon-based **RT Caustics** for high-budget hero showcases; for general gameplay, animated Light Functions / projected caustic textures are far cheaper. |
| "Want shadows, GI, reflections, and micro-occlusion unified in one physical integrator" | **Path Tracing** | Use **Path Tracing** for cinematics, photo mode, or ultra High-End PC overdrive tiers (Cyberpunk Overdrive / Alan Wake 2 class). Real-time execution requires **Next Event Estimation (NEE)** + **ReSTIR** + Upscaling (DLSS) + AI Denoising. |

### C. Denoising & Sampling Strategy

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "RT / Path Tracing output looks grainy and speckled (1 SPP noise)" | **Denoising** | Never leave raw 1–2 SPP output undenoised (Monte Carlo variance drops only as $1/\sqrt{N}$). A spatiotemporal denoiser (SVGF / NRD / DLSS Ray Reconstruction) is mandatory. |
| "Classic RT denoisers cause ghosting on moving objects or ~1.5s light lag" | **SVGF / Temporal Denoiser**, **NRD-style Denoising** | Tighten Motion Vectors and depth/normal disocclusion rejection thresholds in **SVGF / A-SVGF** or **NRD** (ReBLUR / ReLAX). On NVIDIA RTX hardware, prefer **DLSS 3.5 Ray Reconstruction**: denoises at output resolution, halves lighting lag (`~1.5s → ~0.8s`), preserves skin/normal detail, and runs ~4% faster than compute denoisers *(note: watch for slight thickening on ultra-thin grass or subtle trails on small dark objects)*. |
| "Want to cut noise in half without increasing rays per pixel (SPP)" | **Importance Sampling**, **Blue Noise Sampling** | Replace uniform white noise with **Importance Sampling** focused on bright emitters and the BRDF lobe, and distribute residual error into high-frequency, denoiser-friendly patterns using temporally animated **Blue Noise Sampling**. |

---

## 2. RT Tier & Budget Selection Guide

| Target Hardware | Recommended RT Tier | Denoiser | Notes |
|---|---|---|---|
| **Current-Gen Console (60 FPS)** | SWRT / Inline Ray Queries (Lumen) or OFF | Engine Temporal | Reserve HWRT for 30 FPS Quality mode |
| **Mid-High PC (RTX 4070 / RX 7800)** | Hybrid: RT Reflections + RT Shadows or Lumen HWRT | NRD / Engine Temporal | Pair with DLSS/FSR/TSR Quality |
| **Enthusiast PC (RTX 4080–5090)** | Path Tracing / Full RTGI + RT Translucency | DLSS Ray Reconstruction | NEE + ReSTIR + DLSS Balanced/Quality |
