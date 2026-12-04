# world-builder

![Two frames of a beach from the same camera. Left: a torch stake hangs above the sand. Right: the stake stands in the sand](img/builder-before-after-torch.jpg)
/// caption
A fix shown as a before and after from the same camera (Crescent Lagoon): a torch stake that floated above the sand, then seated in it. The builder's frames are evidence for the reviewer, not a review.
///

The world-builder executes one build pass in the open Unity editor and hands evidence to the stage's reviewer. Its own captures never replace the review.

## When it runs

| Stage | The pass |
|---|---|
| C.1 build-out | one area: shell finish, real furniture placed in 3D, dressing |
| C.2 interactions and playability | colliders, spawn, teleport doors, toggles, world sounds, the underwater effect, clip planes and fog |
| D.1 lighting | quick test bakes, each checked from end to end, then the normal bake and reflection probes |
| D to C loop-back | a fix that a later stage or the owner asked for |

## What you give it

The orchestrator passes:

1. the world brief path (`WORLD.md`),
2. the stage and the exact scope: the area and scene roots it owns,
3. the logged pass plan,
4. the previous reviewer report, when fixing findings,
5. the model registry (`Design/assets_reviewed.tsv`) and the findings ledger path.

## What it returns

- the commit hash and what changed, by object path,
- scan and audit output, and the PropGate output folder with its summary line,
- the `asset_gate.py check` output and the models it imported,
- a close-up sheet, each item marked "looked at" or "changed, not looked at",
- the one-shot scripts it deleted and the findings cases it worked on,
- in C.1: the furniture record and the door-zone, spacing and LOD-ghost check output,
- unfinished work for the next pass plan, and suggested reviewer shot positions.

## Before it returns

It cannot return without these. See [Unity checks](../tools/unity-checks.md).

| Check | Clean means |
|---|---|
| `ZFightScan` | `PAIRS=0 COMPLETE` on every root it touched |
| `WorldAudit` | no stray colliders, stations, realtime lights or leftover helper objects |
| `PropGate` | its seven measured checks, with the cause of every row fixed |
| By hand | one 0.5 m close-up per distinct mesh, in place, on a sheet it looked at |

## Done rules

1. **Done needs a looked-at close-up** of that exact item, taken after the change. A number alone is "changed, not looked at".
2. **Never satisfy a check by hiding the problem.** No scaling, hiding, burying, disabling or re-shading to clear a check row.
3. **A fix re-checks what the part connects to.**
4. **One-shot generator and placement scripts are deleted** in the pass that used them.

## What it never does

- Never reviews its own work as a substitute for the reviewer.
- Never imports or places a model without a SHIP IT row for the file's current sha256.
- Never builds a cylinder, pipe, dome, truss, gate or machine from code or primitives, not even "for now". Only plain boxes come from code.
- Never touches roots outside its brief, and never reworks approved rooms.
- Never unpacks a prop. Props stay prefab instances.
- Never adds a seat station unless `WORLD.md` records the owner asking for seats.
- Never puts colliders on small props, and never adds barrier colliders or invisible walls.
- Never hand-edits scene files. It drives the editor through the editor bridge.
- Never runs a test bake past 10 minutes.
- Never starts the normal bake on its own word: a quick bake must have passed its look check and both draft reviews first.
- Never moves a room, wall or island without moving its Light Volumes with it.

Who judges its work: [dressing-reviewer](dressing-reviewer.md) for placement, [playtest-reviewer](playtest-reviewer.md) for what runs, [material-reviewer](material-reviewer.md) for surfaces, [final-reviewer](final-reviewer.md) for lighting.

Source: `agents/world-builder.md`.
