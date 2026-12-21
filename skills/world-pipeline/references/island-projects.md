# Island projects: building a teleport island in its own Unity project

A teleport island (private room, hidden room, VIP area, separate floor) shares nothing with the main
world but a teleport. It can be built in its own Unity project while the user or another agent works
in the main world's editor, then merged in. The long part (build and reviews, 10 h or more) runs in
parallel; the merge is short (about 30 min plus one bake).

Use it when an island is new or redone from the shell up and the main editor is needed for other
work. A small fix to an existing island is done in the main scene.

## Terms

- **Main project**: the world's project and scene. It owns the decisions, the brief and the upload.
- **Island project**: one extra Unity project per island. One editor each, so islands build in
  parallel with each other and with the main world.

## 1. Setup (once per island)

1. **One project per island**, beside the main project, named `<World><Island>` (the name is also
   the editor bridge instance name, so calls cannot land on the main editor).
2. **Same Unity version and the same package versions** as the main project: resolve VPM packages
   with the package tool, never by hand. Include the editor bridge and `com.awdk.agenttools`.
3. **Copy the shared assets with their `.meta` files**, to the same relative paths, so asset IDs
   stay identical: the lightmapper, Light Volumes and the shaders the world's materials use, the
   video player, the world's Udon scripts with their program assets, and props the island reuses.
   Nothing else: no main-area assets, lightmaps or captures.
4. **Shared copies are read-only** in the island project. A shared asset that needs a change is
   changed in the main project and copied again to every island project.
5. **One island folder**, the same path it will have in the main project
   (`Assets/_World/<World>/<Island>/`). All new work goes there: shell, models, materials,
   textures, the island's own scripts.
6. **One scene, one root** at the origin, named for the island. Everything of the island is under
   that root.
7. `.gitignore`, local git and the size guard as for any project; the project's `AGENTS.md` states
   these rules.
8. Import once, read the log: no `error CS`, shaders compile, the scene opens.

## 2. What stays in the main project

- **Decisions**: one database, the main project's `STEER.jsonl`. Island agents get their decisions
  in the brief and search with `steer.py --project <main project>`.
- **The brief, the lock, the review ledger and the findings ledger**: the world's `WORLD.md` and
  `FINDINGS.jsonl`. Each island has its own ledger rows.
- **Reviewer scratch** (captures, logs, working notes) stays in the island project's `_tmp/` and
  is deleted on SHIP IT; durable verdicts go into the main project's `WORLD.md` review ledger.

## 3. Build (in the island project)

The normal pipeline, with the island as the whole world: shell in Blender, model gate, C.1 passes,
C.2, surfaces, lighting, every reviewer on its stage.

- **One agent mutates each editor.** Two island projects mean two builders at the same time.
- **Stand-ins for the main world**, all under one `__ISLAND_TEST__` object that is never merged:
  a spawn inside the island, the scene descriptor, the movement-settings script, a target for the
  exit teleport, a world-sound source, the settings toggles the island reacts to. They make play
  mode and `playtest-reviewer` possible.
- **Island scripts take their links as fields** (exit target, sound, toggles), so the merge only
  re-points them.
- **Bakes here are QUICK test bakes only**, behind the GPU gate, one at a time across all projects,
  each followed by the whole post-bake sequence and the look check of `bakery-light-baking` "Bake
  loop". The one the builder and orchestrator pass serves `final-reviewer` DRAFT and
  `material-reviewer` DRAFT.
- **Occlusion** is not baked here.
- Design the island at the origin. Its place in the world (distance, float-precision radius, clip
  planes) is checked from the planned island position, not from where it stands in this project.

## 4. Ready to merge

An island is ready when, on one commit of the island project:

- every ledger row of the island is SHIP IT at its gate (model, placement, runtime at C.2, surface
  M1) and its QUICK bake has DRAFT OK from final-reviewer and material-reviewer, no findings case
  open;
- the user has seen it and says it looks good;
- no `__*__` object except `__ISLAND_TEST__`; no realtime or mixed lights; no MeshCollider on
  anything walked on; no seat stations.

Islands merge one at a time. A late island does not hold back a finished one.

## 5. Merge (in the main project, about 30 min plus the bake)

One agent owns the main editor for the whole merge.

1. Commit both projects. Save the root as a prefab in the island folder (without
   `__ISLAND_TEST__`).
2. Copy the island folder into the main project, `.meta` files included. Check that no copied
   asset ID collides with a different asset.
3. Place the prefab at the island's position. Remove the island's old version from the scene, if
   there is one, and its assets once nothing references them.
4. **Re-point the links**: entrance and exit teleports both ways, world sound, settings toggles and
   their Persistence keys, video player toggles, view blockers, the respawn height.
   **Video player on the island:** add its speakers and a zone to the main scene's `VideoAudioZones`
   (hard rule 16); the island project had one player, so nothing there showed the overlap.
   **Mirror far clip:** the main scene has a `MirrorFarClip` object (`.omp/templates/mirror-far-clip/`);
   install it now if it doesn't, and add the tilted-personal-mirror row to `BUILD_AND_TEST.md`.
5. **Lightmap group**: the island gets its own group in the main scene.
6. **Bake** the island's group only (the main area keeps its lightmaps) by the bake loop
   (`bakery-light-baking` "Bake loop": QUICK first, and its "Partial bakes" list proves the main
   area unchanged), then reflection probes, then Light Volumes re-done from the full scene with
   the island's volume at the island's position, then occlusion.
7. `PropGate` on the island root; sweep `__*__`; realtime and mixed light count 0.

## 6. After the merge

The island's rows are unreviewed again for everything the merge changed:

| Gate | Round |
|---|---|
| `material-reviewer` | DRAFT on the island's passed QUICK bake, M2 after its normal bake |
| `final-reviewer` | DRAFT on the same QUICK bake, FINAL on the island after the normal bake |
| `playtest-reviewer` | teleports both ways, toggles, sound, respawn; then UPLOAD GATE on the whole world |

Placement and model gates carry over while the merged geometry is unchanged (same commit of the
island folder).

The island project is kept until the world is uploaded, then archived or deleted on the user's
word.

## What goes wrong

- **A shared asset edited in an island project**: the merge overwrites the main project's copy or
  loses the change. Check `git status` of the shared folders before the merge; they must be clean.
- **Different bake settings** (directional mode, encoding) between projects: the test bake looks
  unlike the final one. Copy the main scene's lightmapper settings at setup.
- **Hard-wired scene references** in island scripts: they arrive broken. Use fields and re-point.
- **Two bakes at once**: every project uses the same GPU gate.
- **Decisions recorded in the island project**: they are lost to the main world. One database.
