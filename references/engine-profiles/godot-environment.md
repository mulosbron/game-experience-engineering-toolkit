# Engine Profile — Godot 4 (Environment & Tech Art)

> **Owner Agent:** `agents/environment-tech-artist.md`  
> **Scope:** Godot 4 (`Forward+`, `Mobile`, `Compatibility`) material, sky shader, water, foliage, instancing, culling, and world streaming settings.

---

## 1. Material, PBR & Texture Import Rules

- **Import Settings:**
  - `Albedo`: `sRGB` ON; `Normal`, `Roughness`, `Metallic`, `AO`, `Height`, and masks **Linear** (`Compress/Mode`: `VRAM Compressed` on PC, `ASTC/ETC2` on mobile).
  - Godot expects **OpenGL (`+Y`)** normal maps; invert the green channel on DirectX-sourced normals.
  - **2D / Pixel Art:** `Mipmaps = Off`, `Texture Filter = Nearest` (never enable Trilinear/Mipmaps!).
- **Built-In `StandardMaterial3D` Strengths:**
  - `UV1 → Triplanar = On` (for cliffs and UV-less rocks).
  - `Detail`: Secondary `Albedo` + `Normal` overlay for close-up micro-detail.
  - `Height`: `Deep Parallax` (POM; keep `Min/Max Layers` within 8–32).
  - `Subsurface Scattering` / `Backlight` (leaf translucency and skin).
- **Decals:** `Decal` node (high-performance projection on Deferred/Forward+; tune `Distance Fade`).
- **Debug Views:** Top-left Viewport menu `Perspective → Display Overdraw / Wireframe / Unshaded / Lighting`.

---

## 2. Sky Shader, Atmosphere & Fog

- **Custom Sky Shader (`shader_type sky;`):**
  - Built-in inputs: **`EYEDIR`**, **`LIGHT0_ENERGY`**, **`LIGHT0_DIRECTION`**, **`SKY_COORDS`**, **`TIME`**.
  - Performance flags: Enable **`render_mode use_half_res_pass;`** or **`use_quarter_res_pass;`** for heavy cloud/atmosphere raymarching.
- **Fog (`WorldEnvironment`):**
  - `Fog`: `Depth` and `Aerial Perspective` (blends distant peaks toward sky color).
  - `Volumetric Fog` (requires `Forward+`): `Temporal Reprojection = Enabled`; tune `Project Settings → Rendering → Environment → Volumetric Fog → Volume Size / Volume Depth` for target FPS.
  - On `Mobile` renderer, replace heavy Volumetric Fog with cheap `Height Fog` + `Depth Fog`.

---

## 3. Water, Foliage & Wind

- **Water Shader (Spatial Shader):**
  - Sample `uniform sampler2D depth_texture : hint_depth_texture;` and `hint_screen_texture` for `Depth Fade` (`~25–30 cm`), `Depth-Based Water Color`, and refraction (`IOR 1.333`).
  - Use Linear (`-1..1`) 2- or 3-phase `Flow Maps` for rivers; `Gerstner Waves` (`4–6` waves) in vertex shaders for oceans.
- **Foliage & Instancing:**
  - Always batch grass, trees, rocks, and clutter with **`MultiMeshInstance3D`** (GPU Instancing + `use_custom_data = true` for per-instance tint/wind phase).
  - Wind: `global uniform vec3 wind_dir;` + root pinning via `COLOR.g` (or local `VERTEX.y`); player grass push via `global uniform vec3 player_pos;`.
  - Leaves: `Transparency = Alpha Scissor` (Alpha Cutout) + `Alpha Hash` (dithered fade) + `Backlight`.

---

## 4. Geometry, Culling & World Building

- **Automatic LODs:** Enable `Meshes → Generate LODs = True` on `.glb/.gltf` imports for automatic Mesh Simplification.
- **Culling:**
  - `OccluderInstance3D`: Place simple box/plane occluders behind solid walls (`Rendering → Occlusion Culling → Use Occlusion Culling = True`).
  - `GeometryInstance3D → Visibility Range`: Set `Begin / End` and **`Fade Mode = Self` (dithered fade)** on small clutter/foliage.
- **2D / 2.5D & Open-World Streaming:**
  - In 2D: `TileMapLayer` + `Parallax2D` + `LightOccluder2D`.
  - In large 3D worlds: stream map chunks asynchronously in the background via `ResourceLoader.load_threaded_request()`.
