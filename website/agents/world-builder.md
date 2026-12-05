# world-builder

![Two frames of a beach from the same camera. Left: a torch stake hangs above the sand. Right: the stake stands in the sand](img/builder-before-after-torch.jpg)
/// caption
A fix shown as a before and after from the same camera (Crescent Lagoon): a torch stake that floated above the sand, then seated in it. The builder hands frames like these to the reviewer as evidence.
///

The world-builder executes one build pass in the open Unity editor and hands evidence to the stage's reviewer. Its own captures never replace the review.

## When it runs

| Stage | The pass |
|---|---|
| C.1 build-out | one area: shell finish, real furniture placed in 3D and recorded from the scene, dressing |
| C.2 interactions and playability | colliders with lie-down colliders and stair ramps, spawn, teleport doors and islands, toggles, world sounds, working taps and showers, the underwater effect, clip planes and fog |
| D.1 lighting | QUICK bakes, each checked from end to end, then the normal bake and reflection probes |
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
- in D.1: per bake its kind (QUICK or normal), scope and wall time, the QUICK evidence, every surface kind it did not look at, and whether the bake loop allows the normal bake yet,
- unfinished work for the next pass plan, and suggested reviewer shot positions.

The QUICK evidence is the pose list, the pair sheets per area, the outside-scope sheet, the play-mode sheet, the look table, the `bake_fingerprint.py compare` output and the Light Volume audit numbers.

## Before it returns

It cannot return without these. See [Unity checks](../tools/unity-checks.md).

| Check | Clean means |
|---|---|
| `ZFightScan` | `PAIRS=0 COMPLETE` on every root it touched |
| `WorldAudit` | no stray colliders, stations, realtime lights or leftover helper objects, and UV2 on static renderers |
| `PropGate` | its seven measured checks, with the cause of every row fixed |
| By hand | one 0.5 m close-up per distinct mesh, in place, on a sheet it looked at |

In C.2 it saves and commits before any playtest, then walks the routes, teleports and toggles in play mode. In D.1 it reports the newest lightmap timestamp and every reflection-probe timestamp. The probes must be newer.

## Done rules

1. **Done needs a looked-at close-up** of that exact item, taken after the change. A number alone is "changed, not looked at".
2. **Never satisfy a check by hiding the problem.** No scaling, hiding, burying, disabling or re-shading to clear a check row.
3. **A fix re-checks what the part connects to.**
4. **One-shot generator and placement scripts are deleted** in the pass that used them.

## What it never does

- Never reviews its own work as a substitute for the reviewer.
- Never imports or places a model without a SHIP IT row for the file's current sha256.
- Never builds a cylinder, pipe, dome, truss, gate or machine from code or primitives, "for now" included. Only plain boxes come from code.
- Never touches roots outside its brief, and never reworks approved rooms.
- Never starts an area pass without the area's picked image open.
- Never unpacks a prop. Props stay prefab instances.
- Never adds a seat station unless `WORLD.md` records the owner asking for seats.
- Never puts colliders on small props, and never adds barrier colliders or invisible walls.
- Never builds a moving platform that carries players. Floors are joined by stairs, teleport lifts and click-teleport ladders.
- Never hand-edits scene files. It drives the editor through the editor bridge.
- Never runs a test bake past 10 minutes.
- Never starts the normal bake on its own verdict. The normal bake needs the QUICK evidence, the orchestrator's own look, DRAFT OK from the final-reviewer and the material-reviewer on that QUICK bake's commit, and the owner's request for the final lighting.
- Never moves a room, wall or island without re-fitting its Light Volumes, reflection probes and fallback probe grid in the same pass.

Who judges its work: [dressing-reviewer](dressing-reviewer.md) for placement, [playtest-reviewer](playtest-reviewer.md) for what runs, [material-reviewer](material-reviewer.md) for surfaces, [final-reviewer](final-reviewer.md) for lighting.

Source: `agents/world-builder.md`.
