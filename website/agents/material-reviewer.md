# material-reviewer

![Left: a beach at dusk with a foam line, seen from eye height. Right: the same water from above, with a curved foam pattern on the sand](img/water-eye-height-and-above.jpg)
/// caption
Water on Crescent Lagoon from eye height and from above. This reviewer always takes both views, and one never passes the other. These two frames come from a placement review made before the surface gate existed.
///

The material-reviewer is the surface gate. It judges, in the open Unity scene and in the world's own light, whether every surface reads as the thing it is.

## When it runs

| | M1 | DRAFT | M2 |
|---|---|---|---|
| When | after placement passes, before the bake | once, on the quick bake that the normal bake will follow | after the normal bake and the reflection probes, before the final review |
| Catches | wrong shader, glowing props, blurry textures, mirrored images | props lit by Light Volumes that come out white, black or unlike their neighbours; pictures gone dark or blocky | shiny rims, glass, surfaces that look unlit, a mismatch between baked and Light-Volume-lit props |
| SHIP IT means | cleared for the bake | no surface blocks the normal bake (DRAFT OK) | surfaces cleared for the final review |

A bake computes the world's lighting into textures. M1 problems are cheap to fix before it. A quick bake already shows a prop lit white or a picture gone dark, before the slow bake.

## What you get from it

- A report per area, with close-ups of every distinct material at 0.5 m and at its real viewing distance.
- A count of materials looked at, out of all materials in the area.
- Every finding sent to its owner: the builder, the model gate, the final review or the playtest.

## Verdict and score

- M1 and M2: SHIP IT, MINOR FIXES or NEEDS WORK, with a score. SHIP IT needs no blocker, no should-fix and a score of 8 or more.
- DRAFT: DRAFT OK or DRAFT NEEDS WORK. It never replaces M2.
- Fewer than all materials looked at caps the verdict at NEEDS WORK.
- Before DRAFT and M2 it checks itself that the bake is newer than the last scene change and that the reflection probes were baked after it.
- A material changed after the review is unreviewed again. A fix after M2 that changes colour or glow needs a new bake, then M2 again.

## What it checks

1. **Light response.** Nothing unlit or glowing, except lamps, screens and lit signs. After the bake, a surface more than twice as bright or less than a third as bright as its matte neighbours is a blocker.
2. **Material identity.** Wood, fabric, paper, plaster and stone are not metallic. Glass is not milky. Bright pink means a broken material and is a blocker.
3. **Texture sharpness**, by viewing distance:

    | Seen from | Target | Should-fix below | Blocker below |
    |---|---|---|---|
    | Arm's length: pickups, table tops, labels, rails | 10 pixels per cm | 5 | 2 |
    | Walked past at 1.5 to 2 m: floors, walls, furniture | 5 pixels per cm | 2.5 | 1 |
    | Only from 30 m or more | 2 to 3 pixels per cm | 1 | |

    Mirrored, upside-down or sideways text and images are a blocker. Flat-colour styles are exempt.

4. **Shader and settings.** Pickups, moving parts and small props use a shader that Light Volumes can light. A shader made for another render pipeline is a blocker.
5. **Consistency.** The same material on a baked prop and a Light-Volume-lit prop: brighter or darker by more than 1.4 times is a should-fix, by more than 2 times a blocker.
6. **Water and special surfaces.** A flat, single-colour slab of water in either view is a blocker.

On a quick bake, grain and soft blotches are never findings. Texture sharpness and the finer points of glass and water wait for M2.

## What it never does

- Never judges mood, exposure, shadows or bake quality ([final-reviewer](final-reviewer.md)).
- Never judges a model alone ([asset-reviewer](asset-reviewer.md)) or placement ([dressing-reviewer](dressing-reviewer.md)).
- Never judges particles or toggled and animated surfaces ([playtest-reviewer](playtest-reviewer.md)).
- Never adds a light for its pictures.
- Never fixes anything. Review only.

Whose work it judges: [world-builder](world-builder.md).

Full instructions: [material-reviewer on GitHub](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit/blob/main/agents/material-reviewer.md).
