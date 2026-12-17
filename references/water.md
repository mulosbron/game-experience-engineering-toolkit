# Water

> **Owner Agent:** `agents/environment-tech-artist.md`  
> **Scope:** 12 concepts — FFT Ocean, Gerstner Waves, Water Caustics, Underwater Fog, Refraction, Foam, Shoreline Waves, Flow Maps, Depth-Based Water Color, Water Reflections, Wet Surfaces, and Ripples.  
> **Game-Type Note:** Full scope in 3D oceans/rivers. Top-Down/2.5D needs Depth-Based Color + Flow Maps; 2D uses sine-wave vertex shaders + flipped reflections.

---

## 1. Diagnosis & Intervention Matrix (Symptom → Technical Concept → Agent Intervention)

### A. Wave Simulation & Motion

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Open ocean looks like repetitive, artificial sine waves" | **FFT Ocean** | Implement Tessendorf FFT ocean simulation (TMA/JONSWAP spectrum + Hasselmann/Donelan-Banner directional spreading, $O(N \log N)$ compute shader). Perf baseline: `3 cascades × 256×256 ≈ 0.5 ms` each (RTX 2060). Prevent distant specular aliasing with **LEAN mapping**, and drive breaking foam from negative **Jacobian determinants**. |
| "Boats aren't synced with wave height **or** FFT is too heavy for mobile/console" | **Gerstner Waves** | Use deterministic CPU/GPU-synced trochoidal XYZ waves (Fortnite: `~6` desktop / `4` mobile waves). Note: UE5 `sin/cos` expects **radians** ($2\pi$ period). Run `3–4` X/Y reverse-lookup iterations for accurate buoyancy height. Excess steepness causes self-intersecting loops. Moving wave math from pixel shader to **Vertex Interpolator** yields massive FPS gains (e.g., 20→90 FPS; requires grid snapping afar). |
| "Waves stay flat at the beach instead of pitching and breaking onshore" | **Shoreline Waves** | Modulate wave amplitude by shoreline distance (`Distance Field` / depth map) and trigger parallel foam crests in shallow zones. |
| "Rivers, streams, and waterfalls pan uniformly in one straight direction" | **Flow Maps** | Use a Linear (`-1..1`, Normal-compressed) `Flow Map` for variable direction/speed. Prefer **3-phase** sampling over 2-phase ping-pong (`frac(t)` / `frac(t+0.5)`) to eliminate gray pulsing. |

---

### B. Optics, Depth, Refraction & Reflections

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Water is the same flat blue in shallow and deep areas, looking like tinted glass" | **Depth-Based Water Color** | Compute `Scene Depth - Pixel Depth` to blend clear turquoise shallows into deep blue-green absorption, combined with `Fresnel` opacity. |
| "Razor-sharp seam where water intersects the shoreline" | **Depth Fade** (Depth-Based blending) | Apply `~25–30 cm` `Depth Fade`. In Unity Shader Graph, **disable `Preserve Specular Lighting`** for clean transparent shore edges. |
| "Water material glows bright red in Shader Complexity and tanks FPS" | Shading Model Selection | Switch from standard `Translucent` to UE5's **`Single Layer Water`** shading model (much faster with physically based absorption and scattering). |
| "Feet and rocks underwater look straight with zero optical distortion" | **Refraction** | Set water index of refraction `IOR = 1.333` (UE5 air-to-water ratio `0.75`). Perturb gently with wave normals and mask by depth to prevent above-water edge bleeding. |
| "Underwater sand and rocks lack dancing sunlight patterns" | **Water Caustics** | Project world-space **triplanar caustic decals** underwater (emissive, two counter-scrolling distorted textures + 1 px RGB shift for chromatic aberration) rather than shading only the water surface. |
| "Diving underwater looks crystal clear like open air" | **Underwater Fog** | Trigger an underwater Post-Process Volume or `Exponential Fog` when camera Z drops below `Water Z`, sharply tightening visibility with blue-green absorption. |
| "Water doesn't reflect the world—or reflects pure black/sky only" | **Water Reflections** | Coordinate with `lookdev-lighting-director`: use `Lumen` / `Planar Reflection` (high budget) or `SSR + Reflection Capture` (budget). Let wave normals distort reflections; keep calm water `Roughness ~0.02–0.05`. |

---

### C. Foam, Wetness & Interactive Ripples

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Breaking waves and rock impacts lack whitewater foam" | **Foam** | Layer (1) `Depth Fade` + `Distance Field` foam masks around shores/rocks, and (2) negative **Jacobian** or wave-crest height masks in open water. |
| "Shoreline rocks and pier pilings look bone-dry right at the waterline" | **Wet Surfaces** | Apply a shoreline wetness band/decal above water level: darken BaseColor `×0.5`, set `Smoothness = 1` / `Roughness ~0.05–0.1`, with a soft 3D top-edge mask. |
| "Water doesn't react when characters wade in or rain falls" | **Ripples** | Use UE5 **`BP_FluidSim01`** (`Ripple Solver` or `<10 cm` `Shallow Water`). Keep the simulation box tight with `Follow Player`, bind dynamic force components to foot/calf/pelvis sockets, and smooth motion with `VInterpTo`. For rain, a tiling animated normal ripple mask suffices. |

---

## 2. Quick Water Simulation & Optics Calibration Table

| Parameter / System | Reference Value / Rule | Critical Warning |
|---|---|---|
| **Shading Model (UE5)** | **`Single Layer Water`** | Standard `Translucent` is far heavier (check `Shader Complexity`) |
| **Refraction (`IOR`)** | Physical water `1.333` (UE5 air/water ratio `0.75`) | Mask by depth to stop above-water bleeding |
| **Shoreline Depth Fade** | `~25–30 cm` smooth fade | Unity Shader Graph: **`Preserve Specular Lighting = OFF`** |
| **FFT vs Gerstner** | FFT: `3×256² ≈ 0.5 ms/cascade` · Gerstner: `6` desktop / `4` mobile | Moving Gerstner to **Vertex Interpolator** yields massive FPS gains (20→90 FPS) |
| **Flow Maps** | Normal Map (Linear `-1..1`), `3-phase` (or 2-phase ping-pong) | Prefer 3-phase to eliminate pulsing |
| **Interactive Water (`BP_FluidSim01`)** | `Ripple Solver` / `<10 cm Shallow Water`, tight box + `Follow Player` | Foot/calf/pelvis sockets + `VInterpTo` |

---

## 3. Execution Checklist (Audit & Build)
1. **Shader Complexity Check:** Confirm water uses `Single Layer Water` (or an optimized spatial shader) rather than heavy standard Translucent.
2. **Shoreline & Wetness:** No shoreline is complete without `~25–30 cm` Depth Fade + wet rock/pier bands (`BaseColor ×0.5`, `Smoothness=1`).
3. **Underwater Transition:** Submerging the camera must automatically activate `Underwater Fog` and world-space triplanar `Caustics`.
