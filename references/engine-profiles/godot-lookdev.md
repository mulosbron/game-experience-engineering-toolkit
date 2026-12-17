# Engine Profile — Godot 4 (LookDev & Lighting)

> **Owner Agent:** `agents/lookdev-lighting-director.md`  
> **Scope:** Godot 4.3+ (`Forward+`, `Mobile`, `Compatibility`) settings for GI, shadows, reflections, tonemapping, AA/upscaling, and debug views.

---

## 1. Renderer Selection & Lighting

- **Renderer Mode:**
  - `Forward+` (Vulkan/D3D12/Metal): PC/Console 3D & 2.5D — Clustered Forward supports many lights, native MSAA, and translucency simultaneously.
  - `Mobile`: Mobile and low-power handheld 3D/2.5D.
  - `Compatibility` (OpenGL): 2D and legacy hardware.
- **Global Illumination (3D):**
  - Static/Hybrid: `LightmapGI` (Baked Lightmaps + Light Probes; requires `Generate Lightmap UV2`) — cheapest and cleanest.
  - Small/Medium Dynamic Scenes: `VoxelGI` (cone tracing, fast with strong color bleeding).
  - Large Dynamic Open Worlds: `SDFGI` (`WorldEnvironment → SDFGI`; thicken walls to minimize minor light leaking).
- **Physical Units:** `Project Settings → Rendering → Lights and Shadows → Use Physical Light Units = True` (`Lux`, `Lumens`, `Kelvin`, plus `CameraAttributesPhysical` for EV100/Shutter/ISO).

---

## 2. Shadows & Ambient Occlusion

- **DirectionalLight3D (CSM):**
  - `Shadow Mode = Orthogonal` (2.5D/Top-Down) or `PSSM 4 Splits` (large 3D) + `Blend Splits = True` (`Cascade Blending`).
  - Keep `Shadow Bias` low (`0.05–0.1`) and tune **`Shadow Normal Bias`** (`1.0–2.0`) to balance Shadow Acne vs. Peter Panning.
  - `Soft Shadows`: `Project Settings → Rendering → Lights and Shadows → Positional/Directional Shadow Soft Shadow Filter Quality = Soft Medium/High` (PCF/PCSS-style filtering).
- **Ambient Occlusion (`WorldEnvironment`):**
  - `SSAO`: Cheap baseline crevice darkening.
  - `SSIL` (Screen-Space Indirect Lighting): Cheap 1-bounce screen-space GI + color bleeding (combinable with SDFGI/LightmapGI).

---

## 3. Reflections

- **Hybrid Reflections (`WorldEnvironment` + `ReflectionProbe`):**
  - `SSR` (`WorldEnvironment → SSR`): Enable for glossy on-screen surfaces; balance `Max Steps` and `Roughness` cutoff.
  - `ReflectionProbe`: Enable **`Box Projection = True`** fitted to room bounds; place hierarchically (Broad → Medium → Targeted) at eye height (`~1.7–2.0 m`).
- **Specular Anti-Aliasing:** Godot 4 ships built-in **Specular AA** (`Project Settings → Rendering → Anti Aliasing → Screen Space Roughness Limiter = Enabled`) — eliminates shimmering specular fireflies.

---

## 4. Post-Processing, Camera & Anti-Aliasing

- **`WorldEnvironment`:**
  - `Tonemap → Mode`: **`AgX`** (built into Godot 4.3+ — cleanest highlight roll-off for neons, fire, and stylized colors) or **`ACES`**.
  - `Glow` (Bloom): `Blend Mode = Softlight` or `Screen`, `HDR Threshold >= 1.0`.
  - `Adjustment`: Brightness/Contrast/Saturation or 3D Color Correction.
- **`CameraAttributesPhysical`:** `Exposure Multiplier`, `Aperture (f-stop)`, `Shutter Speed`, `ISO`, `Auto Exposure` (clamped Min/Max Exposure Value), and optional `DoF Blur`.
- **AA & Upscaling (`Project Settings → Rendering → Anti Aliasing`):**
  - Forward+ / VR: **`MSAA 3D = 4×`** + `Screen Space Roughness Limiter` + `Alpha Antialiasing = Alpha to Coverage` (for foliage).
  - Temporal/Upscaling needs: **`TAA`** or **`FSR 2.2`** (`Scaling 3D Mode = FSR 2.2`, `Scale = 0.67` Quality).
  - 2D Pixel Art: Disable all AA, set `Default Texture Filter = Nearest`.
- **Debug Views:** 3D Viewport top-left menu → `Display Normal Buffer`, `Display Roughness`, `Display Lighting`, `Display Overdraw`, `View Frame Time`.
