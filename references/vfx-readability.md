# VFX Readability and Art Direction

> **Parent Agent:** `agents/gameplay-feel-vfx.md`

How to decide what an effect should look like before building it: what the player must see first, how loud it may be, which colors it uses, how its edge matches the hit area and how it moves through time. For particle budgets and engine settings use [vfx-and-physics](vfx-and-physics.md); for hit stop and shake use [hit-feedback](hit-feedback.md).

**Source.** The rules are summarized from the *League of Legends VFX Style Guide* (Riot Games VFX discipline, 2017). It was written for a stylized, top-down, competitive game. Items marked **(toolkit)** are additions of this toolkit, not claims from the guide.

## Goals in Priority Order

Make gameplay clear, keep clutter low, express the character's theme, then surprise the player. When two goals conflict, the earlier one wins. **(toolkit)** The guide lists these four goals; ranking them is our reading.

## Primary and Secondary Elements

Every effect has one primary element: the part that tells the player what to do. Everything else is secondary and supports theme.

| Property | Primary | Secondary |
|---|---|---|
| Value | High range, strong contrast | Lower range |
| Silhouette | Clear | Blurry |
| Shape | Strong | Simple, small |
| Opacity | High | Low |
| Movement | Intense | Subtle |
| Color | Focused | May use more hues and a wider saturation range |

Ask what the player has to react to. For a delayed blast around a character the answer is the radius, so the border is primary and the energy inside it is secondary. For a projectile it is the head, and the trail is secondary.

## Importance Tiers

Loudness follows gameplay impact. If a basic attack is as loud as an ultimate, the player misreads the fight and the ultimate feels weak.

| Tier | Treatment |
|---|---|
| `idle` | Low opacity, blurry shapes, subtle movement |
| `basic` | Small |
| `defensive` | Low saturation, low opacity, blurry shapes, subtle movement |
| `damage` | High saturation, high opacity, clear silhouette |
| `game_changer` | As damage, plus high value range and intense movement |
| `ultimate` | Highest saturation, opacity and value range, large, impactful animation |

Assign tiers to the whole ability list first, then design. Set the ultimate's level and work down, so there is headroom left.

## Hit Area Accuracy

- The visible edge matches the real hit area. Both errors hurt: a blast drawn at half its radius hits players who looked safe, and a wave drawn wider than its hitbox appears to connect and does nothing.
- Mark the boundary, even with a faint ring, and let the blast reach it.
- Draw area shapes at ground level. Tall sprites shift against the ground under an angled camera.
- Thin stray sparks may cross the edge. Bright, opaque mass may not. **(toolkit)**

## Value

The guide draws bands per discipline without printing numbers. These are read off its diagrams, so treat them as approximate:

| Layer | Value | Saturation |
|---|---|---|
| UI | 92 to 100% | 93 to 100% |
| Character | 5 to 58% | 6 to 73% |
| Environment | 9 to 45% | 10 to 45% |
| VFX | 2 to 94% | 4 to 94% |

VFX spans nearly the whole range but stays off the ends, because 0% and 100% read as environment or UI. In the guide's grayscale example the effect swatches measure about 91, 69 and 33%, against 39, 27 and 13% for the ground.

- Check every effect in grayscale over the real background. If the focus disappears, fix value before touching hue.
- Push value toward the center of the effect or the point of most damage.
- A simple glow makes an effect feel magical and helps show motion, direction and duration.
- A dark backing behind a bright effect raises contrast. Use it rarely, since it fights with other effects in a crowd.
- Bright maps invert the problem: snow or sand needs darker, more saturated effects. **(toolkit)**

## Color

- An effect uses a higher and wider value and saturation range than the character casting it, built from the character's own hues.
- Prefer analogous hues. If two complementary hues appear, one must be secondary: desaturated and low in opacity. Two loud opposites compete even at different values.
- Palette structure in the guide: one hue covers about half, a support covers a quarter, and small dark and bright accents take the rest. Twelve sampled starting palettes are in `tools/vfx-readability-palettes.json`. Shift them to suit your game instead of copying them.
- Ally indicators run cyan to blue to violet. Enemy indicators run pink to red to orange. Keep these hues out of neutral area markers.
- Never let team color be the only cue. Add a shape, pattern or edge difference for color-blind players. **(toolkit)**

## Shape and Texture

- Hand-painted textures with concise detail, mixing soft and sharp edges. Photographic fire or smoke adds noise in a stylized game. In a photoreal game keep the silhouette rule and drop the hand-painted one. **(toolkit)**
- Simple shapes with a wide value range beat detailed shapes. If you cannot tell which way it moves from one frame, remove detail.
- Build motion into the shape: directional blur, taper or stretch along velocity. Fast sprites without it look like dropped frames.
- In pixel art use smear frames and stretched sprites in place of blur. **(toolkit)**

## Timing

| Phase | Purpose | Treatment |
|---|---|---|
| Anticipation | Warns and shows time left | Color or value ramp, filling indicator |
| Main | The gameplay event | Peak value, saturation, opacity and size |
| Dissipation | Lets the eye leave | Behaves as secondary: lower value, saturation and opacity |

- Every effect has anticipation and dissipation. For instant attacks a one or two frame flash is enough; never delay input to make room for it. **(toolkit)**
- When an area charges up, make the indicator itself the timer.
- Move with a fast start and slow finish. Linear motion makes a blast look weak.
- Fade energy by changing value, hue, saturation, opacity or size, not opacity alone.
- Keep linger short, and leave some transparency even at the peak so other effects show through.
- Respect the material: paper drifts under gravity, embers rise, wind flows in streaks.

If a danger zone stays active, its boundary must stay visible until the damage ends. Only the decoration fades early. **(toolkit)**

## Workflow

1. List all abilities with tier, hit shape, hit size and phase times taken from the game data.
2. Name the primary element of each in one sentence.
3. Block it in grayscale: boundary, focus, phases. Test over the darkest and brightest map areas.
4. Add color, then secondary detail, then glow.
5. Audit the list, then a rendered frame.
6. Test the busiest realistic fight. When it is noisy, cut secondary elements first, then linger, then the size of low tiers.

## Audit Commands

Describe the kit as in `tools/vfx-readability-example_kit.json`:

```bash
python scripts/vfx_readability_audit.py kit tools/vfx-readability-example_kit.json
python scripts/vfx_readability_audit.py palette frost
```

Then capture the same frame with and without the effect, and pass the hit area in screen pixels:

```bash
python scripts/vfx_readability_audit.py frame --effect fx.png --clean clean.png --hit ellipse:640,400,180,110
```

`frame` reports contrast, clipped pixels, effect mass outside the hit area and how much of the boundary is drawn. Freeze everything else in the scene, or its movement is counted as part of the effect. Its boundary check suits area effects, not projectiles.

The limits in the script are toolkit defaults. Passing means no rule was broken; it does not mean the effect looks good. Look at the frame.

## Symptom Table

| Symptom | Likely cause | Fix |
|---|---|---|
| "I died outside the circle" | Visual smaller than the hit area | Match extents, add a ring |
| "It hit them but did nothing" | Visual larger than the hit area | Trim the opaque mass to the edge |
| Fights are unreadable | Low tiers too loud, long linger | Lower opacity and saturation, shorten dissipation |
| Ultimate feels weak | No headroom above basic attacks | Quiet the lower tiers before adding more particles |
| Effect vanishes on some maps | Value matches the ground | Bright center, dark backing in moderation |
| Effect looks like UI | Pure white or full saturation | Pull below about 94% |
| Projectile seems to stutter | No blur or stretch | Directional shape along velocity |
| Blast looks flat | Linear easing, uniform value | Fast start, slow finish, hot center |
