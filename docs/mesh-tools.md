# Optional mesh and texture tools (trial)

Open-source tools the kit is **trialling** as options next to its default workflows. None is
required and none replaces a default until a trial on a real world asset proves it (same-camera
before/after render, reviewer SHIP IT) and this file records the result. When you use one, report
the exact command and version, and add a line to "Trial log" below.

|Tool|Use it for|Where it fits|
|---|---|---|
|Building Tools|parametric walls, floors, windows, doors in Blender|`blender-modeler` shells|
|PyMeshLab|scripted cleanup and repair, quality decimation|Tripo/scan cleanup, `blender-optimizer` pre-pass|
|AutoRemesher|dense/messy mesh → clean quads|organic Tripo props before UV + bake|
|xatlas|lightmap UV2 unwrap and packing|any Blender-authored UV2|
|Material Maker|procedural tiling PBR materials|`materials-shaders` texture sets|

## Building Tools

Blender add-on (ranjian0/building_tools, GPL-3.0). Install the release zip through
Preferences → Add-ons; check it supports the installed Blender version first (it lags behind
Blender releases). Generates floorplans, floors, walls, windows, doors, balconies, stairs and roofs
as editable mesh.

- Option for **shell blockouts** of simple buildings, never a shortcut past the shell rules: after
  generation, apply everything, weld (merge by distance ~1 mm), delete hidden/coplanar interior faces,
  check face orientation, set ×0.8 scale against the approved greybox (doors stay ≥ 2.1 m), then
  author UV0 (world-metre) and UV2 as for any shell.
- Generated window/door pieces may overlap the wall; boolean or rebuild them so nothing z-fights.

## PyMeshLab

MeshLab's Python API (cnr-isti-vclab/PyMeshLab, GPL-3.0). `pip install pymeshlab` in a normal
Python (not Blender's). Runs headless; good for batch jobs.

```python
import pymeshlab as ml
ms = ml.MeshSet(); ms.load_new_mesh("in.obj")
ms.meshing_remove_duplicate_vertices(); ms.meshing_remove_unreferenced_vertices()
ms.meshing_remove_null_faces(); ms.meshing_repair_non_manifold_edges()
ms.meshing_close_holes(maxholesize=30)
# textured mesh: keeps UV0 wedge coords; plain meshes: meshing_decimation_quadric_edge_collapse
ms.meshing_decimation_quadric_edge_collapse_with_texture(targetfacenum=8000, preserveboundary=True)
ms.save_current_mesh("out.obj")
```

- **Keeps one UV set at most.** Never use it on a mesh whose existing UV2 must survive (the
  `blender-optimizer` drop-in path, anything already baked); use it before UV2 is authored.
- Filter names change between versions: list them with `ml.print_filter_list()` /
  `ml.print_filter_parameter_list("<name>")` rather than guessing.

## AutoRemesher

Standalone quad remesher (huxingyi/autoremesher, MIT; Windows release build). GUI first; check the
release for a command-line mode before planning an unattended run, otherwise it is a user step.

- Output has **no UVs and no texture**: the remeshed mesh needs a new UV0, then a selected-to-active
  bake of the original's texture (and normals if wanted) in Blender, then UV2. Budget the bake.
- Never for fumos/plushies: their lesson is to keep Tripo's mesh and UV0 untouched
  (`fumo-plushie` skill).
- Worth it for organic props whose Tripo triangulation gives blotchy UV2 or bad shading; for hard
  surface, Blender's own cleanup + `blender-optimizer` is usually enough.

## xatlas

UV unwrap + pack library (jpcy/xatlas, MIT; Python bindings `xatlas`, mworchel, MIT). Install into
Blender's Python: `<blender>/<ver>/python/bin/python -m pip install --user xatlas`.

- Working reference: `.omp/skills/fumo-plushie/scripts/retopo_prep.py` (charts, pack options,
  writes a `UVMap_Lightmap` layer, keeps triangle order and UV0). Copy and adapt it; don't rewrite.
- Import the FBX with **Generate Lightmap UVs off** so Unity keeps it. On generated/organic meshes
  Unity's own UV2 filled only 2–3 % of the chart; xatlas packs far tighter.
- Bakery has its own xatlas unwrapper/packer options; this is the Blender-side, per-mesh path.

## Material Maker

Procedural PBR material authoring (RodZill4/material-maker, MIT; Godot-based app). Exports albedo,
normal, roughness, metallic, AO, height maps.

- Option when no library/scan texture fits a tiling surface. Convert the export into the shader's
  channel packing (Standard: metallic in R, smoothness in A) per `materials-shaders` §2 B, at the
  size texture-decisions.md allows; seamless tiling must be checked at the farthest view.
- GUI app; check the installed version for command-line export before scripting it.

## Trial log

One line per trial: date, project, asset, tool + version, command, result (reviewer verdict,
numbers), keep/drop. Tools that prove out get promoted into the owning agent or skill as a default.

- (none yet)
