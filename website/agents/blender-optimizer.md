# blender-optimizer

![Two near-identical renders of a dark treadmill from the same camera](img/optimizer-before-after-treadmill.jpg)
/// caption
Before (left) and after (right) from the same camera at 1.5 m: a gym treadmill from the kit's first optimizer run (Penthouse). The whole run took 9 machines from 212 k to 80 k triangles and from 36 to 9 material slots.
///

The blender-optimizer makes existing rigid models cheaper: fewer triangles and fewer materials, with nothing a player would notice. It keeps the position, size, orientation and baked lighting layout, so the world needs no new bake.

## When it runs

When a rigid model costs too much. Usually the [asset-reviewer](asset-reviewer.md) sends an over-budget model here, or performance work finds a heavy one. It replaces the version players see up close.

## What it does, in order

1. **Takes stock** in Unity, without changing anything.
2. **Exports the mesh Unity actually draws.**
3. **Cleans without loss:** welds duplicate points, deletes faces nobody can see, merges flat areas.
4. **Reduces, within a limit.** The shape keeps at least 90 % of its volume. A model that cannot hold that at a low count gets a higher budget.
5. **Merges materials.** Goal: one material per object, two when a transparent part is needed.
6. **Proves it looks the same.** The same camera, before and after, from the closest a player gets, from twice and four times that distance, and from four sides.
7. **Saves a new file** next to the original, as a drop-in replacement.
8. **Sends it through the model gate.**
9. **Swaps it in Unity** only after the gate passes, and keeps the old version so the swap can be undone.
10. **Checks the scene again** for flicker and for attachments that came loose.

## What you get from it

Per object: triangles and materials before and after, the before-and-after pictures and anything that changed visibly, and whether the baked lighting was kept.

## What it never does

- Never touches avatars or anything that bends or is animated. Avatars go to [blender-modeler](blender-modeler.md).
- Never models new assets.
- Never builds the simpler distance versions of a model. [perf-optimizer](perf-optimizer.md) does that in Unity.
- Never overwrites the original file.
- Never fixes broken lighting with a new bake unless you allowed one.

Who judges its work: [asset-reviewer](asset-reviewer.md) on the new file, then [final-reviewer](final-reviewer.md) for any visible change during performance work.

Full instructions: [blender-optimizer on GitHub](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit/blob/main/agents/blender-optimizer.md).
