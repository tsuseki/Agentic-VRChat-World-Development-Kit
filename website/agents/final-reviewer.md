# final-reviewer

![Left: a fire pit on a beach at dusk in full colour. Right: the same view in grey, showing only the baked light](img/beauty-and-lightmap-only.jpg)
/// caption
A fire pit on Crescent Lagoon as a normal frame and as a lightmap-only render. Without surface colour, a torn or blotchy bake cannot hide. The final-reviewer makes this render once per room. These two frames come from the builder's bake evidence.
///

The final-reviewer is the last visual gate before a world is presentable. It judges lighting first, then final polish and what performance work changed, from its own captures.

## When it runs

| Mode | When | Focus |
|---|---|---|
| **DRAFT** | D.1, once, on the QUICK bake that the normal bake will follow | mood, exposure, contrast and colour temperature against the locked boards, and that nothing is broken in any surface kind or changed outside the bake's scope. Never bake quality |
| **FINAL** | D.1 after the normal bake, and D.3 | lighting, bake quality object by object, shadows, probes and reflections, final polish, world extent |
| **PERF REGRESSION** | D.2, after a performance change that altered pixels | texture and skybox fidelity, merges, LOD swaps, mirrors, merged ground cover, from same-camera before and after pairs |
| **PROMO IMAGES** | a store or listing image set changed | the images only: grade, crops, captions, thumbnails |

## What you give it

The orchestrator passes:

1. the mode,
2. the world brief path (`WORLD.md`),
3. the target area or "whole world" with the spawn location (promo: the image paths and the commit that changed them),
4. evidence by mode:
    - DRAFT: the builder's QUICK evidence (pose list, pair sheets, look table, `bake_fingerprint.py` output) and the bake's scope,
    - FINAL: the bake timestamp, the look-check evidence after the normal bake, the reflection-probe re-bake confirmation with file timestamps, the UV2 audit TSV, and the material-reviewer's M2 report,
    - PERF REGRESSION: the list of changed textures, merges, LODs and mirrors with their before and after captures,
5. concerns,
6. the previous report and its pose strings, on a re-review,
7. the findings ledger path.

UV2 is a model's second UV set, the one the baked light is stored on.

## What DRAFT checks

One round, on a QUICK bake that is saved and committed. Missing QUICK evidence returns DRAFT NEEDS WORK ("QUICK not checked").

It re-shoots the builder's pose list itself and opens every frame beside the builder's baseline frame. Findings:

- black, white, flat or unbaked objects, and light leaks,
- a lamp without a pool, a pool without a lamp,
- pictures and screens with blocks across them, or clearly darker or brighter than before,
- sky-blue or black reflections, the wrong room reflected,
- a step in brightness or colour at a doorway,
- any visible change in an area outside the bake's scope.

Grain, soft colour blotches, soft or stair-stepped shadow edges, seams and resolution are never findings on a QUICK bake.

## Preconditions in FINAL

It verifies these itself. If any of the first six fails it does not grade lighting and returns NEEDS WORK ("not in final state").

- Lightmaps exist and are newer than the last scene edit.
- No realtime or Mixed lights, no leftover helper objects.
- Reflection probes were re-baked after the lightmaps, and the box probes differ from each other and from the sky.
- VRC Light Volumes are baked with this bake and cover every playable area.
- Light Volumes follow the geometry: no volume left where its room no longer is (`LightVolumeAudit`).
- The bake loop's evidence is attached, and both DRAFT rounds on the QUICK bake before it were DRAFT OK.
- The material-reviewer's M2 verdict on this bake is SHIP IT. Without it the final-reviewer judges lighting only, and its SHIP IT does not clear the area.

## What it returns

- A findings table per room: room, views shot, defects with object path and shot path.
- Its own captures: each room from its entrance, one view per wall and furniture group, near-reach shots at 0.6 m or closer.
- A lightmap-only render per room and one positive control per review.
- Every finding tagged with its route: lighting, a build change, the material-reviewer, the model gate or the perf-optimizer.

A positive control is one shot of a known-bad piece, to show the method catches a defect. No positive control, no "clean" claim.

## Verdict and score

- **FINAL:** SHIP IT, MINOR FIXES or NEEDS WORK, with a score out of 10. SHIP IT needs no blocker, no should-fix and a score of 8 or more.
- **DRAFT:** DRAFT OK or DRAFT NEEDS WORK, each with a score, a concrete mood direction and what it found broken. One open finding from the DRAFT list blocks the normal bake.
- FINAL SHIP IT is the visual sign-off for the reviewed scope. The upload also needs the [playtest-reviewer](playtest-reviewer.md)'s upload gate on the same commit.
- A room without shots is unreviewed. A piece without a shot is unchecked, not clean.
- **Numbers locate, never clear.** Only shots clear a finding.

## Main criteria

- **F1. Mood and exposure** against the boards and each area's archetype. Cozy and night interiors run darker than instinct: over-lit is a finding. An event world is lit for its event function.
- **F2. Bake quality, object by object.** Torn shading, blotches, chart seams, light leaks, black objects, missing contact shadows. Every renderer in the area, from near-reach shots.
- **F3. Light Volume coverage.** Every playable area lies inside a baked volume. A volume left behind by a moved or removed room, or a room without a volume, is a blocker.
- **F4. Reflections, lamp pools and clipping.** No blue skybox sheen indoors. Every lamp has a matching pool. A sunlit white surface clipped to flat 255 is a finding.
- **F5. Texture and skybox fidelity after performance work.** A visible sky is never reduced or lossy-compressed.
- **F6. Final polish.** Z-fighting, floating or sunken props, see-through faces, stretched textures, routed to their owners.
- **F7. World extent and clip planes.** No visible far-clip cut, hard horizon or ground gap.

Blockers include:

- a failed precondition,
- lightmap or shadow defects across several pieces in one room,
- a defect that shows only when meshes are merged,
- a visible sky reduced or compressed,
- a visible far-clip cut, hard horizon or ground gap,
- reflection probes that captured only the skybox,
- mood clearly off the board,
- no own captures, no UV2 audit or no positive control.

## What it never does

- Never adds lights.
- Never re-judges composition and placement ([dressing-reviewer](dressing-reviewer.md)), materials and textures ([material-reviewer](material-reviewer.md)), models ([asset-reviewer](asset-reviewer.md)) or runtime ([playtest-reviewer](playtest-reviewer.md)).
- Never flags something an owner decision accepts, and never recommends raising a brightness the owner approved.
- Never grades bake quality on a QUICK bake.
- Never re-renders a promo image.
- Never fixes anything. Review only.

Whose work it judges: [world-builder](world-builder.md) in D.1, [perf-optimizer](perf-optimizer.md) and [blender-optimizer](blender-optimizer.md) in D.2.

Source: `agents/final-reviewer.md`.
