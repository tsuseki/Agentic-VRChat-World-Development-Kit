# perf-optimizer

A real part-off table, from a Japanese garden world. One standing spot, play mode, one part switched off at a time. Baseline: 148 estimated in-game FPS.

| Part switched off | Estimated FPS with it off | Cost in FPS |
|---|---|---|
| every drawn part and the terrain (the floor) | 363 | +214 |
| both reflection probes | 183 | +35 |
| sasa (dwarf bamboo) ground cover (758 renderers) | 162 | +19 |
| understorey and shrubs | 158 | +16 |
| the north-west hill (1,155 renderers) | 155 | +11 |
| bamboo (1,323 renderers) | 153 | +9 ~ |
| physics | 152 | +4 ~ |

`~` marks a difference inside the measurement noise. The table showed that two reflection probes cost more than any planting.

The perf-optimizer measures where a world's frame time goes, then applies reversible fixes. Its first deliverable on every run is the part-off table: what each part of the world costs.

## When it runs

D.2, after lighting. Also for any "the world is laggy" report.

For "it got slower since X" it builds the world at the old commit as a temporary scene, measures old against now back to back at the worst view, and bisects the commits between them until every lost FPS sits on a change.

## What you give it

The orchestrator passes:

1. the project and scene,
2. the `WORLD.md` path,
3. player viewpoints, or the spawn,
4. a target budget, if different from the defaults below,
5. the scope: measure-only, or measure and fix.

## Default budgets

Per player viewpoint, measured in play mode. The owner may override them for one world.

| Metric | Budget |
|---|---|
| Visible triangles | ≤ 3 M |
| `Camera.Render` CPU | ≤ 4 ms |
| GPU frame | ≤ 8 ms |
| Draw calls | ≤ 1000 (≤ 500 preferred) |
| Texture VRAM estimate | ≤ 400 MB |
| Upload size | ≤ 200 MB |

**The world still has to look nice.** That outranks the texture and upload budgets. A budget that needs a visible loss is reported to the owner as a tradeoff and left unapplied.

An Android or iOS build has its own budgets table in the `vrchat-android-worlds` skill.

## Rule 0: measure before fixing

Guesses about what is slow have been backwards. So before any fix, bake or bisect:

- one pose, the worst standing spot,
- one part switched off at a time, with a baseline between every 2 to 3 parts,
- both what is drawn (trees, water, furniture, each room) and what runs (each video player and each of its screens, animators, UI, Udon, physics, reflection probes),
- one row per part, sorted by cost: `part | FPS with it off | cost in FPS`,
- written to `attribution.md` and committed before anything else happens.

A world total, a root-only sweep or a draw-call listing is not this table.

## What it returns

1. the setup: viewpoints, with position and look direction,
2. a baseline table per viewpoint, with a budget verdict per metric,
3. the draw-call listing by scene root and by object category,
4. the part-off table, drilled down until one leaf explains each cost, and texture memory per component,
5. fixes applied, each with numbers and a pixel diff, then fixes that need approval,
6. player feel: a GREEN, AMBER or RED band from `perf_grade.py`,
7. a re-shoot of every findings-ledger case whose targets it changed.

Editor frame rate overstates in-game smoothness, so it reports every timing as estimated in-game FPS too. See [tools](../tools/index.md) for `perf_grade.py`. On a machine with no benchmark profile it reports main-thread milliseconds and gives no player-feel verdict.

## Fixes it may apply

| Without asking (reversible) | Only after asking |
|---|---|
| texture size, compression and mip settings | deleting objects |
| adding or tuning LOD groups | decimating meshes |
| cull distances, static flags | changing how a material looks |
| occlusion bake | |
| merged static cells | |
| light probes off on lightmapped renderers | |

Each fix is proven twice: the same viewpoint re-measured, and same-camera before and after screenshots with a pixel diff. It expects under 0.5 % scattered speckle for removals and under 0.01 % for merges, then it looks at both images.

A structural fix (a merge, LODs, Udon gating) is also confirmed in the real VRChat client, originals against fixed.

## What it never does

- Never optimises what it has not measured.
- Never reports a world total without the per-part table that explains it.
- Never quotes editor FPS as a verdict, and never invents an in-game FPS or a player verdict.
- Never reduces or lossy-compresses a sky that is visible from anywhere in the world.
- Never makes a build change itself. Replacing an asset or re-dressing an area goes back to the [world-builder](world-builder.md).
- Never saves the scene while in play mode.

Who judges its work: any fix that changed pixels beyond speckle goes to the [final-reviewer](final-reviewer.md), in PERF REGRESSION mode.

Source: `agents/perf-optimizer.md`.
