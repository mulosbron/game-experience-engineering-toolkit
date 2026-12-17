# Post-Processing & Physical Camera

> **Owner Agent:** `agents/lookdev-lighting-director.md`  
> **Scope:** 27 concepts — HDR, Tone Mapping (ACES/Filmic/AgX), Color Grading & LUTs, Exposure (Auto/EV100/Local Exposure), Bloom & Lens effects, DoF/Bokeh, Motion Blur, Physical/Cine Camera, and White Balance.  
> **Game-Type Note:** Applies across **all 2D, 2.5D, and 3D** games. 2D uses Bloom, Vignette, Color Grading, and White Balance; disable or restrict 3D DoF, Camera Motion Blur, and Lens Distortion in VR and competitive FPS.

---

## 1. Diagnosis & Intervention Matrix (Symptom → Technical Concept → Agent Intervention)

### A. HDR, Tone Mapping & Color Grading

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Sky gradients show color banding and bright lights clip straight to flat white" | **HDR Rendering** | Switch render targets from 8-bit to 16-bit floating point (**`RGBA16F`**) HDR pipelines to preserve physical luminance above `1.0`. |
| "HDR scene looks washed out or harshly clipped on display" | **Tone Mapping**, **Filmic Tone Curve** | Compress linear HDR luminance into display range (SDR/HDR) with a smooth S-curve (**Filmic Tone Curve**: Toe–Slope–Shoulder); avoid naive Reinhard or hard clamping. |
| "Blacks are crushed and contrast feels overly harsh ('classic Unreal look')" | **ACES** | **ACES** is the industry-standard cinematic curve; lift crushed shadows by lowering `Toe` slightly (e.g., `~0.3`) and opening dark areas with Local Exposure rather than fill light spam. |
| "Bright neons, lasers, or fire skew into ugly yellow/pink and clip saturation" | **AgX** | Switch to the **AgX** tonemapper (default in Blender 4.0+, built into Godot 4.3+, integrable in UE5 via `PostProcessTonemap.usf`) to eliminate ACES hue-shift on intensely saturated highlights and roll smoothly toward white. |
| "Need a final cinematic mood pass over the scene" | **Color Grading**, **White Balance**, **LUTs** | **Rule:** Always grade *after* lighting and exposure are locked. Balance dominant color casts with **White Balance** (Temp/Tint), then use HDR-aware `Lift / Gamma / Gain` (Global, Shadows, Midtones, Highlights) and Curves. **Never ship 1D LUTs** (they break across SDR/HDR displays; use LUTs for rapid lookdev prototyping only). |

### B. Exposure & Dynamic Range Balance

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Walking from a dark room into sunlight blinds the screen for 5 seconds, or turning the camera shifts brightness wildly" | **Auto-Exposure / Eye Adaptation**, **EV100 Exposure** | Calibrate physical **EV100** exposure (Night `-3..1`, Interior `4–7`, Office `7–8`, Overcast `10`, Sunny-16 `14–15`). Calibrate with `Exposure Compensation = 0` and verify via UE5 `Show → Visualize → HDR (Eye Adaptation)` + `SM_ColorCalibrator`. Constrain Min/Max EV100 bounds and Speed Up/Down rates to prevent jarring flashes. |
| "If the outdoor window looks good, the room turns pitch black; if the room is readable, the window blows out white" | **Local Exposure** | Enable **Local Exposure** (`Shadow Contrast >= 0.6`, `Highlight Contrast ~0.8`) instead of stacking fake fill lights. Preserves both bright window exteriors and shadowed interior detail in the same frame. |

### C. Optical & Lens Effects

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Bright lights lack natural glow—or the entire screen looks foggy and smeared" | **Bloom** | Use Jimenez (2014) downsample/upsample mip-chain **Bloom** (or low-intensity **Convolution Bloom** in DX12 cinematics). Keep the Threshold high so only true HDR (`> 1.0`) emitters bloom. |
| "Looking directly at the sun or headlights gives no optical feedback" | **Lens Flare**, **Anamorphic Flare** | Add subtle **Lens Flare** (or horizontal **Anamorphic Flare**, `2.0` squeeze factor for sci-fi/cinematic styles) strictly on extreme luminance peaks without blinding gameplay reticles. |
| "Foreground focus doesn't separate from the background" | **Depth of Field (DoF)**, **Bokeh** | Replace naive Gaussian blur with physical Circle of Confusion (CoC) + **Bokeh** kernels (aperture blade shape, optional Petzval/anamorphic) with inverse tone-mapping so bright highlights stay crisp. **Rule:** Keep DoF ultra-subtle during gameplay or restrict to cinematics/menus/2.5D tilt-shift. |
| "Camera rotation smears the screen and causes nausea" | **Motion Blur**, **Per-Object Motion Blur** | Keep **Camera Motion Blur OFF** (or near-zero) by default on modern low-persistence displays. Use **Per-Object Motion Blur** on fast wheels, weapons, and projectiles for speed feel (enable `Output Velocity` on WPO and translucent materials in UE5). |
| "Screen edges look sterile—or conversely buried under cheap post-FX" | **Chromatic Aberration**, **Vignette**, **Film Grain**, **Lens Distortion** | Dosage rule: **Vignette** subtle (`~0.3–0.5`), **Chromatic Aberration** `0–0.2` (or damage/impact feedback only), **Film Grain** ultra-fine (masks 8-bit banding; *note: can be costly in Unity URP*), **Lens Distortion** only for visor/helmet views (strictly OFF in VR). |
| "Image looks slightly soft after TAA/Upscaling" | **Sharpening** | Apply gentle post-tonemapper contrast-adaptive **Sharpening** (CAS / `r.Tonemapper.Sharpen` at `0–25%`); excessive sharpening creates white ringing halos. |

### D. Physical Camera & Motion

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "World scale feels like miniature toys, or cinematics look amateurish" | **Physical Camera (Aperture, Shutter, ISO)**, **Cine Camera**, **Focal Length / Sensor Size** | Replace arbitrary FOVs with real **Physical / Cine Camera** values: Filmback (**Sensor Size**, e.g., Super 35mm / Full Frame 36×24mm), **Focal Length** (`24–35mm` wide vistas, `50–85mm` portraits/characters), **Aperture** (`f/2.8–f/8`), **Shutter Speed**, and **ISO** (Sunny-16: `f/16, 1/100s, ISO 100` → `EV100 ≈ 14.3`). |
| "Explosions, footsteps, or impacts lack visceral weight" | **Camera Shake** | Use smooth **Perlin-noise** driven **Camera Shake** with minimal roll; always expose an accessibility toggle to disable it (strictly forbidden in VR). |

---

## 2. ACES vs. AgX Quick Selection Guide

| Criterion | ACES | AgX |
|---|---|---|
| **General Cinematic / Realistic 3D** | ✅ Industry standard | ✅ Very natural highlight roll-off |
| **Intense Neons / Fire / Magic VFX / Stylized Colors** | ⚠️ Hue-shifts bright saturated colors | ✅ Rolls smoothly to white without hue-shift |
| **Dark Shadows** | ⚠️ Can crush blacks (adjust `Toe ~0.3`) | ✅ More balanced shadow transition |
| **Engine Support** | Built-in UE5, Unity HDRP/URP, Godot 4 | Built-in Blender 4.0+, Godot 4.3+, UE5 custom shader |
