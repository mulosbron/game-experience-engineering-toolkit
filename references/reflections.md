# Reflections

> **Owner Agent:** `agents/lookdev-lighting-director.md`  
> **Scope:** 13 concepts — Hybrid reflection stack (SSR, Hi-Z SSR, Stochastic SSR, Reflection Probes/Captures, Box-Projected Cubemaps, Planar, Ray-Traced), physical surface response (Glossy, Fresnel, Specular Highlights), and Specular Anti-Aliasing.  
> **Game-Type Note:** The Hybrid Reflection Stack is standard in 3D. In 2.5D, targeted Probes or Planar reflections for water/floors suffice. Do not use 3D SSR/Cubemaps in 2D (use 2D flipped-screen or shader reflections).

---

## 1. Diagnosis & Intervention Matrix (Symptom → Technical Concept → Agent Intervention)

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Wet floors or polished marble don't reflect nearby objects and look like plastic" | **Screen-Space Reflections (SSR)**, **Hi-Z SSR** | Enable **SSR** over the G-Buffer depth/color. Prefer hierarchical depth-pyramid **Hi-Z SSR** over linear ray-marching (`~1–2.5 ms` @ 1080p, `~3.5–6 ms` @ 4K). Solves 60–80% of on-screen contact reflections; set `Roughness Cutoff ≈ 0.6` so matte surfaces don't waste rays. |
| "Reflections turn black when looking down or when objects leave screen edges" | **Reflection Probes**, **Reflection Captures**, **Hybrid Reflections (SSR + RT Fallback)** | Never ship SSR alone! Layer hierarchical **Reflection Probes / Reflection Captures** underneath (or **Hybrid Reflections: SSR + RT Fallback** on HWRT targets). Hierarchy: Broad → Medium (room) → Targeted (corner/counter); smaller radii override larger ones. |
| "Indoor reflections slide incorrectly as the camera moves" | **Box-Projected / Parallax-Corrected Cubemaps** | Replace infinite-distance spherical cubemaps with room-fitted **Box-Projected / Parallax-Corrected Cubemaps** (`~0.1 ms`). In UE, sphere falloff is full up to 60% and blends over 60–100%; place probes at eye height (`~1.7–2.0 m`) at `512–1024` resolution. In Unity, pair Probes with matching `Proxy Volumes` and enable `Distance-Based Roughness`. |
| "Bathroom mirrors, glass storefronts, or calm lakes break under SSR" | **Planar Reflections** | Reserve **Planar Reflections** strictly for hero flat mirrors and calm water surfaces (re-renders the scene inverted—expensive, never place on every floor). In UE, enable `Support global clip plane for Planar Reflections`. |
| "Curved car paint, glass, and off-screen geometry need accurate reflections" | **Ray-Traced Reflections** | Enable **Ray-Traced Reflections** on HWRT profiles (or UE5 Lumen Hit Lighting). Control cost with `r.Lumen.Reflections.MaxRoughnessToTrace` (`0.2–0.4`) and disable foliage tracing via `r.Lumen.Reflections.MaxRoughnessToTraceForFoliage 0`. |
| "Semi-rough surfaces (roughness 0.2–0.5) look unnaturally mirror-sharp in SSR" | **Stochastic SSR**, **Glossy Reflections** | Use **Stochastic SSR** sampling the GGX lobe + temporal filtering so **Glossy Reflections** stay crisp at contact and naturally blur with reflection distance. |
| "Surfaces never catch grazing reflections and look like flat matte plastic" | **Fresnel** | Verify **Schlick Fresnel** is intact in the PBR shader; every dielectric surface (water, wood, stone, plastic) becomes strongly reflective at grazing angles. |
| "Light highlights look weak, chalky, or energy-inconsistent" | **Specular Highlights** | Use a physical **GGX microfacet BRDF** ($D \cdot F \cdot G / 4(n \cdot l)(n \cdot v)$) and confirm roughness textures are sampled in linear space (`sRGB = False`). Set `Specular Scale = 0` on fake fill lights. |
| "Distant metal edges, wet asphalt, or bumpy normals sparkle with flickering white pixels (fireflies)" | **Specular Anti-Aliasing** | Enable **Specular Anti-Aliasing** (Toksvig / Kaplanyan / Valve normal-variance clamping) to dynamically raise the roughness floor where normal/geometry curvature varies rapidly. Eliminates specular shimmer in both MSAA and TAA/TSR pipelines. |

---

## 2. Production Standard: 4-Layer Hybrid Reflection Stack

Layer reflections in this order when building a new 3D game:

1. **Layer 1 — Screen-Space Contact (`Hi-Z SSR / Stochastic SSR`):** Instant contact reflections on `Roughness <= 0.6` surfaces (`~1–2.5 ms` @ 1080p).
2. **Layer 2 — Safe Fallback (`Box-Projected Reflection Probes`):** Seamless off-screen, back-face, and rough-surface coverage at `~0.1 ms`.
   - *Placement Rule:* Broad (world/exterior) → Medium (room/corridor) → Targeted (glossy counter/puddle). Height `1.7–2.0 m`, resolution `512–1024`.
3. **Layer 3 — Hero / High-End Tier (`Planar` or `RT Reflections`):** Planar strictly for flat hero mirrors/calm water; `SSR + RT Fallback` or `Lumen Hit Lighting` on High-End PC/Console.
4. **Layer 4 — Cleanup (`Specular Anti-Aliasing` + `Specular Occlusion`):** Eliminate sparkling fireflies (Specular AA) and glowing reflections inside dark corners (Specular Occlusion).
