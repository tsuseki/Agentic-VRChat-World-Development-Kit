# Hard rules: <workspace>

In force for the whole session. Details, numbers and procedures: `.omp/AGENTS.md`.

1. **Read the project's own `AGENTS.md` before editing that project.** Per-project files
   (`<project>/AGENTS.md`) do not auto-load from the workspace root. Read `DESIGN.md` and `TASKS.md` too when they exist.

2. **Colliders: none on small props, big furniture solid, trunks always, no barriers.**
   - Small furniture, decoration and clutter are walked through: chairs, stools, couches,
     armchairs, coffee/side/bedside tables, decor.
   - Add a collider only where the player must not pass. Prefer one `BoxCollider`; never a
     `MeshCollider` on anything walked on. Destroy the auto-added collider of anything created
     from a Unity primitive.
   - Stairs get one smooth rotated ramp box, never per-tread collision.
   - Big furniture (dining, kitchen and other big tables, kitchen counters and islands, bar
     counters, cabinets, sideboards, dressers, wardrobes, bookcases, appliance-sized pieces) gets
     one always-on child `SolidCollider` (one `BoxCollider`) over its footprint, floor to top
     surface: players can't walk through and pickups rest on it.
   - Beds, couches and lie-on furniture get a top-surface child `LieDownCollider` (one
     `BoxCollider`), disabled by default and switched on only by the world's single lie-down
     colliders toggle (Udon). Requested pickups keep their own tight collider.
   - No invisible walls, world-edge, shore or coast boundaries, sea gates or wading walls, and no
     colliders on fences, railings or low walls. Players may walk into water, step off edges and
     jump over fences; the respawn height catches falls.
   - Walk surfaces, building walls, rocks, big furniture and **every tree trunk** (one capsule
     fitted to the visible trunk; prop/pillar roots count) keep colliders.
   - Every building players can see is enterable from the path that leads to it.
   - Jumping is on in every world: one local UdonSharp movement-settings script per world sets
     `SetJumpImpulse(3)` (VRChat's default is 0) with the default walk/run/strafe/gravity.

3. **Never add a seat station unless the user explicitly asks.** No `VRC_Station`/`VRCStation` on
   any chair, sofa, bench, stool, bed, jacuzzi or prop, in any world. Strip stations off imported
   prefabs. Never re-add one that was removed.

4. **The reviewers are the gate, not a courtesy.** Nothing modelled, built, generated, placed,
   textured, lit or made interactive is "done" until the matching reviewer returns SHIP IT (no
   blocker or should-fix finding, score ≥ 8). Your own screenshots and numbers do not count.
   - Gates: `asset-reviewer` for every model before it is imported or placed; `layout-` /
     `dressing-` / `final-reviewer` for their stages; `material-reviewer` for surfaces before and
     after the bake; `playtest-reviewer` for runtime behaviour at C.2 and before upload.
     Reviewers rerun the measured checks (`PropGate`) and never accept logs.
   - Brief the reviewer with the stage, art direction, exact target and concerns. NEEDS WORK /
     MINOR FIXES is your next task list, not a report to relay. Whole worlds follow the
     `world-pipeline` skill.
   - Exception: A.3 shell layouts, style-track images and style rounds are accepted by the
     **user's pick**; layout-reviewer only ranks them, and there is no SHIP IT loop before A.4.
   - **Everything placed counts, small and hurried work included** (quick placements, tweaks,
     effects, pickups, finds). A state without a SHIP IT on its current commit is **unreviewed**
     and is called that in every report; "saved" or "build-ready" never implies reviewed.
   - Don't stop, hand over or call a world ready while anything is unreviewed or has failed its
     review, unless the user stops the work; then list the open items by name (user: "you stopped
     working before but half of the stuff either wasn't reviewed or failed reviews").
   - A world is ready for upload only with final-reviewer FINAL and playtest-reviewer UPLOAD GATE
     SHIP IT on the same commit.
   - Every user finding is a permanent case in the world's findings ledger
     (`python .omp/scripts/findings.py`), re-shot in every review round, fixed ones included.
   - Done needs a looked-at close-up of that exact thing. Never scale, hide, bury, disable or
     re-shade something to satisfy a check.

   Details: `.omp/AGENTS.md` "Visual acceptance gate".

5. **Drive the open Unity Editor through the editor bridge, never the files.** Use the bridge's
   `eval` action and friends (skill `unity-editor-bridge`). Never hand-edit an open scene's YAML:
   the editor's in-memory state clobbers it. Scripted hierarchy edits need `MarkSceneDirty` before
   saving. After any script change, read the console and check for `error CS` before proceeding.

6. **Bake reflection probes immediately after every lighting bake.** A lightmap bake invalidates
   them and no luminance metric catches it. Probes capture only renderers flagged
   `ReflectionProbeStatic`, a different flag from `ContributeGI`.

7. **These git repos are local-only backups. Never push.** Commit a checkpoint after a
   significant chunk of work; `git add` can take minutes, so run it backgrounded. Images, video
   and raw captures are not tracked (template `.gitignore`; exceptions `Design/picks/`,
   `Design/lock/`, `Pictures/`, own product textures). History is pruned only when the user asks.

8. **People are 1.4 m tall (eye 1.3 m) in all worlds; shells and outdoor features are ×0.8 of
   real-world size; furniture is real-world size.** Use a 1.4 m person for every scale figure,
   camera and brief. Seats, tables, beds, counters, cabinets and their spacing (stool pitch, diner
   clearance) stay ×1.0 (seat ≈0.45 m, table ≈0.75 m): scaled-down furniture felt off. Only the
   collision minimums (2.3 m clear height, 2.1 m doors, 2.0 m paths, 0.91 m stairs) never shrink.
   Details: spatial-design §5.9.

9. **Once the user confirms a 3D blockout, never go back to 2D plan rounds.** Changes to a
   confirmed shell or greybox (and to anything built after it) are made in 3D on the scene, shown
   from eye height and reviewed there; plan data is updated from the scene. Furniture is never
   planned in 2D or as greybox placeholders: it is placed in 3D in C.1 and recorded afterwards.

10. **Never model complex objects in Unity from primitives or generated meshes; shells come from
    Blender** (user: "never model complex objects in unity using primitives, NEVER").
    - Unity-side geometry (primitives, or meshes generated by scripts and data generators) is for
      **boxes only**: plinths, quays, beams, square legs, stair treads and landings, small box
      trims, greybox massing.
    - **"Box" means the finished object IS one plain box** (a plinth, a beam, a slab). An object
      assembled from several boxes (a switch post with plate, lever and lamp; a sign; a lamp;
      furniture; a roofed post) is a complex object: source it (owned packs first, e.g. QuickBrown
      LuraSwitch2 for in-world switches) or model it.
    - **Building shells** (walls, floors, ceilings, roofs, soffits, slabs, window reveals) are
      always modelled in Blender as merged, welded meshes with no overlapping blocks, then
      imported. Overlapping boxes leave seams and blotchy baked shadows.
    - Every other shape comes in as an imported prefab made to match the picked concept art. The
      orchestrator sets each asset's route before dispatch, `find | model | cloth-sim | generate`,
      by the one test "does it need sculpting?" (`.omp/agents/blender-modeler.md` "What you model,
      and what you never model"). `asset-finder` searches first on every route (local library,
      owned packs, free sources); `blender-modeler` models as a low-poly reusable kit; generated
      meshes (`image-to-3d` tool, from the picked concept sheets) are cleaned in Blender
      (`blender-optimizer` / `blender-modeler`); trees follow the tree skill.
    - A faceted lathe, tube or lattice built in Unity is a blocker in review.

11. **Test bakes are QUICK and never longer than 10 minutes; one bake at a time.**
    - Every test, iteration, fix-loop or review-round bake uses the QUICK preset (lowest samples,
      half texel density, bounces equal to final) and is cancelled if it runs past 10 minutes of
      wall time; shrink the scope and relaunch. Re-baking is fine. The normal (final) bake the user
      asks for is capped at **30 minutes** of wall time per bake, Light Volume render included:
      plan it under the cap before launching (fewer light meshes, lower samples, texel density or
      atlas size, per-group passes) and cancel it if it runs past. Details and the cancel
      procedure: `bakery-light-baking` "Baking rules".
    - A QUICK bake is there to be checked. Run the whole post-bake sequence on it and look at
      every kind of surface in every baked area and at every area that was not baked, as
      same-camera pairs: Light-Volume-lit props, pictures, lamps and reflections, not the
      lightmaps alone. Tweak and re-QUICK until everything looks all right; only then the normal
      bake (`bakery-light-baking` "Bake loop").
    - Several agents share one GPU. Before launching any bake (Bakery, GLIM, Progressive), run
      `python .omp/scripts/gpu_bake_gate.py acquire --owner "<project>/<agent>"`. Exit 1 = busy (a
      lock held by another agent, a Bakery tracer or VRChat running, GPU ≥ 60 % over 10 s,
      insufficient free VRAM or unavailable telemetry): don't bake, do other work and retry later.
      Default: keep at least 4096 MiB free before launch, not half the card. Idle apps may stay
      open. Raise `--min-free-mib` for larger measured bake peaks; never bypass the lock.
    - Release with `... release --owner ...` the moment the bake finishes, fails or is cancelled.

12. **The user's decisions and picked art are binding: record them, feed them, never override
    them.** Each project keeps a decision database, `<project>/STEER.jsonl`, and its generated
    digest `<project>/DECISIONS.md` (picked art with absolute paths, rejected art, the design
    lock, every decision labelled by world part, aspect, target and aliases).
    - A recorded decision beats workspace defaults, skill defaults (a skill's "pickups get
      gravity" loses to a project's "fumos have no gravity") and briefs. A task that contradicts
      one stops for the user.
    - **Orchestrator** (the main session): knows the decisions, checks them before deciding or
      asking, and records every new one in the user's exact words before acting:
      `python .omp/scripts/steer.py --project <project> add|pick ...`. `pick` copies liked art to
      `Design/picks/`, `pick --reject` disliked art to `Design/picks/rejected/`. Only an explicit
      like is a pick, only an explicit dislike a rejection; uncommented art is no signal.
    - Every subagent brief carries the decisions and picked image paths the task depends on, under
      "## User decisions (binding)".
    - **Subagent:** follow that section of your brief; when unsure whether the user decided
      something, `steer.py --project <project> find --like "<words>"`.

    Details: `.omp/AGENTS.md` "User decisions and picked art".

13. **Every world has world sounds, switchable at spawn.**
    - A world with a video player gets an idle playlist that plays when nobody queued anything
      (VizVid idle mode PlayDefaultPlaylist, ≥ 4 h, verified playable, pure-music uploads only:
      no music videos with talking, skits or other non-music sound).
    - A world without one gets looping global 2D ambience matching the world (rain where it
      rains, wind and rustling leaves for forests and tree worlds, waves at the sea or coast).
    - The spawn settings menu controls the ever-present sound, local only, saved with
      Persistence: global ambience gets its own off plus quieter control; a video player gets
      its own on/off switch (no quieter control). The two are separate: the video player
      switch never turns ambience off.
    - A world with both ambience and a video player also has the ambience control near each
      video player (the same saved setting as at spawn), so viewers can turn the ambience
      down where they watch.
    - Every video player belongs to one area and is heard only there: rule 16.
    - Small local sounds (a running shower or tap, a fireplace, prop effects) get no control.

    Details: `.omp/AGENTS.md` "World sounds".

14. **Taps and showers work.** Every beer or drinks tap and every shower in a world runs when the
    player clicks its own handle or valve, and stops on the next click; default off.
    - The click target is one tight trigger collider on the fixture's existing handle with
      proximity 0.1 m (hand on it, never from across the room): no added switch object, no
      remote proxy.
    - The liquid is a lit particle stream with a real material (never magenta, never glowing)
      that ends at the drip tray or shower floor, not through it.
    - A fixture that can't be made to work is reported; it is never left with dead Udon or a
      particle system nobody can start.

    Details: `.omp/AGENTS.md` "Working taps and showers".

15. **No project litter: all temporary agent outputs go in `<project>/_tmp/` and are deleted when
    done.**
    - Validation/review/proof pics, contact sheets, raw captures, PropGate/audit TSVs, logs, temp
      JSONs and working review `.md` reports go **only** inside `<project>/_tmp/<task>/`
      (gitignored). Never create ad-hoc dated folders under `Design/`, `SourceAssets/`, `Source/`,
      `Captures/`, `E2E/` or `Tools/`.
    - Re-reviews overwrite the same `_tmp/<task>/` folder instead of spawning `_r1`/`_r2`/`_r3`
      copies. Delete `_tmp/<task>/` as soon as the check finishes or the gate returns SHIP IT.
    - Keep only what matters for the future or for the user: `WORLD.md` (with its review ledger),
      `AGENTS.md`, `DESIGN.md`, `STEER.*`/`DECISIONS.*`, `Design/picks/`, `Design/lock/`,
      `Design/assets_reviewed.tsv`, `Design/worlds/<World>/FINDINGS.jsonl` + its referenced
      screenshots, `BUILD_AND_TEST.md`, real source assets, and user-facing outputs (`00_Deliverables/`,
      `Pictures/`, store/promo/beauty shots). Never delete pictures made for the user.
    - The pre-commit hook (`.omp/scripts/prune_reviews.py`) auto-sweeps `_tmp/` untouched for
      > 24 h, cleans legacy review litter and removes empty folders.

    Details: `.omp/AGENTS.md` "Knowledge, recurring checks and backups".

16. **Never two video players heard at once** (user: "this has happened more than 4 times").
    - Each area has its own separate player (own queue, sync and switch). Every speaker outside the
      area the player stands in has **`AudioSource.enabled = false`**, set by `VideoAudioZones`
      (`.omp/templates/udon/`).
    - **No audio filter component on a video speaker, not even a disabled one**: it makes the real
      client ignore mute and distance falloff, and ClientSim doesn't show it. Never rely on mute or
      falloff for isolation, never accept them as proof.
    - Adding, moving or merging a video player = add its speakers to `VideoAudioZones` in the same
      change, then `VideoAudioGate.Check()` must say OK. The SDK build is blocked otherwise; never
      bypass it. Heard-only-here, falloff and sound after off/on are proven by recording a real test
      client yourself (`video_isolation.py` and `video_falloff.py` in `.omp/scripts/e2e/scenarios/`,
      skill `vrc-e2e-multiplayer`), never by ClientSim and never handed to the user.
