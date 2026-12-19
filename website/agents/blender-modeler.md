# blender-modeler

![Five renders of a cocktail glass with a lime slice: front, back, top, from below and a close-up](img/modeler-verification-renders-coupe.jpg)
/// caption
The modeller's own check renders of a cocktail glass for Crescent Lagoon: a rim with thickness, an inside, the drink as its own surface. Unreviewed at this point: the model gate comes next.
///

The blender-modeler makes game-ready, low-poly models in Blender, which runs in the background without a window. It models hard-surface and turned objects and building shells, and it makes draped cloth by simulation.

## When it runs

During build-out, when nothing existing fits. The orchestrator decides each object's route with one test: does it need sculpting?

| Route | Objects | Who |
|---|---|---|
| **model** | hard-surface and turned objects: glasses, cups, bottles, vases, lamps, furniture frames, tools, signs, rings, hooks, taut rope and chain, structures, building shells | this agent |
| **cloth-sim** | draped cloth: throws, blankets, towels, curtains, tablecloths, flags, nets, hammock cloth | this agent, by simulation only |
| **find**, then **generate** | anything that needs sculpting: animals, figures, statues, pillows, plush, rocks, food, plants up close, knots | [asset-finder](asset-finder.md), then image-to-3D generation |

It also prepares avatars for Blender with their skeleton kept.

## Budgets it works to

| Kind of object | Target triangles | Materials |
|---|---|---|
| Small prop (mug, book, tool) | 300 to 1500 | 1 |
| Medium prop (chair, lamp, crate) | 1500 to 5000 | 1, at most 2 |
| Furniture or appliance | 4000 to 15000 | 1 to 2 |
| Hero piece, large structure | 15k to 50k, with simpler versions for distance | 1 to 3, combined |

These are working targets. One object may reach about 50k triangles when the detail earns it. Textures are 512 to 2048 pixels, never 4K on a small prop.

## What you get from it

- One model per file, facing the right way, at the right size.
- A note with each model: which side is the front, its real size, and every point where it attaches to something.
- A real modelled end wherever it attaches: an eye, loop, hook, plate or knot, never a cut-off strap.
- Its own check renders, close up, before it hands the model on.
- The line "unreviewed: awaiting asset-reviewer" for every file.

## Rules it works by

- **Furniture is real-world size.** Shells, decor and outdoor pieces are real size ×0.8.
- **One material where at all possible.**
- **Realistic textures on simple shapes.** Repeating surfaces get free tileable textures. Unique pieces share one generated texture per family of props.
- **No faces lying on top of each other.** They flicker in Unity.
- **Building shells are one welded mesh** per floor or room cluster. No overlaps, no gaps, so the baked light has no seams.
- **Flames are never modelled.** It leaves a marked spot for a fire effect.
- **Fix the model, never the number.** No shrinking, hiding or relabelling a part to pass a check.

## What it never does

- Never models anything that needs sculpting. Handed one, it reports a routing error and stops.
- Never shapes cloth by hand from flat planes or boxes.
- Never edits the Unity scene.
- Never hunts for assets. A task handed to it wants new geometry.
- Never writes its own tree generator. Trees follow the kit's tree method.

Who judges its work: [asset-reviewer](asset-reviewer.md). MINOR FIXES or NEEDS WORK is its next task, and every re-export goes through the gate again.

Full instructions: [blender-modeler on GitHub](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit/blob/main/agents/blender-modeler.md).
