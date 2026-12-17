# Engine Profile — Unity URP / HDRP (Environment & Tech Art)

> **Owner Agent:** `agents/environment-tech-artist.md`  
> **Scope:** Unity URP and HDRP material/Shader Graph, atmosphere, water, terrain foliage, culling, and spline settings.

---

## 1. Material, Shader Graph & Texture Import Rules

- **Texture Importer Settings:**
  - `Albedo`: `sRGB (Color Texture) = True`.
  - `Normal Map`: `Texture Type = Normal map` (OpenGL `+Y` convention; invert green channel if sourced from DirectX).
  - `Metallic / Smoothness / AO / Height / Mask / Flow Map`: **`sRGB (Color Texture) = False`** (Linear). Unity uses `Smoothness = 1 - Roughness`.
- **Normal Blending (Shader Graph):** Always set the `Normal Blend` node to **`Reoriented` (RNM)** mode; linear `Lerp` flattens angles.
- **Layered Materials & Anti-Tiling:**
  - **HDRP:** `HDRP/LayeredLit` (`Height-Based Blend` + `Tessellation Lit` on hero surfaces) + `Decal Projector` (Deferred Decals).
  - **URP:** Custom `Height Lerp` subgraph + `Stochastic Sampling` on organic terrain (disable on bricks/tiles).
  - **URP Decals:** Add the `Decal` Renderer Feature (`DBuffer` or `Screen Space`).
- **Debug Views:** `Rendering Debugger` (`Window → Analysis → Rendering Debugger`) → `Material Override (Albedo / Smoothness / Normal)`, `Overdraw`, `Mipmap Streaming`.

---

## 2. Atmosphere, Sky, Fog & Water

- **HDRP Atmosphere:** `Volume` → `Visual Environment` + `Physically Based Sky` + `Fog` (`Volumetric Fog` enabled, tune `Volumetric Fog Budget` for froxel density) + `Volumetric Clouds` (half-res + temporal).
- **URP Atmosphere:** Lightweight `Procedural Skybox` or custom `Sky Dome` + `Exponential` / `Exponential Squared` Height Fog. Use cheap cone/screen-space light shafts on Mobile/Switch rather than heavy raymarching.
- **Water & Depth Fade (Shader Graph):**
  - Compute `Scene Depth (Eye) - Screen Position (Raw.w)` for `~25–30 cm` shoreline feathering and `Depth-Based Water Color`.
  - **Critical Setting:** **Disable `Preserve Specular Lighting`** in the Graph Inspector for clean transparent shoreline transitions.
  - Constrain `Scene Color` refraction (`IOR 1.333`) with a depth mask; use `3-phase Flow Maps` on rivers.

---

## 3. Foliage, Terrain Grass & Ground Blending

- **URP / HDRP Terrain Grass Settings:**
  - Scatter Mode: **`Instanced`**, **`GPU Instancing = ON`**.
  - `Detail Resolution per Patch`: **`16–32`** (low draw calls + balanced culling).
  - Set `Cast Shadows = Off` on dense grass blades (let trees and large shrubs cast shadows).
- **Terrain Blending (Ground Color Match):** Capture terrain albedo via a top-down orthographic `Render Texture` and sample it in grass/rock shaders for seamless grounding.
- **Alpha & LOD:** `Alpha Clipping` (`AlphaTest`) + `Alpha-to-Coverage` when MSAA is active; set `LOD Group` to **`Fade Mode = Cross Fade` + `Animate Cross-fading`** (dithered LOD transition).

---

## 4. Geometry, Culling & Splines (World Building)

- **GPU-Driven & Instancing:** Use Unity 6 **`GPU Resident Drawer`** + `BatchRendererGroup` or `Graphics.DrawMeshInstancedIndirect` for repeated static environments.
- **Culling:** Bake `Occlusion Culling` (`Occluder Static` / `Occludee Static`) for solid walls + configure `Camera.layerCullDistances` for small props.
- **Splines (Unity 2022+ `com.unity.splines`):**
  - **`Spline Instantiate`**: Fences, poles, tree lines, barriers.
  - **`Spline Extrude`**: Roads, cables, pipes, riverbeds.
  - **`Spline Animate`**: Moving environmental elements.
- **Streaming:** Use `Additive Scene Loading` + `Addressables` or terrain chunk streaming for hitch-free open worlds.
