# world-builder

![Two frames of a beach from the same camera. Left: a torch stake hangs above the sand. Right: the stake stands in the sand](img/builder-before-after-torch.jpg)
/// caption
A fix shown as a before and after from the same camera (Crescent Lagoon): a torch stake that floated above the sand, then seated in it. The builder hands frames like these to the reviewer as evidence.
///

The world-builder does the building in the open Unity editor, one pass at a time, and hands its evidence to the reviewer of that stage. Its own pictures never replace the review.

## When it runs

| Stage | The pass |
|---|---|
| C.1 build-out | one area: finishing the shell, placing the real furniture in 3D, dressing |
| C.2 interactions and playability | colliders and lie-down colliders, stair ramps, spawn, teleports, toggles, world sounds, working taps and showers, the underwater effect, clip planes and fog |
| D.1 lighting | quick test bakes, each checked from end to end, then the normal bake and reflection probes |
| Fixes | anything a later stage or you send back |

## What you get from it

- What changed, object by object, saved as a checkpoint.
- A sheet of close-ups of everything it placed, each marked "looked at" or "changed, not looked at".
- The results of the measured checks on everything it touched.
- In lighting: per bake its kind (quick or normal), how long it took, before-and-after pairs of every kind of surface, and whether the normal bake may start yet.
- What is left for the next pass.

## Before it hands back

It cannot hand back without these. See [Unity checks](../tools/unity-checks.md).

| Check | Clean means |
|---|---|
| Z-fighting scan | no flickering surface pairs on anything it touched |
| Rule audit | no stray colliders, seat stations, realtime lights or leftover helper objects |
| The seven placement checks | the cause of every finding fixed |
| By eye | one close-up from 0.5 m of every distinct object, in place, on a sheet it looked at |

In C.2 it also walks the routes, teleports and toggles in play mode. After a bake it confirms the reflection probes are newer than the lighting.

## Done rules

1. **Done needs a looked-at close-up** of that exact thing, taken after the change. A number alone is "changed, not looked at".
2. **Never hide the problem.** No shrinking, hiding, burying, switching off or recolouring to clear a check.
3. **A fix re-checks what it connects to.**
4. **Throwaway scripts are deleted** in the pass that used them.

## What it never does

- Never reviews its own work in place of the reviewer.
- Never imports or places a model the asset-reviewer has not passed in its current form.
- Never builds a cylinder, pipe, dome, truss, gate or machine inside Unity, "for now" included. Only plain boxes come from code.
- Never touches parts of the world outside its brief, and never reworks rooms you approved.
- Never starts an area without its picked concept image open.
- Never adds a seat station unless you asked for seats.
- Never puts colliders on small props, and never adds invisible walls.
- Never builds a moving platform that carries players. Floors are joined by stairs, teleport lifts and click-teleport ladders.
- Never runs a test bake past 10 minutes.
- Never starts the normal bake on its own. That needs the checked quick bake, the orchestrator's own look, both DRAFT OK verdicts, and your request for the final lighting.
- Never moves a room, wall or island without refitting its lighting in the same pass.

Who judges its work: [dressing-reviewer](dressing-reviewer.md) for placement, [playtest-reviewer](playtest-reviewer.md) for what runs, [material-reviewer](material-reviewer.md) for surfaces, [final-reviewer](final-reviewer.md) for lighting.

Full instructions: [world-builder on GitHub](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit/blob/main/agents/world-builder.md).
