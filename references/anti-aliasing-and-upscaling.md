# Anti-Aliasing & Upscaling

> **Owner Agent:** `agents/lookdev-lighting-director.md`  
> **Scope:** 13 concepts — TAA, TSR, DLSS, FSR, XeSS, MSAA, FXAA, SMAA, Temporal Reprojection, Jitter, Motion Vectors, Dynamic Resolution, and Frame Generation.  
> **Game-Type Note:** TSR/DLAA/TAA are standard for Deferred 3D; 4× MSAA is standard for Forward+/VR. Keep AA completely **OFF** (Nearest Neighbor) for 2D Pixel Art. **Frame Generation** is forbidden in competitive FPS and VR.

---

## 1. Diagnosis & Intervention Matrix (Symptom → Technical Concept → Agent Intervention)

### A. Spatial & Temporal Anti-Aliasing (AA)

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Edges and glossy surfaces shimmer in a Deferred 3D game; need stable AA in motion" | **TAA (Temporal Anti-Aliasing)** | Implement the 4-stage temporal pipeline: (1) Sub-pixel Jitter, (2) Reverse Reprojection via Motion Vectors, (3) 3×3 YCoCg Neighborhood Clamping, (4) Exponential Blend (`~90%` history / `10%` current). **To fix TAA smear/blur:** set `r.TemporalAACurrentFrameWeight 0.25–0.5`, `r.TemporalAASamples 4`, gentle `r.Tonemapper.Sharpen` (`0–25%`), and disable Camera Motion Blur. |
| "Need sharper built-in AA than TAA in UE5 with stable thin wires and speculars" | **TSR (Temporal Super Resolution)** | Enable UE5's built-in **TSR** (excels both as 100% native AA and at 50–66% upscaling; eliminates specular shimmer on Steam Deck/handhelds and consoles). |
| "Need zero-blur, razor-sharp edges in Forward / Forward+ or VR" | **MSAA** | Use **4× MSAA** (Half-Life: Alyx / VR gold standard). **Critical Note:** Inefficient/incompatible with Deferred G-Buffers, and does not fix shader/specular aliasing alone—always pair with `Specular Anti-Aliasing` + `Alpha-to-Coverage` (for foliage/fences). |
| "Need near-zero-cost AA on legacy mobile or low-end GPUs" | **FXAA**, **SMAA** | Use spatial post-process AA: **FXAA** is cheapest but softens textures/text; **SMAA** preserves crisp edges but can still shimmer on thin wires in motion. |

### B. Temporal Pipeline Mechanics (Fixing Ghosting & Blur)

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Long ghosting trails smear behind moving characters, wind-blown grass, water, or particles" | **Motion Vectors**, **Temporal Reprojection** | Almost always caused by missing or inaccurate **Motion Vectors**! Enable **`Output Velocity`** on moving geometry, WPO foliage/grass, and translucent materials. During **Temporal Reprojection**, sample velocity from the closest depth pixel in a 3×3 neighborhood to prevent moving silhouettes from smearing. |
| "Fine details flicker in and out every other frame with TAA/TSR enabled" | **Jitter** | Verify a well-distributed sub-pixel projection offset (**Halton 2,3 — 16-sample Jitter** sequence) is applied and that UI/HUD passes are excluded from jitter. |

### C. Super Resolution (Upscaling), Dynamic Resolution & Frame Generation

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Want maximum sharpness + FPS gain (or best native AA) on NVIDIA RTX GPUs" | **DLSS** | Integrate **DLSS Super Resolution**: `Quality` (67% axis = 44% pixels), `Balanced` (58%), `Performance` (50% = 25% pixels). The newer **Transformer** model preserves finer moving details than CNN. Offer **100% native DLAA** when GPU headroom allows. |
| "Need an open, cross-vendor upscaler across AMD, NVIDIA, Intel, and consoles" | **FSR** | Integrate compute-based **FSR 2 / 3.1** (feed clean motion vectors to minimize particle fizzle and disocclusion artifacts). On RDNA 4 / supported GPUs, ML-based **FSR 4** closes the quality gap. |
| "Want a strong alternative upscaler for Intel Arc and cross-vendor GPUs" | **XeSS** | Integrate **XeSS** (hardware XMX on Intel Arc, DP4a/SM6.4 fallback elsewhere; the `77% Ultra Quality` preset is particularly sharp). |
| "Prevent heavy combat scenes from dipping below 60 FPS (16.66 ms)" | **Dynamic Resolution** | Enable **Dynamic Resolution** (e.g., `800p–1440p → TSR/DLSS 4K`) driven by continuous GPU frame-time telemetry to lock `16.66 ms` smoothly without stutter. |
| "Want to double motion smoothness on a CPU-bound single-player 3D game for 120Hz+ VRR displays" | **Frame Generation** | Enable **DLSS 3/4/4.5 Frame Gen** or **FSR 3 Frame Gen** strictly paired with **NVIDIA Reflex / AMD Anti-Lag**. **HARD RULES:** (1) Base frame rate must be `>= 60 FPS` (NEVER use `30 → 60`, latency and artifacts degrade feel); (2) **FORBIDDEN in Competitive FPS and VR**; (3) Render HUD/UI post-Frame Gen (or properly masked) to prevent UI jitter. |

---

## 2. Quick AA & Upscaling Selection Table

| Game Profile | Primary Recommendation | Alternative / Fallback | Forbidden |
|---|---|---|---|
| **Deferred 3D (PC / Console)** | DLAA / DLSS (Transformer) / TSR | XeSS / FSR 3.1–4 / Tuned TAA | MSAA |
| **Forward+ 3D / VR** | 4× MSAA + Specular AA + Alpha-to-Coverage | 2× MSAA (low GPU) | TAA, Frame Gen |
| **Handheld / Steam Deck** | TSR (66%) + Dynamic Resolution | XeSS / FSR | Heavy HWRT + Native 4K |
| **Competitive FPS** | DLAA / 4× MSAA / Sharp TSR + Reflex | SMAA | Frame Gen, Heavy TAA Smear |
| **2D Pixel Art** | OFF (Nearest Neighbor) | Integer Scaling | TAA, FXAA, Upscalers |
