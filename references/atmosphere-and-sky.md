# Atmosphere & Sky

> **Owner Agent:** `agents/environment-tech-artist.md`  
> **Scope:** 20 concepts — Physical Sky Atmosphere, Rayleigh/Mie/Ozone scattering, Aerial Perspective, Height/Exponential/Volumetric/Froxel Fog, God Rays/Crepuscular Rays, Volumetric Clouds, Cloud Shadows, Night Sky/Moonlight, Weather/Rain/Wind, and Heat Shimmer.  
> **Game-Type Note:** Full scope in 3D exteriors. Top-Down/Isometric replaces full sky domes with Height Fog and Light Function Cloud Shadows; 2D uses layered parallax skies.

---

## 1. Diagnosis & Intervention Matrix (Symptom → Technical Concept → Agent Intervention)

### A. Physical Sky & Atmospheric Scattering

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Sky looks like a flat painted gradient with no natural color shift across day/sunset" | **Physical Sky Atmosphere** | Replace static skyboxes with a physical atmosphere component. Overcast UE5 baseline: `Directional Light = 30,000 lux`, `Skylight 512`, `Atmosphere Height = 120–180`, `Multi-Scattering = 1.5–2`. |
| "Daytime blue or sunset reds feel artificial" | **Rayleigh Scattering** | Small gas-molecule scattering ($\propto 1/\lambda^4$; R~700nm, G~530nm, B~440nm). Balance sunset and clear-sky gradients via Rayleigh scale + `Ozone Absorption` (softens/tints upper sky). |
| "No hazy halo around the sun; air feels like a sterile vacuum" | **Mie Scattering** | Forward scattering from dust/haze/droplets (`Anisotropy ~0.7–0.8`). For hazy/overcast UE5 skies, set `Mie Scattering Scale = 2–4`, tune `Mie Absorption Scale`, and `Mie Exponential Distribution = 2.4–3.5` (0–5 range). |
| "Distant mountains carry the same contrast as foreground trees; zero depth perception" | **Aerial Perspective** | Let atmospheric scattering lift and tint distant silhouettes toward sky/horizon values. Disable `Fast Sky LUT` / `Fast Aerial Perspective` for seamless ground-to-space transitions; fix sky banding with `Sample Count Max = 64` + blue noise dithering. |
| "Need a clean, ultra-cheap sky solution for mobile, 2.5D, or stylized games" | **Sky Dome** | Render a custom procedural gradient or HDRI onto an enclosing sky dome. In Godot 4, write `shader_type sky;` (`EYEDIR`, `LIGHT0_ENERGY`, `LIGHT0_DIRECTION`, `SKY_COORDS`, `TIME`, `use_half_res_pass` / `use_quarter_res_pass`). |

---

### B. Fog Systems & Light Shafts

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Fog doesn't settle in valleys; scene looks uniformly hazy at every altitude" | **Height Fog** | Enable height-falloff fog so valleys and ground levels stay dense while ridges and upper skies remain crisp. |
| "Distance fog cuts off like a wall **or** the night sky glows bright blue" | **Exponential Height Fog** | Use exponential distance + height attenuation. **Hard Rule (UE5):** When `Support Sky Atmosphere Affecting Height Fog` is enabled, set `Fog Inscattering Color` and `Directional Inscattering Color` to **BLACK (`0,0,0`)**—they are additive and ruin night skies if left blue! |
| "Lamps, torches, and windows lack 3D volumetric light beams" | **Volumetric Fog** | Enable 3D light–fog scattering using analytical `Beer's Law` slice integration and `Henyey-Greenstein` phase forward scattering. |
| "Volumetric fog tanks GPU performance or shows chunky banding" | **Froxel Fog** | Use Frostbite-style (Hillaire/Wronski) clip-space 3D froxel grids (`16×16` ~0.9 ms PS4 900p 64 slices; `8×8` <3 ms). UE5 CVar: `r.VolumetricFog.GridPixelSize` (default `8`; lower = sharper/heavier, higher = faster). Clean banding with temporal reprojection (`5%` EMA + jitter) and `IGN`/blue noise dithering. |
| "Missing sunbeams filtering through trees, clouds, or windows" | **God Rays / Light Shafts** | Use Volumetric Fog/raymarched shafts on high budgets; use screen-space radial blur (`Light Shaft Bloom/Occlusion`, RDR2 trick—fades when sun leaves screen) on tight mobile/console budgets. |
| "Sunset/sunrise clouds lack dramatic fan-shaped atmospheric beams" | **Crepuscular Rays** | Pair low-angle golden-hour sunlight with `Volumetric Cloud Shadows` and `Volumetric Fog` scattering, gently raising `Mie Anisotropy`. |

---

### C. Clouds & Night Sky

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Clouds look like flat painted cards you cannot fly or move through" | **Volumetric Clouds** | Use `Perlin-Worley` 3D noise + detail textures, `Beer-Powder` approximation ($\exp(-d)\cdot(1-\exp(-2d))$), and dual-lobe Henyey-Greenstein (silver lining + back-scatter). Control cost via half-res + temporal reprojection. Fix harsh horizon cutoffs in UE5 via `Tracing Max Distance Mode = Distance from Point of View`. |
| "Sunny landscape feels uniformly lit with no sense of drifting sky scale" | **Cloud Shadows** | Enable `Cast Cloud Shadows` on the Directional Light to project drifting cloud shadows across terrain (or use a scrolling Light Function noise mask in stylized/budget games). |
| "Night sky looks like an empty black wall" | **Star Field / Night Sky** | Layer a star field, Milky Way band, and subtle depth gradient into the sky material/dome (masked out as the sun rises). |
| "Night scenes are either unreadable pitch black or look like blue daylight" | **Moonlight** | Drive night lighting with a cool (`~4000–7000K` stylized or `0.1–1 lux` physical moonlight + calibrated Exposure) directional light for crisp yet readable silhouettes. |

---

### D. Weather, Wind & Atmospheric Particles

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Transitions between rain, fog, and sun snap abruptly and feel disconnected" | **Weather System** | Drive atmosphere, fog, wind, and surface wetness from a single centralized controller (`MPC_Weather`). Fill puddles on a separate delayed timeline after initial wetness. |
| "Rain/snow falls through roofs into interiors, or hits the ground without splashes" | **Rain / Snow Particles** | Attach UE5 Niagara `NS_Rain` `~400` units above the player. Kill roof-blocked droplets via `World Static`/`Visibility` collision and spawn impact splashes via persistent IDs. |
| "Trees, grass, cloth, and rain blow in contradictory directions" | **Wind System** | Centralize global wind vector and strength in `MPC_Wind` so foliage WPO, cloth, and Niagara particles read one source of truth. |
| "Interiors or warm scenes look sterile and lack airborne volume" | **Dust / Haze** | Add subtle floating dust motes (low opacity, soft unlit/lit glow) and fine distance haze. |
| "Lava, fire, engine exhaust, or desert asphalt look cold and static" | **Heat Shimmer** | Add a cheap screen-space refraction/distortion particle or post material (`Scene Color` UV offset + panning noise) over heat sources. |

---

## 2. Quick Atmosphere & Froxel Fog Calibration Table

| Parameter / System | Recommended Baseline | Critical Warning |
|---|---|---|
| **Height Fog + Sky Atmosphere** | `Fog Inscattering Color = BLACK`, `Directional Inscattering Color = BLACK` | Additive; leaving blue ruins night skies! |
| **UE5 Overcast Sky Baseline** | `DirLight 30,000 lux`, `Skylight 512`, `Atm. Height 120–180`, `Multi-Scat 1.5–2`, `Mie Scale 2–4` | `Sample Count Max = 64` + blue noise removes banding |
| **Froxel Fog (`GridPixelSize`)** | `16×16` (~0.9 ms PS4 900p 64 slices) · `8×8` (<3 ms, UE5 default `8`) | `IGN` / blue noise + `5%` EMA temporal reprojection |
| **Volumetric Clouds** | Half-Res + Temporal, `Tracing Max Distance = Distance from Point of View` | Eliminates harsh horizon seam; enable `Cast Cloud Shadows` |
| **Dynamic Rain (`NS_Rain`)** | `~400` units above player, `World Static/Visibility` collision + splashes | Sync surface wetness via `MPC_Weather` (`RainWetness`) |

---

## 3. Execution Checklist (Audit & Build)
1. **Night Sky Test:** Drop the sun below the horizon and verify `ExponentialHeightFog` inscattering colors are `(0,0,0)` so the night sky never glows bright blue.
2. **Banding & Budget:** Lock `r.VolumetricFog.GridPixelSize` to target FPS (`8` High / `12–16` Perf).
3. **Centralized Sync:** Confirm wind (`MPC_Wind`) and weather (`MPC_Weather`) share single sources of truth and rain never leaks indoors.
