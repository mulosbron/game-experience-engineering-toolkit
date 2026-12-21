> Part of the [hit-feedback](hit-feedback.md) module. Its scripts are in `scripts/`; engine templates, presets and prompts are the `tools/hit-feedback-*` files.
# Hit Feedback Integrator in 2D

Add eight synchronized combat reactions plus a killing-blow climax behind a single `hit()` function so 2D attacks feel heavy rather than weightless.

## When to Use

- The user says attacks in their 2D game "feel like nothing" or lack impact/juice.
- The user wants hit stop, hit flash, knockback, screen shake, hit particles, impact sparks, slash trails, damage numbers, or killing-blow slow motion.
- The user wants a centralized, data-driven hit feedback manager integrated into existing Godot, Unity, or custom 2D combat code.

## Core Architecture Rules

1. **Single entry point**: Wire all reactions behind one call triggered on the exact tick the weapon connects: `hit(attacker, target, sprite, contact_point, direction, damage, is_kill)`.
2. **Fixed-tick counters**: Drive every effect from fixed physics ticks counted from the hit or from the end of the freeze.
3. **Selective freeze**: Freeze only the two fighters during hit stop. Keep flash, impact spark, slash trail, screen shake, and damage numbers running through the freeze so it reads as impact rather than lag.
4. **Post-freeze release**: Trigger knockback, particle burst, trail shrink, and killing-blow slow-mo on the first tick after hit stop ends (`age == stop + 1`).
5. **Every value is a setting**: Expose every duration, distance, and count as a configurable parameter. Setting any value to `0` must cleanly disable that effect.

## Workflow Steps

### Step 1: Audit the Existing Project Before Writing Code

Inspect the repository first and identify:

- Engine, language, and fixed-step physics tick rate (default baseline assumes 60 ticks/s).
- Reference viewport resolution and typical character sprite height (baseline assumes 320x180 px with 50-70 px sprites).
- Exact place where melee or projectile contact is detected. If no hit detection exists yet, ask the user before inventing one.
- How enemies move, collide with walls, and get removed on death.
- How the active 2D camera manages offsets or follow smoothing.
- Whether the game has distinct light/multi-hit vs. heavy attacks (ask the user which attacks should use shorter freeze ticks).

Preserve the project's existing damage formulas, movement speeds, and animations.

### Step 2: Scale Baseline Numbers to the Project

Load `references/hit-feedback-spec.md` for all baseline formulas and tick counts, or run `scripts/hit_feel_scaler.py` with the project's sprite height and tick rate to generate scaled values.

### Step 3: Implement Using the Target Engine Adapter

Load `references/engine-adapters.md` to choose the right implementation pattern:

- **Godot 4**: Start from `tools/hit-feedback-hit_feel.gd` (or `tools/hit-feedback-hit_feel_multi_hit.gd` if overlapping hits can occur) and `tools/hit-feedback-hit_flash.gdshader`. Set `process_physics_priority = -100` so the manager ticks before fighters.
- **Unity**: Start from `tools/hit-feedback-HitFeelManager.cs` and `tools/hit-feedback-HitFlash.shader`. Disable fighter scripts and set `Animator.speed = 0` rather than setting `Time.timeScale = 0`.
- **Custom Engine**: Mirror `scripts/hit_feel_reference.py` and skip fighter update calls while their per-fighter freeze counter is greater than zero.

### Step 4: Guard Against Common Pitfalls

Review `references/pitfalls-checklist.md` before finalizing:

- Never freeze with global time scale 0.
- Never fake hit flash with color tint or `modulate` (use a pure-white alpha-preserving shader).
- Always round camera shake to whole pixels and add to (never overwrite) existing camera offsets, returning to exact `(0, 0)` delta at rest.
- Always apply knockback with wall collision and prevent enemy AI movement from fighting the push during knockback ticks.
- Never scale pixel-art sprites for squash and stretch.
- Defer target deletion until after hit stop ends, and guard all later ticks against freed instances.
- Use a per-fighter freeze counter if two hits can overlap during one freeze.

### Step 5: Verify Frame-by-Frame Behavior

Run or generate a tick-counting automated test (or a debug dummy scene if automated ticking is unavailable) using the `2d-hit-feedback-tester` skill. Confirm all 8 acceptance criteria, then report the final parameter values used and where the user can tweak them.
