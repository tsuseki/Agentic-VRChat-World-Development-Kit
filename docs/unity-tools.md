# Unity agent tools (`com.awdk.agenttools`)

An Editor-only UPM package in [.omp/unity-package/com.awdk.agenttools/](../unity-package/com.awdk.agenttools/).
Install: [bootstrap.md §3](bootstrap.md#3-wire-it). Package 0.4.0 ships ZFightScan, ZFightRender,
WorldCapture, PerfSample, WorldAudit, LightmapUV2Audit, PropGate with its seven checks, and
WorldUploader; LightVolumeAudit, PillowRestCheck and PillowSnap are specified below but not shipped yet. No hard dependency on the VRChat SDK (VRC types
are resolved by name via reflection; WorldUploader has its own asmdef that only compiles with the
worlds SDK), so it compiles in any 2022.3 project.

## Conventions

- Namespace `AWDK.AgentTools`. Every entry point is static and returns a plain-text
  report; call it from a bridge `eval` call:
  `return AWDK.AgentTools.ZFightScan.Status();`
  The wrapper's C# traps (ambiguous `Object`, unqualified `EditorSceneManager`, a bridge's blocked text patterns) and the
  one-`delayCall` launch for editor-blocking jobs: `.omp/skills/unity-editor-bridge/SKILL.md` §0, §2–§3.
- **Two-phase async.** Long work never blocks the editor more than ~2 s per call: `Start(...)`
  returns `STARTED ...` and the work is time-sliced on `EditorApplication.update`; poll `Status()`
  until it returns the final report. A timed-out bridge call is re-polled, never re-started (the idea
  comes from [Atelier](https://github.com/Ryan6-VRC/atelier)'s two-phase tools).
- Read-only unless stated. Numbers are parsed and printed with `InvariantCulture`.
- Paths: `rootPath` is a hierarchy path (`Building/Floor1`); `null` = whole loaded scene. The PropGate checks
  take several paths separated by `;`.

## ZFightScan: geometric z-fighting gate

```
ZFightScan.Start(string rootPath = null, float planeEps = 0.0015f, float minOverlapArea = 0.0004f,
                 bool includeSelf = false, bool includeOppositeFacing = false)   // → "STARTED ..."
ZFightScan.Status()   // → "STATE=running progress=.." or the report ending "PAIRS=<n> COMPLETE"
ZFightScan.RunBlocking(..., double maxSeconds)   // tests only
```

Finds same-facing coplanar triangle pairs from different renderers (or the same renderer with
`includeSelf`) whose overlap area ≥ `minOverlapArea` m². A hierarchical uniform grid (exact far from
the origin) and per-renderer groups keep it near-linear; overlap is measured by 2D polygon clipping. Each pair lists both
object paths, the plane and the overlap area. Gate: fix every pair ≥ 4 cm² on a player-visible
surface, re-run until `PAIRS=0 COMPLETE`. Only a report ending `PAIRS=0 COMPLETE` is clean. Other
endings mean re-run: `PAIRS=<n> PARTIAL (cancelled)` or `PARTIAL (superseded by a new Start())`
(someone else started a scan, so never start a second one while one is running), `ABORTED ...`,
`ERROR ...`, or `STATE=idle ...` (a script reload dropped the job). `ZFightScan.Cancel()` stops a
running scan.

Cost: a whole large outdoor world took ~330 s. When verifying a fix, scan only the roots you changed.

## ZFightRender: image-based z-fighting detector

```
ZFightRender.Start(string outDir, string shotsJson)
ZFightRender.Status()
```

Same `shotsJson` as `WorldCapture`. For each shot, draws every visible opaque MeshRenderer
off-screen in a flat per-renderer ID colour, in two passes: (1) the visible surface per pixel (ID +
linear eye depth, normal depth test); (2) every fragment of a *different* renderer whose eye depth is
within the tie tolerance of the visible surface is flagged with its ID. The tolerance at eye depth
`d`, with `C` the largest per-axis |coordinate| of the shot's camera, is
`tol = max(MinTolerance, DepthSteps * e)` where `e` depends on `DepthFormat`:

- `ZDepthFormat.Float32ReversedZ` (default; VRChat PC, measured D32_SFloat reversed-Z on 2022.3
  D3D11): `e = 2^-24 * C + 2^-23 * d`, float32 position rounding plus float depth precision,
  independent of the near clip. It bounds every separation measured in
  [clip-planes-and-precision.md](../skills/clip-planes/references/clip-planes-and-precision.md) §2.3.
- `ZDepthFormat.Fixed24` (conservative; Android/Quest and other non-reversed platforms):
  `e = 2^-24 * C + d² / (NearClip * 2^24)`.

Defaults: `DepthFormat = Float32ReversedZ`, `NearClip = 0.01` (used only by `Fixed24`; VRChat clamps
the runtime near to 0.001–0.05 m), `DepthSteps = 2`, `MinTolerance = 0.05 mm`. All are public static
fields. `ZFightRender.Tolerance(d, cameraCoord = 0)` returns the value.

| Camera | 1 m | 4 m | 20 m | 100 m |
|---|---|---|---|---|
| PC, at origin | 0.05 mm | 0.05 mm | 0.05 mm | 0.05 mm |
| PC, C = 500 m | 0.060 mm | 0.061 mm | 0.064 mm | 0.083 mm |
| Fixed24, near 0.01, at origin | 0.05 mm | 0.19 mm | 4.8 mm | 119 mm |

On PC only exactly or effectively coplanar pairs are flagged. It does not re-render at nudged
near/far planes: measured, that flips only ~0.2 % of a coplanar overlap. Writes `<name>_zmask.png`
(z-fight pixels magenta) and reports the tolerance model, then per shot pixel counts, bounding boxes,
`tol@20m` and renderer pairs, ending
`SHOTS=<n> ZFIGHT_PIXELS=<total> COMPLETE`. Not covered: skinned meshes, terrain, particles,
transparent queues; overlaps inside one renderer need `ZFightScan` with `includeSelf`. Use both:
the scan finds every coplanar overlap, the render shows which are visible.

## WorldCapture: screenshots

```
WorldCapture.Shoot(string outDir, string shotsJson)
WorldCapture.Status()
```

`shotsJson`: `[{"name":"01_wide","pos":[x,y,z],"look":[x,y,z],"fov":60,"w":1600,"h":900}]`, with optional
`"near"` / `"far"` (defaults 0.03 / 1000; other defaults fov 60, 1600×900, max 8192 px per side). Poll `Status()`
until the report ends `SHOTS=<n> COMPLETE`. Uses one persistent `__CapCam__` (destroying a camera after `Render()`
crashes the editor), renders with occlusion culling off (baked occlusion data still holds moved statics at their old
bounds) and adds no lights. Shots land as `outDir/<name>.jpg` (quality `WorldCapture.JpgQuality`, 90); add
`"png":true` to a shot for a lossless `<name>.png` (pixel-diff proofs only). Sweep `__*__` objects before saving the scene.

- **Quoting JSON inside bridge `eval`:** write it with single quotes in the C# string and convert:
  `WorldCapture.Shoot(dir, "[{'name':'01','pos':[0,1.3,0],'look':[0,1.3,5]}]".Replace('\'', '"'))`.
- **LOD cross-fade is not settled.** Freshly registered LODGroups start mid-fade and a capture camera's fade state can
  follow the editor camera, so trees show grey dither right after a camera jump. Before a shot pass set every
  `LODGroup.crossFadeAnimationDuration = 0.001f` and take 2–3 throwaway shots of the first pose; restore 0.5
  afterwards. For before/after pixel diffs set every `LODGroup.fadeMode = None` and restore it after `COMPLETE`
  (recipe: `vrchat-world-optimization` SKILL.md "The structural fix" step 7).

## PerfSample: play-mode performance

```
PerfSample.Start(string outJson, float settleSeconds = 15, int warmupFrames = 40, int frames = 200,
                 string disableRootsCsv = null)
PerfSample.Status()
```

Play mode only. Waits `settleSeconds`, skips `warmupFrames`, then samples `Camera.Render` and
`BehaviourUpdate` recorders, GPU frame time (FrameTimingManager), and draw calls/batches/tris
(UnityStats via reflection). Writes `outJson`. Mutates only during play mode, which reverts on exit.

- **Rank by `mainThreadMs`** (the JSON also holds `cpuFrameMs`, `cameraRenderMs`, `behaviourUpdateMs`, `gpuFrameMs`,
  draws, batches, SetPass, tris); the in-game FPS factor in `perf_grade.py` is fitted on it. `gpuFrameMs` can sit at
  a hardware floor in the editor; a run where it jumps off that floor mid-run was contended by another process:
  discard it.
- **Several poses in one play session:** `.omp/skills/vrchat-world-optimization/scripts/perf_tour.cs.txt`.

- **It measures whatever cameras render.** It takes no camera or position. For a viewpoint sample,
  first (in play mode, via bridge `eval`) move the ClientSim player, or the main camera if there
  is no player, to the viewpoint's position and look direction; close or minimise the Scene view
  (it renders too); then call `Start`. Use the same position/look for every A/B sample.
- **`disableRootsCsv` covers renderer cost only**: it sets `Renderer.enabled = false` under each
  root. UdonBehaviours keep updating, particle systems keep simulating (including world
  collision), and reflection probes and post-processing volumes aren't renderers. To attribute
  those, disable the GameObjects or components yourself via bridge `eval` in play mode between
  samples, and re-enable them afterwards.

## WorldAudit: rule checks

```
WorldAudit.Run(string rootPath = null)
```

Reports, with object paths: `VRCStation`/`VRC_Station` components; `VRC_Pickup` with proximity ≠
0.1 or AutoHold ≠ No; realtime or Mixed lights; leftover `__*__` objects; MeshColliders on likely
walkable surfaces; colliders on props; static renderers missing UV2; uncompressed textures on
scene materials; and, on a whole-scene run with a scene descriptor, `NO_JUMPING` when no active
UdonBehaviour's U# source calls `SetJumpImpulse` with a non-zero value. Read-only; quick enough to run synchronously.

Expected findings, not defects: point-sampled data textures that a tool keeps uncompressed by design (e.g. the
merged-cell tables `RGBAFloat`/`RGBAHalf` of `vrchat-world-optimization` `scripts/GroundCells.cs.txt`). Never compress,
resize or mip them; list them as expected in the report.

The prop-collider check depends on names: it flags colliders only under an ancestor whose name
contains `Prop`/`Props`, `Dressing`, `Furniture`, `Decor` or `Clutter` as a separate word
(`Lounge/Props`, `Lounge_Decor`; not `LoungeProps`). Dressing must therefore live under
`<Area>/Props` (or `<Area>/Dressing`); a prop placed elsewhere is invisible to the check.

Two prop colliders are allowed, both recognised by name:

- `LieDownCollider`: a child GameObject of a bed, couch or cuddle platform with a `BoxCollider` on
  its top surface, inactive or disabled in the saved scene and switched on by the world's lie-down
  toggle. Counted on an informational `[LIE_DOWN_COLLIDERS]` line. An enabled one, a trigger, or a
  non-Box collider with that name is a `PROP_COLLIDERS` finding. The audit counts the colliders and checks their
  on/off state only; it does **not** check that every `LieDownCollider` is listed in the world toggle's
  `lieDownColliders` array or that the array has no null entries: check both by script (count in scene = count in
  the toggle's list, 0 nulls).
- `SolidCollider`: a child GameObject of big furniture (big tables, counters, cabinets, wardrobes,
  bookcases) with one always-on `BoxCollider` from the floor to the top surface. Counted on an
  informational `[SOLID_FURNITURE_COLLIDERS]` line. A disabled or inactive one, a trigger, or a
  non-Box collider with that name is a `PROP_COLLIDERS` finding. The audit can't tell big furniture
  from small; the dressing-reviewer checks that.

## LightmapUV2Audit: lightmap layout per renderer

```
LightmapUV2Audit.Run(string rootPath, string outTsv)     // synchronous: one room or a few hundred renderers
LightmapUV2Audit.Start(string rootPath, string outTsv)   // time-sliced job for a whole scene
LightmapUV2Audit.Status()                                 // "RUNNING <done>/<total>", then "DONE" with the flag counts
```

Read-only. `rootPath` empty = whole scene. One TSV row per MeshRenderer: texels, chart sizes, share
of its atlas and a `flags` column (`UV2_INVALID`, `FRAG_TRIS`, `FRAG_CHARTS`, `SUBMESH_STARVED`,
`HOG`, `TRANSPARENT_L`, `TOO_SMALL`, `SHORT_SIDE`, `DUP_TRIS`, `GUTTER`, `NEG_SO`, `NONFINITE_SO`,
`UNGROUPED`, `SELECTOR_ON_P`, `LOD_GROUP`, `GI_SCREEN`). Columns, thresholds and the fix per flag:
`.omp/skills/lightmap-allocation/references/audit.md`. It runs before a bake, and the
final-reviewer runs it again after one.

## PropGate: measured prop checks

```
PropGate.Start(string rootPath, string outDir, string supportRoots = null)   // → "STARTED ..."
PropGate.Status()    // one line per check, then "PROPGATE ... CHECKS=7 FINDINGS=<n> BLOCKERS=<n> COMPLETE"
<Check>.Start(rootPath, outDir) / <Check>.Status() / <Check>.Cancel()      // one check alone, same file name
```

Runs the seven checks below on one root and writes their TSVs plus `<outDir>/propgate_summary.tsv`
(`check, state, findings, blockers, rows, seconds, file, counts`).

- `rootPath` `null`: whole scene. For ContactSweep, OverhangCheck and UnlitPropAudit `null` means everything
  under a `Props` / `Dressing` / `Furniture` / `Decor` / `Clutter` ancestor (the WorldAudit name rule).
- `supportRoots`: what props may rest on, `;`-separated; `null` = whole scene.
- Every TSV starts with a `class` column. `FINDINGS` counts rows to fix or explain, `BLOCKERS` the classes
  marked **bold** below. Fix the cause, or name the row with its reason in the hand-off.
- Only a last line ending `COMPLETE` counts. `INCOMPLETE (...)`, `PARTIAL (...)`, `ERROR ...` or `STATE=idle`: re-run.
- The checks locate defects. Zero findings never says the result looks right.
- Read-only: no camera, no object created, nothing saved. Run in edit mode; in play mode static-batched
  renderers are skipped (only ParticleAudit is meant for play mode).
- **Prop** = the nearest prefab instance root of a renderer, else its LODGroup, else the renderer itself.
  An unpacked multi-part prop is measured part by part: keep props as prefab instances.
- **Visible surface** = the triangles of drawn MeshRenderers (enabled, active, not EditorOnly, not
  ShadowsOnly, LOD0) plus Terrain heights. No colliders, no bounding boxes, no skinned meshes, no terrain holes.
- Tests with planted defects: `Tests/Editor/GateTests.cs`.

### MeshScan → `meshscan.tsv`

One row per distinct mesh (MeshFilter and SkinnedMeshRenderer, inactive included).

- Columns: `class, visible, mesh, asset, instances, tris, size, parts, closed_parts, open_edges, nonmanifold,
  winding_edges, degenerate_tris, inverted_parts, inward_tris, inward_sampled, normal_flip, exposed, example,
  example_pos, note`.
- Classes: `A` (inverted closed part, winding edge, inward-facing triangle, or vertex normals against the
  winding), `B` (open edges), `C` (non-manifold only), `OK`, `SKIPPED`, **`ERROR`**. **`A` or `B` with
  `visible=yes`** is a blocker.
- `visible`: the culled side of a defect triangle (the lit side for a normal flip) has 0.75 m of clear air in
  some direction and a surface to stand on within 3 m below that air, at one of the first 3 drawn instances.
  `exposed` = probes that passed / probes made. `n/a` = no drawn MeshRenderer instance. Materials with
  `_Cull`, `_CullMode` or `_Culling` set to Off show no hole and are not probed.
- Thresholds: weld grid 0.1 mm in mesh space; up to 300 parity rays per closed part; `MeshScan.MaxTriangles`
  300000 (larger meshes are `SKIPPED`).
- Cannot see: a crude or faceted shape that is closed, a missing rim or thickness, holes too narrow for the
  25 probe directions, defects on meshes drawn only by skinned renderers, two-sided shaders that use another
  property name. `visible=no` means not exposed where probed, not proven hidden.

### ContactSweep → `contact.tsv`

```
ContactSweep.Start(rootPath, outDir, supportRoots = null, floatTol = 0.01f, sinkTol = 0.02f, maxSupport = 0.6f)
```

One row per prop: up to 24 points on its underside (vertices and face points within 3 cm of its lowest
vertex) probed straight down and up against the visible surface.

- Columns: `class, gap_m, gap_max_m, sink_m, samples, unsupported, min_y, scale, prop, mesh, support, position`.
- Classes: **`FLOAT`** (closest contact more than 1 cm above its support), **`SUNK`** (a point more than 2 cm
  under an opaque top-facing surface), **`NOSUPPORT`** (nothing top-facing within 0.6 m below), `JOINT`
  (`FLOAT` or `NOSUPPORT` on a prop that declares `Joint_*` points: JointCheck measures it), `OK`.
- `scale` is the prop root's lossy scale; the summary counts `scaled=<n>` props that are not 1,1,1.
- Transparent surfaces (queue above 2500) carry props but are never something a prop is sunk into.
- Cannot see: burial deeper than 0.3 m (shows as `NOSUPPORT` or a wrong support), a prop leaning on a wall,
  one-sided sheets hanging over a prop within 0.3 m (false `SUNK`), contact on skinned meshes, whether the
  support is the intended one (read the `support` column).

### OverhangCheck → `overhang.tsv`

```
OverhangCheck.Start(rootPath, outDir, supportRoots = null, supportGap = 0.05f, minShare = 0.10f)
```

One row per prop: up to 40 underside points; a point is supported when a top-facing surface lies within 5 cm below.

- Columns: `class, unsupported_share, samples, unsupported, min_y, prop, mesh, support, hangs_at, position`
  (`hangs_at` = centre of the unsupported points).
- Classes: **`OVERHANG`** (10 % or more of the points unsupported, but not all), `HANGING` (none supported;
  `JOINT` when the prop declares joints), `OK`.
- Cannot see: an overhang over water or glass flush with its rim (transparent surfaces carry), a footprint
  narrower than the 2 cm point spacing.

### ParticleAudit → `particles.tsv`

```
ParticleAudit.Start(rootPath, outDir, maxSize = 0.5f, areaSize = 2f, outsideTol = 0.02f)
```

One row per ParticleSystem (inactive included); classes are joined with `|`.

- Columns: `class, system, active, render_mode, material, shader, texture, max_size_m, emit_center, emit_size,
  reach_m, volume, outside_m, live_outside_m, max_particles`.
- Classes: **`NO_MATERIAL`**, **`ERROR_SHADER`**, **`NO_TEXTURE`** (billboard with no texture: squares),
  **`OPAQUE`** (billboard on a material with queue below 2450: squares), **`EMITS_OUTSIDE`** (emission shape
  leaves its volume by more than 2 cm), **`LIVE_OUTSIDE`** (play mode: live particle bounds leave it),
  `OVERSIZE` (start size × size-over-lifetime × scale above 0.5 m), `UNDECLARED_AREA` (emission shape 2 m or
  wider with no volume), `NOT_RENDERED`, `OK`.
- **Declaring the volume:** an empty child named `ParticleVolume` (tag EditorOnly) on the system or on the
  nearest ancestor that groups the effect. Its transform is the box: centre = position, size = scale.
- `reach_m` = start speed × lifetime, for the reviewer; it is not tested.
- Cannot see: a texture that is itself a square or has no alpha, particles on the wrong surface inside the
  volume, travel in edit mode (run it in play mode for `LIVE_OUTSIDE`), Sprite shapes, sub-emitters, VFX Graph.

### UnlitPropAudit → `unlit.tsv`

One row per material that has a finding, over drawn MeshRenderers and SkinnedMeshRenderers (3D text skipped).

- Columns: `class, material, shader, lightmodes, emission, uses, not_lamp_uses, probes_off_uses, example,
  material_asset`.
- Classes: **`ERROR_SHADER`**, **`UNLIT`** (no pass with a Built-in lit LightMode, or `unlit` in the shader
  name), **`EMISSIVE_NOT_LAMP`** (emission on, brightest channel 0.02 or more, used by a renderer with no lamp
  evidence), `EMISSIVE_LAMP` (info), `PROBES_OFF` (renderer neither lightmapped nor probe-lit: ambient only).
- Lamp evidence: `lamp, light, lantern, bulb, torch, candle, flame, fire, neon, screen, glow, ember, lava` in
  the object, prop or material name, or a Light component inside the prop.
- Emission switch: `_UseEmission` or `_EnableEmission` where the shader has one, else the `_EMISSION` keyword,
  else on; colour from `_EmissionColor`.
- Cannot see: a lit shader that looks flat (no normals, wrong probes, black lightmap), emission under other
  property names, a black emission map under a bright colour, whether a named lamp really is one.

### GeneratedMeshCensus → `generated.tsv`

One row per distinct scene mesh with no model file behind it and more than a box's 12 triangles.

- Columns: `class, mesh, tris, origin, instances, size, example`.
- Classes: **`SCENE_MESH`** (stored in the scene), **`PROBUILDER`**, **`PRIMITIVE`** (Unity sphere, capsule,
  cylinder), `MESH_ASSET` (a `.asset`/`.mesh` written by a script or tool: name the generator),
  `BOX_ASSEMBLY` (3 or more box meshes under one parent: `example` is the parent).
- Not listed, only counted: model imports (ModelImporter, glTF, VRM, USD, Alembic), single boxes, Unity Plane and Quad.
- Cannot see: a complex shape someone exported to FBX from generated geometry, an object assembled from
  boxes under different parents, whether a listed mesh is an allowed box-like piece.

### JointCheck → `joints.tsv`

One row per transform named `Joint_<name>`: the point where its parent part must touch something else.
Measured from the point to the nearest visible surface that is not on or under the joint's parent.

- Columns: `class, joint, gap_mm, embed_mm, max_gap_mm, max_embed_mm, target, attaches_to, spec, own_dist_mm,
  editor_only, active, owner, position, model`.
- Classes: **`OPEN`** (gap above the maximum), **`DEEP`** (embedded deeper than allowed), **`NO_TARGET`**
  (nothing within `JointCheck.SearchRadius` 0.25 m), **`DETACHED`** (the point is more than 10 mm from its own
  part), **`MISSING`** (declared in the sidecar, absent under a scene instance of the model), **`BAD_SPEC`**,
  `INACTIVE` (not measured), `OK`.
- Cannot see: whether the nearest surface is the intended target (read `target`, or pin it with `__to_`),
  joints of unpacked models against their sidecar, skinned targets, a joint nobody declared.

**Joint encoding.**

| Where | Form | Rule |
|---|---|---|
| Model file | empty `Joint_<name>`, child of the part it belongs to | the point lies on that part's surface at the contact; everything on or under the parent is "self" |
| Scene | the same empty, tagged EditorOnly | never deleted, renamed only to add a suffix |
| Sidecar `<Model>.model.json` next to the model file | `"joints": [{"name", "point": [x,y,z], "attaches_to", "max_gap_m", "embed_m"}]` | read by joint name through the prefab link; `attaches_to` is shown, not matched |
| Name suffix (scene-side override) | `Joint_<name>__g<mm>__e<mm>__to_<Target>` | each part optional; decimals as `p` (`g0p5` = 0.5 mm); `__to_` keeps only renderers whose hierarchy path contains `<Target>` |

Limits per joint: name suffix, else sidecar, else 2 mm gap and 20 mm embed (the `spec` column says which). A
trailing `.001` or ` (1)` on the object name is ignored, so joint names are unique per model.

### PillowRestCheck → `pillowrest.tsv`, and PillowSnap (staged, not in the package yet)

Source, tests and move-in steps: `.omp/staging/pillow-rest-check/`. Not compiled in any editor until moved
in; until then the dressing reviewer measures the same by hand. Not yet part of PropGate.

```
PillowRestCheck.Start(rootPath, outDir, patterns = "*Pillow*;*Cushion*;*Bolster*", supportRoots = null, budgetSeconds = 60, cornerShare = 0.15f)
PillowSnap.Seat(pillowPath, sofaPath, side = 1, seed = 0, leanDeg = NaN, frontYawDeg = NaN)   // writes the pillow's pose
```

| Class | Severity | Measured |
|---|---|---|
| **`CORNER_REST`** | blocker | the points within 1 cm of the lowest vertex (vertices plus edge crossings) span under 15 % of its width across its face: a corner, not an edge or a face |
| **`HOVER`** | blocker | closest contact more than 1 cm above the visible surface or a non-trigger collider below, or none within 0.3 m |
| **`PENETRATION`** | blocker | more than 1 cm under its seat's top-facing surface, or into what it leans on |
| **`NO_BACK`** | blocker | upright (face within 45° of vertical) or a bolster, with no surface within 2 cm behind either face |
| `LEAN` / `SAME_POSE` / `BUDGET` | finding | an upright pillow leaning outside 10–30°; the same mesh, scale and rotation as one within 4 m; not measured before `budgetSeconds` ran out |

- One row per soft good: the lowest transform whose name matches a pattern; plural names (`Cushions`) are
  groups. Columns: `class, tilt_deg, gap_m, sink_m, back_gap_m, low_extent_m, width_m, shape, samples, prop,
  mesh, support, back, position`.
- `PillowSnap` turns one pillow onto a long edge leaning back 15–25° (from `seed` and its name), a few degrees in
  toward the middle with a small roll, and slides it down onto the seat, back to the backrest (2 mm) and out to
  the arm (2 cm) of `side` (+1 the sofa's own right, -1 its left, 0 the middle). A bolster lies along the back.
  Undo-recorded, scene marked dirty, not saved.
- Cannot see: skinned pillows, a support or back that is a skinned mesh with no collider, a hidden back behind a
  seat face (the nearest hit decides), soft goods named otherwise (pass `patterns`), whether it looks soft.

## Bake checks

Measured checks of the bake loop (`.omp/skills/bakery-light-baking/SKILL.md` "Bake loop"). They
locate defects after a QUICK or a normal bake; the look check of that loop decides. Rendered
brightness of Light-Volume-lit props against their lightmapped neighbours is not a tool here: it
is the grey-sphere pair of `material-reviewer` criterion 5, which the builder uses the same way.

### bake_fingerprint.py: what a bake rewrote (file-side)

```
python .omp/scripts/bake_fingerprint.py snapshot <project> <before.json> [--root DIR ...] [--watch CATEGORY=GLOB ...]
python .omp/scripts/bake_fingerprint.py compare <before.json> <after.json> [--scope GLOB ...] [--selected] [--atlas-tol 0.10]
```

No editor needed; read-only on the project. `snapshot` hashes the lightmaps, Bakery volume textures,
the Light Volume atlas (with its width × height × depth), light-probe assets and reflection-probe
files; `compare` lists what changed per category and exits 1 on any flag. Flags and patterns:
`.omp/scripts/README.md`. Take the first snapshot before the bake and one after every post-bake
sequence.

- Cannot see: anything inside a file (a volume baked dark or hot keeps its size), the volume count
  (only the atlas size), probes or lightmaps under names it does not watch (`NO_FILES`; add
  `--watch`), whether a change is right.

### LightVolumeAudit → `lightvolumes.tsv`, `lv_renderers.tsv` (specified, not implemented)

Not in the package yet: it needs a compile and a test run in an editor, and a compile error in
this package stops every agent's tooling. Until it exists, measure the same thing by hand in short
bridge `eval` calls (export the volume transforms and the renderer bounds, compute containment
outside Unity) and report the same columns and classes.

```
LightVolumeAudit.Start(string rootPath, string outDir, string areaRoots, string refTsv = null)   // → "STARTED ..."
LightVolumeAudit.Status()   // ends "LVAUDIT volumes=<n> active=<n> renderers=<n> FINDINGS=<n> BLOCKERS=<n> COMPLETE"
```

Run before every bake whenever a room, wall, island or shell part was moved, resized, cut or added
since the last bake, and after every bake (`bakery-light-baking` "Light Volumes follow the
geometry", "Post-bake sequence").

- `rootPath`: where to look for Light-Volume-lit renderers (`null` = whole scene).
- `areaRoots`: `;`-separated hierarchy paths, one per room group, building or teleport island (the
  rows of the world's review ledger). An area's **box** is the encapsulated `Renderer.bounds` of
  the static lightmapped renderers under it.
- `refTsv`: the `lightvolumes.tsv` of the last accepted bake, for the `level_ratio` and `moved_m`
  columns.
- **Volume** = every `LightVolume` in the scene, regular or additive (type found by name through
  reflection, like the VRC types). Its box is the unit cube under its transform.
- **Light-Volume-lit renderer** = a drawn MeshRenderer or SkinnedMeshRenderer under `rootPath`
  that is not lightmapped: `receiveGI = LightProbes`, or not `ContributeGI` (P and D of
  `lightmap-allocation` §1).
- A volume's **area** = the area whose box holds the largest share of the volume's box, sampled
  on a 5 × 5 × 5 grid (`area_share`). A renderer's area = the `areaRoots` entry above it.
- A renderer is **inside** a volume when its bounds centre lies in the volume's box.

`lightvolumes.tsv`, one row per volume. Columns: `class, volume, area, area_share, active,
additive, weight, center, size, voxels, baked, l0_mean, ref_l0_mean, level_ratio, moved_m,
lit_renderers, shell_renderers`.

- Classes: **`NO_ROOM`** (`area_share` below 0.5: the volume lies mostly outside every area box,
  so its room is no longer there), **`EMPTY`** (no static lightmapped renderer touches the box
  and no Light-Volume-lit renderer is inside), **`UNBAKED`** (active with no baked texture, a
  texture missing from the atlas, or in Bakery mode not exactly one `Bakery Volume - <name>`
  helper child), **`LEVEL`** (`level_ratio` = `l0_mean` ÷ `ref_l0_mean` outside 0.5–2.0), `MOVED`
  (centre or size more than 1 cm from the `refTsv` row, in `moved_m`: it must have been baked by
  a full Render since, which the `bakery_volume` list of `bake_fingerprint.py compare` shows),
  `OVERHANG` (`area_share` 0.5–0.9: crop it to its room's walls), `INACTIVE`, `OK`.
- `l0_mean`: mean luminance of the volume's first baked texture (L0) on a 5 × 5 × 5 grid of
  `GetPixelBilinear` samples, zero voxels skipped.
- The summary line adds `OVER_CAP` when more than 32 volumes are active.

`lv_renderers.tsv`, one row per Light-Volume-lit renderer with a finding. Columns: `class,
renderer, area, shader, volumes, volume_areas, corners_in, position`.

- Classes: **`OUTSIDE`** (bounds centre in no active baked volume: lit by the fallback probes),
  **`FOREIGN`** (inside volumes, none of them of the renderer's own area; for an island any
  volume of another island or of the main world), `EDGE` (centre in an own-area volume, but fewer
  than 8 bounds corners: `corners_in`), `NO_AREA` (under no `areaRoots` entry: fix the list).
- Starting thresholds, public static fields: `MinAreaShare` 0.5, `OverhangShare` 0.9, `MoveTol`
  0.01 m, `LevelMin` 0.5, `LevelMax` 2.0, `MaxActive` 32.
- Positive control: shift one volume by its own size in memory (no save) and run again; `NO_ROOM`
  on it and `OUTSIDE` or `FOREIGN` on its props must appear. Restore it.
- Tests to ship with it (`Tests/Editor/GateTests.cs` pattern): a planted volume beside its room,
  a planted prop outside every volume, a prop inside another area's volume.
- Cannot see: whether a covered prop looks right (weights and blending of overlapping volumes, a
  light bitmask that leaves the room's lights out, a volume baked from part of the scene by a
  selected-groups render when no `refTsv` is given, the shader's map packing), leaks through thin
  walls between voxels, avatars, coverage of the walk zone at feet, eye and head height (its own
  measure: `bakery-light-baking` lessons-probes), rooms missing from `areaRoots`.

## VideoAudioGate: video players heard at once

`Editor/WorldUpload/VideoAudioGate.cs` (same asmdef as WorldUploader). `VideoAudioGate.Check()` is
read-only and returns `OK ...` or `FAIL ...` with the speakers at fault. An audio filter component on
any AVPro speaker fails, even a disabled one (no falloff and no mute in the client). With two or more AVPro
players, every speaker must be referenced by an active `*AudioZones` script that switches
`AudioSource.enabled` (template `.omp/templates/udon/VideoAudioZones.cs.txt`). It also runs on every
SDK world build and blocks it on `FAIL`. It checks the wiring, not the zone boxes.

## WorldUploader: batch build + upload of worlds

`Editor/WorldUpload/` (own asmdef, compiles only when `com.vrchat.worlds` ≥ 3.8 is installed). The
world counterpart of the Continuous Avatar Uploader: uploads several scenes of one project for the
current build target with no clicks. Scene list: `"Assets/a.unity;Assets/b.unity"`; a new world
needs `"scene|thumb.png"` (existing worlds keep their image and name).

1. `WorldUploader.Plan(list)`: read-only; login, build target, each scene's blueprint ID.
2. `WorldUploader.Start(list)`: refuses on a dirty open scene, `__*__` rig objects or not logged in;
   opens each scene, opens the SDK panel, records the ownership agreement, `BuildAndUpload`. Poll
   `Status()`; `Cancel()` stops before the next world. bridge calls time out while the build blocks the
   editor: re-poll, never re-start.

**Ownership check.** `BuildAndUpload` opens the SDK's "Copyright ownership agreement" modal for every
blueprint not agreed in this editor session and awaits a click; driven by an agent, nobody clicks and
the upload hangs forever. The owner's request to upload is the ownership confirmation (no separate
question), so `Start` records it first through the SDK's own `VRCCopyrightAgreement.Agree` (server
consent + session list) and the SDK's check passes.

Platform switches (Android) are not chained: switch once, then run the whole list per platform.
