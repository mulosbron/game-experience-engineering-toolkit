# World Building

> **Owner Agent:** `agents/environment-tech-artist.md`  
> **Scope:** 17 concepts — World Partition / Streaming, Open World Streaming, PCG, Data Layers, Level Instances (and PLA), Landscape Sculpting, Spline Tools, Road Generation, Set Dressing, Environmental Storytelling, Composition, Leading Lines, Value Hierarchy, Color Scripting, Silhouette Readability, Scale Reference, and Clutter / Props.  
> **Game-Type Note:** Composition, Environmental Storytelling, Leading Lines, Value Hierarchy, Color Scripting, and Scale Reference are **mandatory across all 2D / 2.5D / 3D games**. World Partition, Landscape, and PCG apply to 3D open worlds.

---

## 1. Diagnosis & Intervention Matrix (Symptom → Technical Concept → Agent Intervention)

### A. Open World Streaming, Layers & Procedural Construction

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Large open world causes team file conflicts or loads the entire map at once" | **World Partition / Streaming** | Enable Spatial Hash grids (`Cell Size`, `Loading Range`), `Is Spatially Loaded`, and **`One File Per Actor (OFPA)`**. Size UE5 Landscapes via `scripts/landscape_streaming_calc.py` (e.g., 4×4 km → `63×63` quads, `2×2` sections/component, `32×32` components = `1024`, Grid Size `2`). |
| "Zone transitions show black loading screens or stutter when turning" | **Open World Streaming** | Design seamless streaming masks using sightline-breaking corridors/caves, guided camera turns, or dissolve shells. |
| "Hand-placing square kilometers of forests, rocks, or city blocks takes months" | **Procedural Content Generation (PCG)** | UE5.7 (production-ready): `Get Spline Data` → `Spline Sampler` (`Distance` vs `On Interior`, `Unbound`) → `Projection` → **`Difference (Binary)`** to carve roads cleanly through forests/buildings! Combine `Attribute Noise`, `Transform Points`, `Bounds Modifier`, and `PCG Grammar` for modular buildings (keep glass Non-Nanite!). |
| "Forced to duplicate the entire map for day/night, destruction states, or quest variants" | **Data Layers** | Build 3-state `Data Layers` inside one map: **`Unloaded` → `Loaded` (background memory preload without hitching!) → `Activated` (visible)**. |
| "Updating a reused house/room requires manually editing 50 copies across the map" | **Level Instances** | Use **`Level Instance`** for editable prefab containers (supports Blueprints/unique materials), or **`Packed Level Actor (PLA)`** for static-mesh-only clusters compiled into low-draw-call ISM Blueprints. |

---

### B. Terrain Sculpting & Spline Tools

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Terrain looks like smooth plastic hills with no natural ridges, valleys, or riverbeds" | **Landscape Sculpting** | Lock scale with `scripts/landscape_streaming_calc.py`; block out macro silhouettes (ridges/valleys) first, then carve erosion and riverbeds. Blend layers organically via `LB_HeightBlend`. |
| "Aligning fences, cables, train tracks, or riverbeds piece by piece is painfully slow" | **Spline Tools** | Automate curve placement: UE5 `Spline Mesh Component` + PCG `Spline Sampler`; **Unity 2022+ `Splines`**: `Spline Instantiate`, `Spline Animate`, `Spline Extrude`. |
| "Roads clip into or float above terrain with no curbs or shoulder transitions" | **Road Generation** | Connect splines to automatic terrain-deformation layers, strip overlapping foliage with `PCG Difference`, and add curbs/shoulders/decal blends. |

---

### C. Set Dressing, Storytelling & Visual Composition

| User Complaint / Scene Symptom | Technical Concept | Agent Intervention |
|---|---|---|
| "Modular rooms and streets are assembled, but spaces feel sterile and empty" | **Set Dressing** | Cluster props in Large → Medium → Small passes; hide floor/wall seams with skirt meshes, rugs, and rubble piles. Favor asymmetry, **odd-number groupings (3, 5)**, and a `~60%` dense / `40%` visual **Rest Areas** ratio. |
| "Spaces feel like furniture showrooms with no sense of lived history" | **Environmental Storytelling** | Apply Rockstar/Elden Ring principles — **Mimesis** (behavioral traces, identity markers, mood modifiers, real-world affordances) and **Semiotics** (icon / index / symbol) across Primary/Secondary/Tertiary reads. |
| "Players enter a room or street and don't know where to look or go" | **Composition** | Anchor scenes with framing, clear **Landmarks** (towers/beacons), and distinct foreground / midground / background depth layers. |
| "Players get lost constantly without giant HUD arrows" | **Leading Lines** | Aim road curves, cables, railings, pipes, canals, and light shafts toward the objective axis. |
| "Characters, doors, or interactables vanish into background noise" | **Value Hierarchy** | Compress background contrast/value range while reserving high tonal contrast for gameplay focal points. |
| "Every level looks visually identical with no emotional arc" | **Color Scripting** | Plan per-chapter palettes using the **Color Proportion Pyramid** (`70%` neutral/base, `20%` secondary, `10%` accent). |
| "Buildings, gates, and hazards blend together at distance or in fog" | **Silhouette Readability** | Establish bold, unmistakable outer shapes (Primary Read) before micro-detail; test roofs, towers, and doorways against sky/fog. |
| "Massive castles feel tiny **or** characters look like dwarves next to chairs/doors" | **Scale Reference** | Place familiar human-scale anchors (doors, chairs, stairs, barrels). **Ergonomic TPS trick:** slightly widen/deepen chairs and doors to prevent "mini-me" distortion while keeping **seat height strictly 1:1**! |
| "Tables, shelves, and alleys feel bare and unlived-in" | **Clutter / Props** | Add grouped everyday props (cups, books, crates, debris); name variants **alphabetically (`_A`, `_B`, `_C`)** rather than numerically, and batch via `ISM` or `Packed Level Actors`. |

---

## 2. Quick World Architecture & Composition Calibration Table

| Topic / System | Reference Value / Rule | Execution Note |
|---|---|---|
| **UE5 4×4 km Landscape** | `63×63 quads`, `2×2 sections`, `32×32 comps (1024)`, Grid Size `2` | Auto-calculate via `scripts/landscape_streaming_calc.py` |
| **Data Layers (3 States)** | `Unloaded` → `Loaded` (background preload) → `Activated` (visible) | Zero-hitch phase/quest switching |
| **Prefab Selection** | Editable/BP: `Level Instance` · Low Draw Call: **`Packed Level Actor (PLA)`** | PLA compiles static meshes into ISM Blueprints |
| **PCG Road Clearing** | `Get Spline Data` → `Spline Sampler` → `Projection` → **`Difference (Binary)`** | Automatically clears trees/buildings off roads |
| **Color & Density Balance** | **Color Proportion Pyramid:** `70%` neutral / `20%` secondary / `10%` accent | **Rest Areas:** `60%` dense / `40%` visual rest |
| **Ergonomic Scale (TPS)** | Slightly wider/deeper doors & chairs, **seat height `1:1`** | Prevents "mini-me" look and camera snagging |

---

## 3. Execution Checklist (Audit & Build)
1. **Greybox & Scale Lock:** Validate human scale (`Scale Reference`), door/corridor clearances, and `Landmark` / `Leading Lines` sightlines before set dressing.
2. **Storytelling & Clustering:** Dress spaces with `Large → Medium → Small` odd-number clusters (`3, 5`), **Mimesis** traces, and **Semiotics**; name variants `_A`, `_B`, `_C`.
3. **Streaming & Collaboration:** Sign off `OFPA`, `World Partition`, `Data Layers`, and `HLOD` budgets with `agents/performance-qa-auditor.md`.
