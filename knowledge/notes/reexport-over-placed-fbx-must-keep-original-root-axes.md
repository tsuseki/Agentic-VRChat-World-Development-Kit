---
title: A repaired FBX swapped in place must keep the original's root axes, units and child transforms
topic: import-fbx-prefabs
tags: [fbx, re-export, in-place swap, root rotation, prefab instance, bakeAxisConversion]
summary: Overwriting a placed FBX with a re-export from another exporter changes the imported root rotation while scene instances keep their old rotation override, so every placed copy tips over; match axes, units and node transforms per file before the swap.
---

**Symptom.** 23 repaired kit models replaced their originals at the same path (same `.meta`). Every
file had passed its geometry review, yet props across the scene lay on their side or sank.

**Cause.** The originals came from several exporters. The re-export used one common setting, so 19
imported roots changed by +90° or 180° about X and 4 files changed their axis or unit declaration.
Prefab instances and placement scripts keep the old identity rotation as an override, so the new
root rotation is never applied. `bakeAxisConversion` did not repair it.

**Fix / rule.**
- Before exporting a replacement, read from the original: axis settings, unit scale, each node's
  pre-rotation and local transform. Match them per file; one export setting does not fit a mixed kit.
- Fix the file, not the instances: rotated instances tip over again when a placement script reruns.
- Keep existing child nodes (sockets, joints) at the same parent and position; extra nodes are fine.
- A file that declares 1 cm units and is imported with `useFileScale` off must keep both.
- A new sha256 needs a new model-gate row, also when only the axes changed.

**Verify.** Snapshot the world bounds and rotation of every instance of the shared files before the
swap and compare after it: 0 moved. Run the transform comparison on the faulty export too; it must
flag it (here 23 of 23).

**Pitfall.** A geometry gate measures each model alone in Blender, where the exporter's axis
conversion is undone on import. It cannot see this fault.
