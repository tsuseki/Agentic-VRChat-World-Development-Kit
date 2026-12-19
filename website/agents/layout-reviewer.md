# layout-reviewer

![Left: a grey atrium seen from eye height with labelled floor patches and an orange capsule figure. Right: the same building cut open from above](img/greybox-eye-height-and-cutaway.jpg)
/// caption
A B.2 greybox of a mall from eye height and as a cutaway. Flat labelled patches mark furniture zones. The orange capsule is a person for scale.
///

The layout-reviewer is the gate for a world's structure. It ranks and scores shell layouts, zoning plans and greybox variants, and signs off the refined greybox.

## When it runs

| Stage | What it does |
|---|---|
| A.3 shell layouts | ranks them. You pick |
| B.1 floor plan | ranks the zoning variants |
| B.2 greybox | ranks the variants in 3D, from eye height |
| B.2 pick | signs off the refined pick |

## What you get from it

- **A ranking** of the variants, each scored out of 10 with reasons, best first, and what to borrow from the runners-up.
- **A check that the variants really differ.** Two versions of one plan go back before you are asked to pick.
- **A question for you** when the top two are within one point.
- **A sign-off** on the refined pick: SHIP IT means the blueprint is approved and the build may start. The greybox is not playable yet.
- **Its own pictures**, the same camera set for every variant, at eye heights of 1.3 m, 0.9 m and 1.6 m, with a 1.4 m figure for scale.

At A.3 your pick is the acceptance. There is no sign-off loop there.

## What it checks

1. **Kinds of space.** Every space is labelled as one of five kinds, from intimate retreat to scenic walk, and sized for it.
2. **Massing.** More than a single box. Every overhang visibly supported, nothing floating.
3. **Program and privacy.** Everything the brief asks for is there. Anything private is a teleport island, because voices pass through walls.
4. **Circulation.** Main paths 2.0 to 2.4 m wide. Private doors 1.0 to 1.2 m, main doorways 2.2 to 2.4 m.
5. **Scale and section.** At least 2.3 m clear over paths. At most one level change per social zone.
6. **Arrival.** The spawn faces into the space, never a wall within 3 m.
7. **Seating zones.** At edges, backs covered. Quiet retreats at least 25 m from loud rooms.
8. **World size and hiding by distance.** Cuddle zones under 256 m and occupied space under 512 m from the centre. Teleport islands far enough apart to stay hidden.
9. **Budget.** Views that would show more than 3 million triangles are flagged now.
10. **Furniture zones.** Every group the program needs has a labelled zone, clear of doorways.

Blockers beyond the list: furniture pieces in a plan or greybox, a layout that goes against one of your decisions, and a floor filled with the same generic blocks as another floor whose picked image differs.

## What it never does

- Never judges furniture pieces, materials, styling, lighting or mood.
- Never judges sizes or layout against an image.
- Never accepts a finding from a camera position no person can stand at.
- Never judges colliders, spawn, stairs, teleport doors or clip planes at this stage. Those come in C.2.
- Never reopens a decision you approved.
- Never fixes anything. Review only.

Whose work it judges: [world-architect](world-architect.md).

Full instructions: [layout-reviewer on GitHub](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit/blob/main/agents/layout-reviewer.md).
