# LookDev & Lighting Game-Type Filter Matrix

`agents/lookdev-lighting-director.md` runs every game's **Dimension (2D / 2.5D / 3D)**, **Camera / Genre**, and **Platform** profile through these matrices before recommending technologies or running audits.

**Legend:**
- `✅ MANDATORY / CORE` — Directly defines visual quality for this profile; must be planned.
- `🟡 CONDITIONAL` — Include if art style, platform, or budget supports it.
- `❌ DO NOT USE / SKIP` — Unnecessary, visually harmful, or wasteful for this profile.

---

## 1. Dimension Matrix (LookDev & Lighting)

| Technology / Category | 2D (Hollow Knight, Celeste, Stardew) | 2.5D (Inside, Ori, Octopath, Diablo) | 3D (AAA / Indie 3D) |
|---|---|---|---|
| **2D / Sprite Lighting & Normal Maps** | ✅ (If stylized lighting is used) | 🟡 (HD-2D / hybrid) | ❌ |
| **Global Illumination (Baked / Probes / Lumen / DDGI)** | ❌ | 🟡 (Baked + Light Probes / light SSGI) | ✅ (Baked, DDGI, or Lumen per platform) |
| **Physically Based Light Units (Lux/Lumens/EV100)** | ❌ (Artistic brightness) | 🟡 (If 3D-lit scene) | ✅ |
| **Cascaded / Virtual Shadow Maps (CSM / VSM)** | ❌ | 🟡 (Tight-frustum CSM / PCF) | ✅ (CSM or UE5 VSM) |
| **Contact Shadows & Capsule Shadows** | ❌ (Use 2D blob/drop shadow) | ✅ (Grounds characters cleanly) | ✅ |
| **Ambient Occlusion (SSAO / GTAO / Baked AO)** | ❌ | ✅ (Baked AO + GTAO) | ✅ (GTAO / DFAO / RTAO) |
| **Screen-Space Reflections (SSR) & Reflection Probes** | ❌ (2D planar flip/shader) | 🟡 (Planar or simple Probe for water/floors) | ✅ (Hybrid: SSR + Box-Projected Probes) |
| **Hardware Ray Tracing & Path Tracing** | ❌ | ❌ (Unless dedicated RT showcase) | 🟡 (High-End PC / Current-Gen only) |
| **HDR Rendering & Tone Mapping (ACES / AgX)** | 🟡 (Recommended for Bloom & bright VFX) | ✅ | ✅ |
| **Bloom, Vignette, Color Grading, White Balance** | ✅ (Clean, restrained) | ✅ | ✅ |
| **Depth of Field (DoF) & Physical Camera** | ❌ (Use parallax depth) | ✅ (Tilt-shift / foreground-background separation) | ✅ |
| **Motion Blur** | ❌ (Smear frames / animation) | 🟡 (Ultra-subtle Per-Object only) | 🟡 (Per-Object ON, Camera MB OFF) |
| **Anti-Aliasing** | ❌ Pixel Art: OFF (Nearest) / ✅ Vector-HD 2D: MSAA | ✅ MSAA (Forward) or sharp TSR/SMAA | ✅ TSR / DLAA / TAA (Deferred) or 4× MSAA (Forward+) |
| **Upscaling (DLSS / FSR / XeSS / TSR)** | ❌ | 🟡 (Heavy 3D-lit 2.5D) | ✅ |
| **Frame Generation** | ❌ | ❌ | 🟡 (Single-player 3D at `>= 60 FPS` base only) |

---

## 2. Camera & Genre Modifiers

| Camera / Genre | Priority LookDev Focus | Avoid |
|---|---|---|
| **FPS (First-Person)** | `Physical Camera` (accurate FOV & sensor); `Contact Shadows` (weapon/hand/prop grounding); low-latency AA (DLAA / sharp TSR / 4× MSAA); optional `Per-Object Motion Blur`; `Local Exposure` for indoor-outdoor transitions | **Frame Generation** in competitive FPS (adds latency); heavy `TAA` smear & `Camera Motion Blur`; excessive `Chromatic Aberration` / `Lens Flare` obscuring targets |
| **TPS (Third-Person)** | Subtle `Rim Light` / `Three-Point Lighting` for character readability; `Contact Shadows` + `Capsule Shadows` to ground feet; stable `CSM` cascade blending or `VSM`; rich `Hybrid Reflections` (armor, wet ground) | Losing character silhouette in shadow (fix with Local Exposure + Rim Light); harsh `SSR` edge cutoffs without Probe fallback |
| **Top-Down / Isometric** | **Value Hierarchy** and silhouette readability; tight fixed-angle `Shadow Frustum` (razor-sharp shadows); `Motivated Lighting` (torches, spells, lamps); `Bounce Card` or low-angle `Fill Light` (`Specular Scale = 0`) | Wasting budget on far-distance `Sky Light` / sky / distant CSM cascades; heavy `Depth of Field` blurring gameplay space; `Volumetric` or `Path Tracing` budget waste |
| **Platformer (2D / 2.5D / 3D)** | Clear **luminance/contrast separation** between playable foreground and background; clean `Bloom`, `Color Grading`, subtle `Vignette` in 2D; ghost-free AA and crisp landing drop-shadows in 3D | `TAA` ghosting/smearing during fast character movement; overly dark shadows or heavy `Vignette` hiding ledge edges |
| **VR (Virtual Reality)** | **Forward / Forward+ Pipeline + 4× MSAA** (sharpest image, zero temporal blur); `Baked GI` + `Light Probes` + `Specular AA` (eliminates shimmer); locked 90 / 120 FPS (never drop to reprojection) | `TAA`, `Motion Blur`, `Chromatic Aberration`, `Lens Distortion`, `Camera Shake` (causes motion sickness); heavy `Screen-Space` effects causing stereo eye mismatch (SSR, SSAO) |
| **Racing / Cockpit Sim** | High-quality `Planar` / `RT` or fast `Dynamic Cubemap` reflections (car paint/mirrors); `Specular AA` (stops asphalt/metal shimmer); `EV100` & `Local Exposure` (tunnel entry/exit); controlled wheel `Per-Object Motion Blur` | Slow `Auto-Exposure` blinding tunnel exits; low-res `SSR` breaking across wet track reflections |

---

## 3. Platform & Performance Tier Filter

| Target Platform | Default GI | Default Shadows | Default Reflections | Default AA / Upscaling |
|---|---|---|---|---|
| **High-End PC (RTX 4070+ / RX 7800+)** | Lumen HWRT / DDGI / Path Tracing (optional) | VSM / PCSS / RT Shadows | Hybrid (SSR + HWRT / Lumen Hit Lighting) | DLAA / DLSS Quality (Transformer) / TSR / FSR 4 |
| **Current-Gen Console (PS5 / XSX) — 60 FPS** | Lumen SWRT (`~3.7 ms`) or DDGI | VSM (tight page budget) or CSM + Contact Shadows | Hybrid (Hi-Z SSR + Box-Projected Probes) | TSR + Dynamic Resolution (`1080p–1440p → 4K`) |
| **Mid-Range PC / Steam Deck / Handheld** | Baked GI + Light Probes or low-ray Lumen (`1/8 ray/px`) | CSM (3 cascades, `1024–2048`) + PCF + Contact Shadows | Box-Projected Probes + budget SSR | TSR (`66%`) / XeSS / FSR 2–3 + Dynamic Res |
| **Mobile (iOS / Android)** | Baked Lightmaps + Light Probes (SH) | Baked + 1–2 Cascade CSM (hero character/sun only) | Baked Reflection Probes (`256–512`) | MSAA 2×/4× (Forward) or FXAA/SMAA |
