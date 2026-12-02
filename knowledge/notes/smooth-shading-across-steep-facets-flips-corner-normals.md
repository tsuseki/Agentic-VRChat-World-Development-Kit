---
title: Smooth shading across steep concave facets gives triangles normals that point against their own face
topic: blender-modeling
tags: [normals, normal_flip, smooth shading, decimate, scan mesh, sharp edges, model gate, MeshScan]
summary: On decimated scan meshes, smooth shading across facets steeper than ~70 degrees averages corner normals past 90 degrees from the triangle, which only a per-triangle corner-normal test catches; mark those edges hard and require normal_flip=0 from the model gate.
---
**Symptom:** the Unity mesh scan (`PropGate` MeshScan, `.omp/docs/unity-tools.md`) reported `normal_flip` triangles on an imported prop made of decimated scan meshes (loose stones), after the Blender-side model gate had passed it with 0 open edges, 0 inward faces and no magenta in the back-face views. Measured on one 6,208-triangle export: 4 triangles, worst normalised dot -0.18.

**Cause:** the whole mesh was shaded smooth. Decimation leaves small triangles tilted steeply against their neighbours in concave pockets; the averaged vertex normal there is dominated by the larger neighbours and ends up more than 90 degrees from the small triangle's own geometric normal. Winding, signed volume and back-face renders are all correct, so every facing check passes; the triangle only lights from the wrong side.

**Fix / rule:** before export, mark edges with a face angle above ~70 degrees sharp (or shade smooth by angle with that limit) so those facets keep their own normals, then export with custom normals as usual. After the fix the same file measured 0, lowest dot +0.39.

**Verify:** `python .omp/scripts/tool.py blender --script .omp/skills/asset-import/scripts/model_gate.py -- --model <file> --out <dir>` prints `normal_flip=<count> normal_flip_min_dot=<dot>`: per imported triangle, the sum of its 3 corner normals dotted with its geometric normal, negative = flip. It must be 0. `--selftest` is the control: a cube with one face's custom normals reversed, round-tripped through FBX, must read 2, a clean cube 0.

**Pitfalls:** test loop triangles, not polygons (a quad can hide one bad triangle), and test the exported file, not the scene: the exporter and importer decide which normals arrive.

**Related:** [inverted-normals-render-as-see-through-sky-in-unity](inverted-normals-render-as-see-through-sky-in-unity.md) is the winding defect; this one leaves winding intact.
