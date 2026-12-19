# dressing-reviewer

![Three rows of four frames: a path lamp, a coffee table with cups, and a blue cooler box, each seen from the front, from behind, from above and from below](img/dressing-closeup-sheet.jpg)
/// caption
Part of a close-up sheet from a placement review of Crescent Lagoon: every distinct mesh, in place, from 0.5 m. That review returned NEEDS WORK, Style 6/10 and Build 5/10. The cups on the coffee table were one of its blockers.
///

The dressing-reviewer is the placement gate. It reviews whatever a build pass put in the scene, and how: placement, contact, facing, joints, scale, style and colliders.

## When it runs

| Stage | What it reviews |
|---|---|
| C.1 | the finished shell, the real furniture as placed, the dressing |
| C.2 | the placed interaction objects, standing still |
| Concept pick | ranks concept-art variants for an area, when you leave the pick to it |

It works in the open Unity scene, before the final bake. Style choices it makes where the Design Lock is silent are logged and come back to you as questions at the end.

## How it works

1. **Your findings first.** It shoots again every [case](../tools/findings.md) you reported in its area.
2. **Its own measurements.** It reruns the placement checks, the flicker scan and the list of reviewed models itself.
3. **Its own pictures.** It opens every one.
4. **Judgement** against the Design Lock, the picked images and its checklist.
5. **A report** with two scores.

## Verdict and score

- **Two scores: Style and Build**, each out of 10. Style is the match with the picked look. Build is geometry, placement and finish. Both must reach 8 for SHIP IT.
- Its best verdict is "build SHIP IT". It covers the build phase only.
- It must have looked at every distinct object close up, in place. Fewer caps the verdict at NEEDS WORK.
- A part of the area it did not cover is named as unreviewed.

## What it checks

Measured:

| Check | Finding |
|---|---|
| Contact | floating over 1 cm or sunk over 2 cm: should-fix. Floating 5 cm or more, or nothing underneath: blocker |
| Props on furniture | a gap over 5 mm: should-fix |
| Joints | a strap, rope or ring that does not reach what it hangs on: blocker |
| Built in Unity | anything more than one plain box built by code: blocker |
| Particles | an effect with no texture: blocker |
| Flicker | two surfaces on one plane, larger than 4 cm², where a player can see: blocker |
| Model gate | a model without SHIP IT in its current form: blocker |

Judged from its pictures:

- **Style match.** Each thing placed against the area's picked concept image: the same style, not a copy. A build that shares only the colours with its image is a blocker.
- **Scale.** Furniture at real size. Shells, decor and outdoor features at ×0.8. A prop shrunk to fit or to pass a check is a blocker.
- **Facing.** A seat or front facing a wall is a blocker. Seats face their group.
- **Layout.** Doorways stay clear. A lone piece in the middle of the floor is a blocker.
- **Room to sit.** At least 0.81 m behind a seated diner, 0.61 m between bar stools.
- **Colliders.** A collider on a small prop, a big piece without one, an invisible wall, a tree without a trunk collider, a world without jumping, or a seat nobody asked for: blocker each.
- **Lie-down surfaces** sit within 4 mm of the mattress or seat top.
- **Water you can enter** has its underwater effect.
- **In-world menus** do not need text explaining how to use them.
- **Nothing hidden to pass.** An object switched off, buried, shrunk or recoloured to clear a check is a blocker.

## What it never does

- Never judges a model's own quality. A bad model goes back to the [asset-reviewer](asset-reviewer.md).
- Never judges materials and textures ([material-reviewer](material-reviewer.md)).
- Never enters play mode. What runs belongs to the [playtest-reviewer](playtest-reviewer.md).
- Never judges lighting ([final-reviewer](final-reviewer.md)). An object that looks black before the bake is expected here.
- Never samples. A wide room shot does not review a prop.
- Never compares positions or proportions with an image.
- Never changes the scene, and cannot sign a world off.

Whose work it judges: [world-builder](world-builder.md).

Full instructions: [dressing-reviewer on GitHub](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit/blob/main/agents/dressing-reviewer.md).
