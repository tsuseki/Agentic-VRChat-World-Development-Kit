# material-reviewer

![Left: a beach at dusk with a foam line, seen from eye height. Right: the same water from above, with a curved foam pattern on the sand](img/water-eye-height-and-above.jpg)
/// caption
Water on Crescent Lagoon from eye height and from above. This reviewer always takes both views, and one never passes the other. These two frames come from a placement review made before the surface gate existed.
///

The material-reviewer is the surface gate. It judges, in the open Unity scene and in the world's own light, whether every surface reads as the thing it is.

## When it runs

| | M1 | DRAFT | M2 |
|---|---|---|---|
| When | after the dressing-reviewer's SHIP IT, before the bake | once, on the QUICK bake that the normal bake will follow | after the normal bake and the probe re-bake, before the final-reviewer |
| Catches | wrong shader, emissive props, texel density, mirrored images | props lit by Light Volumes that come out white, black or unlike their neighbours; pictures gone dark or blocky | rim highlights, glass, "reads unlit", mismatch between lightmapped and Light-Volume-lit props |
| Play mode | never | only the Light Volume pass | only the Light Volume pass |
| Verdict means | SHIP IT: cleared for the bake | DRAFT OK: no surface blocks the normal bake | SHIP IT: surfaces cleared for the final-reviewer |

The bake is the step that computes the world's lighting into textures. M1 problems are cheap to fix before it. A QUICK bake has the same bounces as the final one and bakes the Light Volumes, so a prop lit white or a picture gone dark shows there, before the slow bake.

## What you give it

The orchestrator passes:

1. the world brief path (`WORLD.md`),
2. the round (M1, DRAFT or M2), the area name and the exact target roots,
3. the commit hash of the state to review,
4. for DRAFT and M2: the bake timestamp and the probe re-bake confirmation with file timestamps. For DRAFT also the bake's scope and the builder's QUICK evidence,
5. the builder's `UnlitPropAudit` output for the roots,
6. concerns and the findings ledger path,
7. the previous report and its pose strings, on a re-review.

## Preconditions in DRAFT and M2

It checks these itself. A failure returns NEEDS WORK ("not in M2 state", or in DRAFT "QUICK not checked").

- Lightmaps exist and are newer than the last scene edit in the brief.
- Reflection probes were re-baked after the lightmaps.
- No realtime or Mixed lights, no leftover helper objects.
- In DRAFT: the builder's QUICK evidence is attached.

## What it returns

- A report: `Design/reviews/<World>/MATERIAL_<area>_r<N>.md`.
- A census: one row per distinct material under the target roots.
- Its own `UnlitPropAudit` run, compared with the builder's (see [Unity checks](../tools/unity-checks.md)).
- Close-ups of one instance of every distinct material, at 0.5 m and at its real viewing distance.
- The coverage line `materials reviewed close up: N of N distinct materials`.
- Every finding tagged with a route: to the builder, the model gate, the final-reviewer's scope, or the playtest-reviewer.

## Verdict and score

- M1 and M2: SHIP IT, MINOR FIXES or NEEDS WORK, with a score out of 10. SHIP IT needs no blocker, no should-fix and a score of 8 or more.
- DRAFT: DRAFT OK or DRAFT NEEDS WORK, with a score. It never replaces M2.
- Fewer than all materials reviewed close up, or an unjudged M2 criterion, caps the verdict at NEEDS WORK.
- A skipped Light Volume pass means no SHIP IT and no DRAFT OK. The pass runs only when the scene is not dirty.
- No round signs a world off.
- A material, shader or texture changed after the reviewed commit is unreviewed again.
- An M2 fix that changes albedo, emission or what receives light needs a re-bake, then M2 again.

## Main criteria

1. **Light response.** Nothing unlit, self-lit or glowing. Emission only on lamps, screens and lit signs. In M2, a surface is a blocker above 2× or below 0.3× the brightness of its matte neighbours.
2. **Material identity.** Wood, fabric, paper, plaster and stone have metallic 0. Glass is not milky head-on. Magenta or a diagnostic shader is a blocker.
3. **Texture quality.** Texel density by viewing distance:

    | Seen from | Target | Should-fix below | Blocker below |
    |---|---|---|---|
    | Arm's length: pickups, table tops, labels, rails | 10 px/cm | 5 | 2 |
    | Walked past at 1.5 to 2 m: floors, walls, furniture | 5 px/cm | 2.5 | 1 |
    | Only from 30 m or more | 2 to 3 px/cm | 1 | |

    Text or images mirrored, upside down or turned 90° are a blocker. Flat-colour and palette-atlas materials that the style kit asks for are exempt from density.

4. **Shader and settings.** Culling off on prop materials. Pickups, moved parts and small props off the lightmap sit on a Light-Volume-compatible shader. A URP, HDRP or Shader Graph material is a blocker.
5. **Consistency (DRAFT and M2).** The same material on a lightmapped and a Light-Volume-lit prop: a brightness ratio outside 0.7 to 1.4 is a should-fix, outside 0.5 to 2.0 a blocker.
6. **Water and special surfaces.** A flat opaque single-colour slab in either view is a blocker.

DRAFT judges criterion 1, the Light-Volume shader row of criterion 4, criterion 5, and every picture, sign and screen head-on. Grain and soft blotches of the QUICK bake are never findings. Texture quality and the finer points of glass and water wait for M2.

## What it never does

- Never judges mood, exposure, shadows or bake quality ([final-reviewer](final-reviewer.md)).
- Never judges a model alone ([asset-reviewer](asset-reviewer.md)) or placement ([dressing-reviewer](dressing-reviewer.md)).
- Never judges particles or animated and toggled material states ([playtest-reviewer](playtest-reviewer.md)).
- Never adds a light in DRAFT or M2 captures.
- Never enters play mode in M1. DRAFT and M2 use play mode only for the Light Volume pass.
- Never fixes anything. Review only.

Whose work it judges: [world-builder](world-builder.md).

Source: `agents/material-reviewer.md`.
