# world-architect

![Three grey block models of the same mall with three different roofs: barrel vaults, a flat glass grid, an octagonal dome](img/shell-layouts-three-variants.jpg)
/// caption
Three shell layouts for the mall of a roleplay world, captured in the Unity scene. They differ in organisation. The owner picks one.
///

The world-architect designs the structure and feel of a world before anything is built. It makes the concept, the building shells, the zoning and the greybox, and it never places furniture.

A greybox is a rough grey block model of the world, built to check sizes and routes.

## When it runs

| Stage | What it makes |
|---|---|
| A.3 concept, layout track | 2 to 3 shell-layout blockouts in a scratch area of the open Unity scene, shown as plain captures with no paint-overs |
| A.3 concept, style track | text-to-image concept art, then style rounds: a palette sheet, a materials sheet, a lighting and time-of-day view |
| B.1 floor plan | 2 to 3 zoning variants inside the locked shells: room purposes, doors, circulation, rough furniture zones |
| B.2 greybox | 3 to 4 greybox variants side by side, then refinement of the pick in 3D |

## What you give it

The orchestrator passes:

1. the `WORLD.md` path (the world's brief and state file),
2. the stage: A.3 concepts, A.3 style round, B.1, B.2, or refinement of a picked variant,
3. how many variants,
4. the picked variant and the owner's or reviewer's exact feedback, when refining,
5. the scratch-area origin and offsets.

## What it returns

- **A.3:** image paths and a pitch per concept: the idea, the signature feature, its strengths and its tradeoffs.
- **Layout data:** `Design/layout/vN.json` for shells, `Design/plans/vN.json` for plans. Builder scripts generate geometry from these files.
- **Scene roots:** `SHELL_A`, `SHELL_B` and so on, then `SHELL_PICK`. `GREY_A`, `GREY_B` and so on, then `GREY_PICK`.
- **Navigation empties** (`NAV …`) for floors and sites, created with the A.3 shell pick and kept in step with the plan.
- **Per variant:** an archetype table, key numbers (footprint, ceiling heights, path width, world extent, planned near and far clip and fog), a self-check, and shot positions for the reviewer.

An archetype is one of five space types, A1 to A5, from intimate retreat to scenic walk. Each sets how much room a person needs.

## Rules it works by

- **World kind first.** `WORLD.md` records it. A living space follows every rule below. An event world is designed from the event's function, and the archetypes and the intimacy gradient are optional there. World extent, clip planes, teleport islands, collision and budgets bind both.
- **Never a single box.** A building is a composition of volumes, each with a reason. Nothing floats.
- **Divergent, not variations.** Variants differ in organisation: plan organisation, house or venue type, section, relation to outside. One is safe and one is contrarian.
- **Labels are unique across rounds.** A new round never restarts at A, B, C while earlier variants of the same area exist in the scene or were shown to the owner. A pick is confirmed by root name before any work.
- **Scale from the brief's reference eye height**, 1.3 m by default. Shells, outdoor features and decor are real size ×0.8. Furniture zones are sized for real-size furniture.
- **Collision minimums never shrink.** No ceiling, door, stair or path drops below its minimum.
- **Separate rooms are teleport islands**, at least 200 m from the building and from each other.
- **World extent:** cuddle zones under 256 m and any occupied space under 512 m from the origin, on every axis. An island hidden only by a short far clip sits 2.9 × far from every eye position and from other islands, because the far clip is a plane and view corners reach further.
- **Structures come from concept art.** An inner building, machine, tower or set piece starts as a standalone blockout, painted over into concept art in one folder per area. The owner picks, and it is built with the picked image open.
- **Images are content and feel references, not blueprints.** They never set positions, proportions or layout.

## What it never does

- Never places furniture, placeholders included. Greybox carries only flat, labelled furniture-zone patches.
- Never dresses, lights, bakes or makes anything playable. No colliders, no spawn, no teleport doors.
- Never builds anything but boxes from code in Unity. A non-box piece gets a parts list for sourcing or modelling.
- Never goes back to 2D plan rounds once the owner has confirmed a 3D blockout.
- Never passes a picked image as input when refining concept art. It changes the prompt text.
- Never changes more than the feedback names after a pick.

Who judges its work: [layout-reviewer](layout-reviewer.md) ranks the shell layouts, plans and greybox variants. The owner picks the look and the layout.

Source: `agents/world-architect.md`.
