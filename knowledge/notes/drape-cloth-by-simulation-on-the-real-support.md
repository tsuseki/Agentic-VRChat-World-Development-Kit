---
title: Drape cloth by simulation on the real support mesh, never by hand-shaping a sheet
topic: blender-modeling
tags: [cloth simulation, drape, blanket, throw, towel, soft goods, headless Blender, fit check]
summary: Hand-shaped flat blankets were rejected as stiff boards; a cloth simulation run on the real support model, finished with a measured gap and strain check, gave a drape that was accepted.
---
**Symptom:** A blanket or throw built by bending or bevelling a flat sheet reads as a stiff board laid on the furniture: straight edges, even folds, corners that hover, parts cutting into the seat. Reshaping it by hand does not fix the read.

**Cause:** A real drape is the result of gravity, the cloth's own length and the exact shape underneath. A script that places vertices cannot guess it, and a sheet modelled without the support does not fit the support.

**Fix / rule:** Draped cloth (throws, blankets, towels, curtains, tablecloths, flags, nets, hammock cloth) is made by cloth simulation in headless Blender on the real model it lies on. Recipe: `.omp/agents/blender-modeler.md` "Draped cloth". In short:

1. Import the real support model and simulate in its model space, so both fit at the same transform. Put a collision-only solid under thin sheets (cloth tunnels through a 1 mm seat); never export it.
2. Start from a flat grid at the cloth's real size, about 2 cm cells, pre-rumpled to about 0.92 of its length, a little above the support.
3. Simulate with self-collision (quality about 10, about 200 frames) until the last frames move under 1 mm.
4. Snap vertices, triangle centres and edge midpoints out to thickness + 2.5 mm from the support, pull back edges stretched past 3 %, regrid to the budget, solidify to the real thickness (a wool throw about 10 mm).
5. UV0 from the flat sheet (0..1 = the whole cloth), UV2 non-overlapping.

Stuffed soft goods (pillows, cushions, plush) are not cloth-simulated: source or generate them.

**Verify:** Measured on the result, against the support: cloth points inside the support 0, support vertices inside the cloth 0, the minimum gap, edge strain p99 near 1.0, last-frame movement under 1 mm. Then a 0.5 m close-up from eye height, opened and looked at: folds vary, edges hang, nothing hovers or cuts in.

**Pitfalls:** Stepping frames with `scene.frame_set()` lets the cloth fall through colliders; bake the point cache instead.

**Related:** `blender-fbx-export-and-modeling-recipes.md` (headless cloth bake, friction and pinning).
