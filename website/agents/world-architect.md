# world-architect

![Three grey block models of the same mall with three different roofs: barrel vaults, a flat glass grid, an octagonal dome](img/shell-layouts-three-variants.jpg)
/// caption
Three shell layouts for the mall of a roleplay world, captured in the Unity scene. They differ in organisation. The owner picks one.
///

The world-architect designs the structure and feel of a world before anything is built. It makes the concept art, the building shells, the zoning and the greybox. It never places furniture.

A greybox is a rough grey block model of the world, built to check sizes and routes.

## When it runs

| Stage | What it makes for you to see |
|---|---|
| A.3 concept, layout track | 2 to 3 shell layouts as rough blocks in the Unity scene, shown as plain captures |
| A.3 concept, style track | concept art, then style rounds: a palette sheet, a materials sheet, a lighting and time-of-day view |
| B.1 floor plan | 2 to 3 zoning variants inside the picked shell: what each room is for, doors, routes, rough furniture zones |
| B.2 greybox | 3 to 4 greybox variants side by side, then the pick refined in 3D |

## What you get from it

- **Concept art** with a short pitch per idea: the idea, its signature feature, its strengths and its tradeoffs.
- **Layout variants** that really differ: one safe, one contrarian, never three versions of the same plan.
- **Key numbers** per variant: footprint, ceiling heights, path widths, how far the world extends, and how far players will see.
- Unique names for every variant. A new round never restarts at A, B, C while older variants are still around, so "B" always means one thing.

## Rules it works by

- **Never a single box.** A building is a composition of volumes, each with a reason. Nothing floats.
- **Scale from the reference eye height**, 1.3 m by default. Shells, outdoor features and decor are real size ×0.8. Furniture zones are sized for real-size furniture. Ceilings, doors, stairs and paths never drop below their collision minimums.
- **Private rooms are teleport islands**, at least 200 m from the main area and from each other, because VRChat voices pass through walls.
- **World size:** cuddle zones under 256 m and any occupied space under 512 m from the world's centre.
- **Images are content and feel, never blueprints.** Concept art sets what is there and the mood. Positions, proportions and layout come from the picked shell and the greybox.
- **Every set piece starts as a blockout.** An inner building, tower or machine is blocked out, repainted into concept art, and you pick before it is built.
- An event world is designed from the event's function. World size, clip planes, teleport islands, collision and budgets still apply.

## What it never does

- Never places furniture, placeholders included. A greybox carries only flat, labelled furniture-zone patches.
- Never dresses, lights, bakes or makes anything playable.
- Never builds anything but plain boxes inside Unity. Anything more complex goes on a list for sourcing or modelling.
- Never goes back to 2D plan rounds once you have confirmed a 3D blockout.
- Never feeds a picked image back in when refining concept art. It changes the description instead.
- Never changes more than your feedback names after a pick.

Who judges its work: [layout-reviewer](layout-reviewer.md) ranks the shell layouts, plans and greybox variants. You pick the look and the layout.

Full instructions: [world-architect on GitHub](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit/blob/main/agents/world-architect.md).
