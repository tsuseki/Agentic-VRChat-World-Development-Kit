# final-reviewer

![Left: a fire pit on a beach at dusk in full colour. Right: the same view in grey, showing only the baked light](img/beauty-and-lightmap-only.jpg)
/// caption
A fire pit on Crescent Lagoon as a normal frame and as a light-only render. Without surface colour, a torn or blotchy bake cannot hide. The final-reviewer makes this render once per room. These two frames come from the builder's bake evidence.
///

The final-reviewer is the last visual gate before a world is presentable. It judges lighting first, then final polish and what performance work changed, from its own pictures.

## When it runs

| Mode | When | Focus |
|---|---|---|
| **DRAFT** | once, on the quick bake that the normal bake will follow | mood, brightness, contrast and colour against the locked style boards, and that nothing is broken or changed outside the baked area. Never bake quality |
| **FINAL** | after the normal bake, and before upload | lighting, bake quality object by object, shadows, reflections, final polish, world size |
| **PERF REGRESSION** | after performance work that changed pixels | textures, sky, merged objects, simpler distance versions, mirrors, from before-and-after pairs |
| **PROMO IMAGES** | when the store images change | the images only: grade, crops, captions, thumbnails |

## What DRAFT looks for

It shoots the builder's list of views again itself and compares each with the view before the bake:

- black, white, flat or unbaked objects, and light leaking through walls,
- a lamp without a pool of light, or a pool of light without a lamp,
- pictures and screens with blocks across them, or clearly darker or brighter than before,
- sky-blue or black reflections, or the wrong room reflected,
- a jump in brightness or colour at a doorway,
- any visible change in an area that was not baked.

Grain, soft colour blotches, soft or jagged shadow edges and seams are never findings on a quick bake.

## Before FINAL

It checks itself that the world is in final state, and does not grade lighting until it is: the bake is newer than the last scene change, there are no realtime lights, the reflection probes were baked after the lighting and each shows its own room, the Light Volumes cover every playable area, both DRAFT rounds passed, and the material-reviewer gave SHIP IT on this bake.

## What you get from it

- A list of defects per room, each with the object and the picture that shows it.
- Its own pictures: each room from its entrance, one view per wall and furniture group, close-ups from 0.6 m or nearer, and a light-only render per room.
- One picture of a known defect per review, proving its method catches one. Without it, it never calls anything clean.

## Verdict and score

- **FINAL:** SHIP IT, MINOR FIXES or NEEDS WORK, with a score out of 10. SHIP IT needs no blocker, no should-fix and a score of 8 or more.
- **DRAFT:** DRAFT OK or DRAFT NEEDS WORK, with a score, a concrete mood direction and what it found broken. One open DRAFT finding blocks the normal bake.
- FINAL SHIP IT is the visual sign-off. The upload also needs the [playtest-reviewer](playtest-reviewer.md)'s upload gate on the same state.
- A room without pictures is unreviewed. **Numbers locate, never clear.** Only pictures clear a finding.

## What it checks

- **Mood and brightness** against the style boards. Cozy and night interiors run darker than instinct, so over-lit is a finding.
- **Bake quality, object by object.** Torn shading, blotches, seams, light leaks, black objects, missing contact shadows.
- **Light Volume coverage.** Every playable area lies inside one. A volume left behind by a moved room is a blocker.
- **Reflections and lamps.** No blue sky sheen indoors. Every lamp has its pool of light. No white surface burnt out to flat white.
- **Sky and textures after performance work.** A visible sky is never shrunk or compressed.
- **Final polish.** Flicker, floating or sunken props, see-through faces, stretched textures, sent to their owners.
- **World edge.** No visible cut where the view ends, no hard horizon, no gap at the ground.

## What it never does

- Never adds lights.
- Never re-judges placement ([dressing-reviewer](dressing-reviewer.md)), materials ([material-reviewer](material-reviewer.md)), models ([asset-reviewer](asset-reviewer.md)) or what runs ([playtest-reviewer](playtest-reviewer.md)).
- Never flags something you accepted, and never suggests brightening a level you approved.
- Never grades bake quality on a quick bake.
- Never fixes anything. Review only.

Whose work it judges: [world-builder](world-builder.md) for lighting, [perf-optimizer](perf-optimizer.md) and [blender-optimizer](blender-optimizer.md) for performance changes.

Full instructions: [final-reviewer on GitHub](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit/blob/main/agents/final-reviewer.md).
