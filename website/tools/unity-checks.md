# Unity checks

![Four frames of wooden stakes ending above the ground, each with a visible gap](img/contact-floating-torch-stakes.jpg)
/// caption
What a contact check is for: torch stakes on Crescent Lagoon that float 12 to 16 cm above the ground. A reviewer measured them and marked them as a blocker.
///

The Unity check tools are a small editor-only package, `com.awdk.agenttools`. Agents call them to measure the open scene, so a claim like "no z-fighting" rests on a number and a file.

The package sits in `unity-package/com.awdk.agenttools/`. It has no hard dependency on the VRChat SDK. How to add it to a project: [install](../start/install.md).

## How a tool is started

Every entry point is a static method that returns a plain-text report. The agent calls it through the editor bridge:

```csharp
return AWDK.AgentTools.ZFightScan.Status();
```

Long work never blocks the editor for more than about 2 s per call:

```mermaid
flowchart LR
    a["Start(...)"] --> b["returns STARTED"]
    b --> c["Status()"]
    c -- still running --> c
    c -- final report --> d[done]
```

- `Start(...)` returns `STARTED ...`. The work is sliced over editor updates.
- The agent polls `Status()` until it returns the final report.
- A call that timed out is polled again, never started again.
- A script recompile or a play-mode domain reload drops a running job. `Status()` then returns `STATE=idle` and the agent starts the job again.
- The tools are read-only unless stated.
- `rootPath` is a hierarchy path such as `Building/Floor1`. `null` means the whole loaded scene. The PropGate checks take several paths separated by `;`.

## Released in the package

Package version 0.4.0 ships these and the PropGate checks further down.

| Tool | Measures | Writes |
|---|---|---|
| `ZFightScan` | overlapping coplanar triangle pairs from different renderers: the cause of z-fighting | a text report ending `PAIRS=<n> COMPLETE` |
| `ZFightRender` | which z-fights are visible from given camera shots | `<name>_zmask.png` per shot, z-fight pixels in magenta; a report ending `SHOTS=<n> ZFIGHT_PIXELS=<total> COMPLETE` |
| `WorldCapture` | nothing: it takes screenshots | `outDir/<name>.jpg` per shot (`"png":true` for a lossless PNG); a report ending `SHOTS=<n> COMPLETE` |
| `PerfSample` | play-mode frame cost: `Camera.Render` time, GPU frame time, draw calls, batches, triangles | one JSON file per sample |
| `WorldAudit` | rule breaks, with object paths | a text report ending `ISSUES=<n>` |
| `LightmapUV2Audit` | each renderer's lightmap layout: texels, chart sizes, share of its atlas | one table (TSV file), one row per renderer; the flag counts as text |
| `WorldUploader` | nothing: it builds and uploads several scenes of one project | the upload itself |

Z-fighting is the flicker you see where two surfaces lie on the same plane.

### ZFightScan

```
ZFightScan.Start(string rootPath = null, float planeEps = 0.0015f, float minOverlapArea = 0.0004f,
                 bool includeSelf = false, bool includeOppositeFacing = false)
ZFightScan.Status()
```

- The gate is to fix every pair of 4 cm² or more on a player-visible surface, then re-run.
- Only a report ending `PAIRS=0 COMPLETE` is clean.
- `PARTIAL`, `ABORTED`, `ERROR` or `STATE=idle` mean re-run.
- Never start a second scan while one is running. `ZFightScan.Cancel()` stops one.
- A whole large outdoor world took about 330 s. To verify a fix, scan only the roots that changed.

### ZFightRender

```
ZFightRender.Start(string outDir, string shotsJson)
ZFightRender.Status()
```

It uses the same shots as `WorldCapture`. The scan finds every coplanar overlap; the render shows which ones a player sees.

Not covered: skinned meshes, terrain, particles, transparent materials. Overlaps inside one renderer need `ZFightScan` with `includeSelf`.

### WorldCapture

```
WorldCapture.Shoot(string outDir, string shotsJson)
WorldCapture.Status()
```

The shots are a JSON list:

```
[{"name":"01_wide","pos":[x,y,z],"look":[x,y,z],"fov":60,"w":1600,"h":900}]
```

- Defaults: fov 60, 1600×900, at most 8192 px per side. Optional `"near"` and `"far"`, default 0.03 and 1000.
- A shot is saved as a JPEG at quality 90 (`WorldCapture.JpgQuality`). `"png":true` on a shot writes a lossless PNG instead, for pixel-diff proofs only.
- It uses one persistent camera object named `__CapCam__`, renders with occlusion culling off and adds no lights.
- Helper objects named `__*__` are swept before the scene is saved.

Review captures are throwaway. On every commit of a world project, `prune_reviews.py` deletes the images of older review rounds and keeps the latest round.

### PerfSample

```
PerfSample.Start(string outJson, float settleSeconds = 15, int warmupFrames = 40, int frames = 200,
                 string disableRootsCsv = null)
PerfSample.Status()
```

- Play mode only. It waits, skips the warm-up frames, then samples.
- It measures whatever the cameras render. The agent moves the player to the viewpoint first.
- `disableRootsCsv` switches renderers off under each root. That is how one part's cost is measured.
- Samples are ranked by `mainThreadMs` and graded with `perf_grade.py`.

### WorldAudit

```
WorldAudit.Run(string rootPath = null)
```

One synchronous call. It reports:

- `VRCStation` components (seat stations),
- pickups with proximity other than 0.1 or AutoHold other than No,
- realtime or Mixed lights,
- leftover `__*__` helper objects,
- MeshColliders on likely walkable surfaces,
- colliders on props,
- static renderers missing a second UV set,
- uncompressed textures on scene materials,
- `NO_JUMPING`, when no script in the world turns jumping on.

The prop-collider check depends on names. It only sees objects under an ancestor whose name contains `Prop` or `Props`, `Dressing`, `Furniture`, `Decor` or `Clutter` as a separate word. That is why dressing lives under `<Area>/Props`.

Two prop colliders are allowed, by name: `LieDownCollider` (off by default, on a bed or couch) and `SolidCollider` (always on, on big furniture).

### LightmapUV2Audit

```
LightmapUV2Audit.Run(string rootPath, string outTsv)
LightmapUV2Audit.Start(string rootPath, string outTsv)
LightmapUV2Audit.Status()
```

`Run` is synchronous, for one room or a few hundred renderers. `Start` is the sliced job for a whole scene; `Status()` returns `RUNNING <done>/<total>`, then `DONE` followed by the flag counts. An empty `rootPath` means the whole scene.

The table has one row per MeshRenderer. Its `flags` column names what is wrong with the renderer's lightmap layout (its UV2):

| Flag | Raised when |
|---|---|
| `UV2_INVALID` | the mesh has no UV2, or values outside 0 to 1 |
| `FRAG_TRIS`, `FRAG_CHARTS` | more than 30 % of the triangles are far smaller than a texel, or more than 50 % of the charts are under 4 texels |
| `SUBMESH_STARVED` | a part with 10 % or more of the surface gets under 5 % of the layout |
| `HOG` | among the ten largest of its atlas and taking more than 10 % of it |
| `TRANSPARENT_L` | a transparent surface is lightmapped |
| `TOO_SMALL`, `SHORT_SIDE` | the object is under 12 cm, or its main face is under 8 texels across |
| `DUP_TRIS`, `GUTTER` | almost every triangle is its own chart, or charts sit closer than the padding |
| `NEG_SO`, `NONFINITE_SO` | the baked scale and offset is negative, or not a finite number |
| `UNGROUPED`, `SELECTOR_ON_P`, `LOD_GROUP`, `GI_SCREEN` | lightmap group, LOD or screen setup errors |

The thresholds and the fix for each flag are in `skills/lightmap-allocation/references/audit.md`. The audit runs before a bake, and the final-reviewer runs it again after one.

### WorldUploader

```
WorldUploader.Plan(list)
WorldUploader.Start(list)
```

It compiles only when the VRChat worlds SDK is installed. `Plan` is read-only. `Start` refuses on a dirty open scene, on leftover `__*__` objects, or when not logged in.

An upload is your decision. When you ask for one, `Start` first records the SDK's copyright ownership agreement, because your request counts as the ownership confirmation.

## PropGate and its checks

`PropGate` runs seven measured checks on one scene root and writes one table (TSV file) per check, plus `propgate_summary.tsv`. A builder runs it on every root it touched before it returns, and each reviewer reruns the checks in its scope.

```
PropGate.Start(string rootPath, string outDir, string supportRoots = null)
PropGate.Status()
```

The final line reads `PROPGATE ... CHECKS=7 FINDINGS=<n> BLOCKERS=<n> COMPLETE`. Only a last line ending `COMPLETE` counts.

| Check | Measures | Blocker classes |
|---|---|---|
| `MeshScan` | each distinct mesh: open edges, inside-out parts, normals against the face, and whether the defect is visible to a player. Writes `meshscan.tsv` | class `A` or `B` with `visible=yes`, `ERROR` |
| `ContactSweep` | each prop's underside against the surface below it. Writes `contact.tsv` | `FLOAT` (more than 1 cm above its support), `SUNK` (more than 2 cm under), `NOSUPPORT` (nothing within 0.6 m below) |
| `OverhangCheck` | how much of a prop's footprint has support. Writes `overhang.tsv` | `OVERHANG` (10 % or more of the points unsupported) |
| `ParticleAudit` | each particle system: material, texture, size, and whether it stays in its declared volume. Writes `particles.tsv` | `NO_MATERIAL`, `ERROR_SHADER`, `NO_TEXTURE`, `OPAQUE`, `EMITS_OUTSIDE`, `LIVE_OUTSIDE` |
| `UnlitPropAudit` | materials that take no scene light, or glow without being a lamp. Writes `unlit.tsv` | `ERROR_SHADER`, `UNLIT`, `EMISSIVE_NOT_LAMP` |
| `GeneratedMeshCensus` | scene meshes with no model file behind them and more than a box's 12 triangles. Writes `generated.tsv` | `SCENE_MESH`, `PROBUILDER`, `PRIMITIVE` |
| `JointCheck` | each declared joint: the gap between the joint point and the surface it must touch. Writes `joints.tsv` | `OPEN`, `DEEP`, `NO_TARGET`, `DETACHED`, `MISSING`, `BAD_SPEC` |

- Each check can also run alone: `<Check>.Start(rootPath, outDir)`, `<Check>.Status()`, `<Check>.Cancel()`.
- The checks are read-only and run in edit mode. Only `ParticleAudit` is meant for play mode too.
- A prop is the nearest prefab instance root of a renderer. An unpacked multi-part prop is measured part by part, so props stay prefab instances.
- The checks locate defects. Zero findings never says the result looks right.
- Each check has a test with a planted defect in the package's `Tests/Editor/GateTests.cs`.

### Declared joints

A joint is a point where one model must touch another: a rope on its ring, a strap on its trunk.

| Where | Form |
|---|---|
| Model file | an empty named `Joint_<name>`, child of the part it belongs to |
| Scene | the same empty, tagged EditorOnly |
| Sidecar `<Model>.model.json` | `"joints": [{"name", "point": [x,y,z], "attaches_to", "max_gap_m", "embed_m"}]` |

Default limits per joint: a 2 mm gap and a 20 mm embed.

### Declared particle volumes

An effect that covers an area declares where it belongs. The builder adds an empty child named `ParticleVolume`, tagged EditorOnly. Its position is the box centre and its scale is the box size.

## Bake checks

These run around a lightmap bake. They point at frames to look at, and the look check of the bake loop decides whether a bake passed. The loop is on [Lighting](../pipeline/lighting.md).

### gpu_bake_gate.py: one bake at a time

```
python .omp/scripts/gpu_bake_gate.py check
python .omp/scripts/gpu_bake_gate.py acquire --owner "<project>/<agent>"
python .omp/scripts/gpu_bake_gate.py release --owner "<project>/<agent>"
```

`check` and `acquire` exit 0 when the GPU is free and 1 when it is busy, with the reasons printed. `acquire` also takes the lock. Busy means any of:

- another agent holds the lock (a lock older than 3 hours counts as stale),
- a Bakery tracer or denoiser process is running,
- GPU utilization averages 60 % or more over a 10 s sample,
- 50 % or more of the VRAM is in use,
- the VRChat client is running,
- `nvidia-smi` is missing, so the script cannot prove the GPU is free.

The agent releases the lock the moment its bake finishes, fails or is cancelled.

### bake_fingerprint.py: what a bake rewrote

```
python .omp/scripts/bake_fingerprint.py snapshot <project> <before.json> [--root DIR ...] [--watch CATEGORY=GLOB ...]
python .omp/scripts/bake_fingerprint.py compare <before.json> <after.json> [--scope GLOB ...] [--selected] [--atlas-tol 0.10]
```

It needs no editor and only reads the project. `snapshot` hashes the lightmaps, the Bakery volume textures, the Light Volume atlas, the light-probe assets and the reflection-probe files. `compare` lists what changed per category and exits 1 when it raises a flag. The agent takes one snapshot before the bake and one after every post-bake sequence.

| Flag | Raised when |
|---|---|
| `LV_ATLAS_SIZE` | the Light Volume atlas changed in bytes or dimensions by more than `--atlas-tol` (10 %) |
| `VOLUME_CHANGED` | with `--selected`: a Bakery volume texture or the atlas changed |
| `PROBES_CHANGED` | with `--selected`: the light-probe asset changed |
| `OUT_OF_SCOPE` | with `--scope`: a lightmap file outside the baked groups changed, appeared or vanished |
| `LIGHTMAP_COUNT` | the number of lightmap files changed |
| `REFLECTION_STALE` | a reflection-probe file is older than the newest lightmap |
| `NO_CHANGE` | no lightmap file changed between the snapshots |
| `NO_FILES` | a category has no files. `--watch` adds a file-name pattern |

`--selected` is for a partial bake, where volumes, atlas and light probes must stay byte-identical. `--root` limits the scan to the world's own folders, because asset packs ship demo scenes with lightmaps of their own.

It cannot see inside a file. A volume baked too dark or too bright keeps its size.

### LightVolumeAudit: specified, not in the package yet

`docs/unity-tools.md` specifies a `LightVolumeAudit` check. It is not in package 0.4.0. Until it is, the agent measures the same thing by hand in short bridge calls and reports the same columns and classes.

It runs before a bake whenever a room, wall or island was moved, resized or added since the last bake, and after every bake. It writes two tables:

| Table | One row per | Blocker classes |
|---|---|---|
| `lightvolumes.tsv` | Light Volume | `NO_ROOM` (the volume lies mostly outside every area), `EMPTY` (nothing in it), `UNBAKED`, `LEVEL` (its brightness is outside 0.5 to 2.0 times the last accepted bake) |
| `lv_renderers.tsv` | renderer lit by Light Volumes that has a finding | `OUTSIDE` (in no baked volume, so lit by the fallback probes), `FOREIGN` (only in volumes of another area or island) |

The summary adds `OVER_CAP` when more than 32 volumes are active.

The full reference, with every column and what each check cannot see, is `docs/unity-tools.md`.
