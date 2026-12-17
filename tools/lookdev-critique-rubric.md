# Screenshot & Scene Critique Rubric (LookDev & Lighting Audit)

Used by `agents/lookdev-lighting-director.md` in **Mode A (Audit Existing Game)** to systematically score a screenshot, video frame, or scene description and output the top 3 prioritized fixes.

> **Prerequisite:** Verify the game profile via `tools/lookdev-game-type-filter.md` before scoring. Mark out-of-scope criteria as `N/A` and exclude them from the total score.

---

## 1. 10-Point LookDev & Lighting Rubric (0–10 per Criterion)

| # | Criterion | 0–3 (Critical Defect) | 4–6 (Mediocre / Artificial) | 7–10 (Production Quality) | Reference |
|---|---|---|---|---|---|
| **1** | **Value Hierarchy & Focus** | Uniform brightness or muddy gray everywhere; the eye has no focal anchor. | Primary focus exists, but foreground/background contrast is weak. | Eye locks instantly onto the target/character; clear foreground–midground–background tonal separation. | `lighting.md` |
| **2** | **Physical Lighting & Color Temp (PBL & Kelvin)** | Unmotivated lights, arbitrary colors, broken sun-to-interior ratio. | Primary direction is sensible, but indirect bounce or Kelvin balance feels artificial. | Coherent Practical/Motivated lights; realistic warm–cool contrast and physical Lux/Lumens ratios. | `lighting.md` |
| **3** | **Indirect Light & Color Bleeding (GI)** | Pitch-black or flat gray shadows; zero bounce ("plastic/dated look"). | Basic Sky Light present, but indoor light leaks or muted bounces occur. | Natural multi-bounce GI, gentle color bleeding, zero light leaking. | `lighting.md` |
| **4** | **Grounding & Contact Shadows** | Objects and characters float (Peter Panning); small props lack grounding shadows. | Main shadows exist, but feet/corners/foliage feel detached or show shadow acne. | Contact Shadows, Capsule Shadows, and calibrated Slope Bias plant every object firmly. | `shadows-and-occlusion.md` |
| **5** | **Shadow Softness & AO Quality** | All shadows razor-sharp or uniformly blurry; AO produces dark halos around silhouettes. | PCF/SSAO works, but lacks contact hardening or fine-geometry AO. | Distance-softening shadows (VSM/PCSS) + GTAO/RTAO for clean crevice depth and specular occlusion. | `shadows-and-occlusion.md` |
| **6** | **Reflection Continuity & Fresnel** | Metal/water/glass looks plastic or black; SSR drops to black voids at screen edges; shimmering highlights. | SSR + Probes exist, but parallax slides or roughness thresholds mismatch. | Seamless Hybrid reflections (SSR + Box-Projected Probes / RT), accurate Schlick Fresnel, clean Specular AA. | `reflections.md` |
| **7** | **Exposure & Dynamic Range (HDR / EV100 / Local Exposure)** | Bright windows/skies clip to flat white; dark rooms collapse to black; camera rotation pumps brightness wildly. | Auto-exposure works, but adaptation speed or contrast ratio feels jarring. | Calibrated EV100, controlled Eye Adaptation, and Local Exposure preserving both window and shadow detail. | `post-processing-and-camera.md` |
| **8** | **Tone Mapping & Color Grading** | 8-bit sky banding; neon/fire clips into ugly yellow/white; over-saturated filter. | ACES works, but blacks crush slightly or 1D LUT breaks across displays. | Clean ACES/AgX roll-off, uncrushed blacks, balanced Lift-Gamma-Gain, consistent white balance. | `post-processing-and-camera.md` |
| **9** | **Camera & Optical Dosage (Lens, Bloom, DoF, MB)** | Overblown Bloom (everything glows), heavy Chromatic Aberration, nauseating Camera Motion Blur. | Effects exist, but overpower scene scale or gameplay genre (e.g., FPS). | Physical camera parameters (f-stop, focal length) dialed in; tasteful, purposeful Bloom/Vignette/DoF. | `post-processing-and-camera.md` |
| **10** | **Edge Clarity & Temporal Stability (AA & Upscaling)** | Oil-painting TAA smear, long ghosting trails on moving objects, or shimmering thin wires. | Acceptable clarity, but high-contrast edges/grass still shimmer in motion. | Crisp edges, clean motion vectors (zero ghosting), genre-appropriate AA (TSR/DLAA/4× MSAA), stable upscaling. | `anti-aliasing-and-upscaling.md` |

---

## 2. Standard Audit Output Template

```markdown
### Game Profile Summary
- **Genre & Dimension:** [e.g., 3D TPS, Semi-Stylized]
- **Engine & Target:** [e.g., Unreal Engine 5, PS5 / 60 FPS (16.66 ms)]

### LookDev Score: [X / 100] (Average of applicable criteria)
- **Strengths:** [Up to 2 concise bullets]
- **Primary Visual Bottlenecks:** [Up to 3 concise bullets — lowest-scoring criteria]

### Top 3 Prioritized Interventions (Highest Impact → Lowest Cost)

#### 1. [Intervention Title — e.g., Restoring Character & Prop Contact Grounding]
- **Scene Symptom:** [What looks wrong on screen?]
- **Technical Root Cause:** [Concept from reference — e.g., Constant Depth Bias → Peter Panning + Contact Shadows OFF]
- **Engine-Specific Action:** [Exact setting path, parameter value, and CVar if applicable]
- **Estimated Impact:** Visual [High/Medium] | Performance [`+X.X ms` or `0 ms`]
- **Verification:** [Which debug view confirms the fix?]

#### 2. [Intervention Title]
...

#### 3. [Intervention Title]
...
```

---

## 3. Instant Red Flags (Catch Immediately)
- Sky color banding → 16-bit float HDR disabled or missing Film Grain/Dither.
- Bright neon/fire skewing to ugly pink/yellow → ACES gamut clipping → switch to **AgX** or balance emissive intensity.
- Character melting into dark floor → Missing `Capsule Shadows` + subtle `Rim Light`.
- Trails behind moving grass/water/particles → `Output Velocity` (Motion Vectors) disabled on material.
- 15 fake Point Lights stuffed into a dark room → Delete them all; use `Local Exposure` + proper Skylight/GI.
