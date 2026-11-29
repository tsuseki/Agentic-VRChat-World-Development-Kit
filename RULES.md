# Hard rules — <workspace>

These stay in force for the whole session. Background and rationale live in `.omp/AGENTS.md`.

1. **Read the project's own `AGENTS.md` before editing that project.** Per-project files
   (`<project>/AGENTS.md` in each world project) do not auto-load from the workspace root.
   Read `DESIGN.md` and `TASKS.md` too when they exist.

2. **No colliders on small props; big furniture is solid.** Small furniture, decoration and clutter
   are walked through: chairs, stools, couches, armchairs, coffee/side/bedside tables, decor. Add a
   collider only where the player must not pass, prefer one `BoxCollider`, never a `MeshCollider` on
   anything walked on. Stairs get one smooth rotated ramp box, never per-tread collision. Anything
   created from a Unity primitive: destroy its auto-added collider.
   **Big furniture gets a solid collider:** dining and kitchen tables and other big tables, kitchen
   counters and islands, bar counters, cabinets, sideboards, dressers, wardrobes, bookcases and
   appliance-sized pieces get one always-on child `SolidCollider` (one `BoxCollider`) over their
   footprint, floor to top surface, so players can't walk through and pickups rest on them.
   **Lie-down colliders:** beds, couches and lie-on furniture get a top-surface child
   `LieDownCollider` (one `BoxCollider`), disabled by default and switched on only by the world's
   single lie-down colliders toggle (Udon). Requested pickups keep their own tight collider.
   **No barrier colliders; trunks always:** no invisible walls, world-edge, shore or coast
   boundaries, sea gates or wading walls, and no colliders on fences, railings or low walls.
   Players may walk into water, step off edges and jump over fences; the respawn height catches
   falls. Walk surfaces, building walls, rocks, big furniture and **every tree trunk** (one
   capsule fitted to the visible trunk; prop/pillar roots count) keep colliders. Every building
   players can see is enterable from the path that leads to it.
   **Jumping is on in every world:** one local UdonSharp movement-settings script per world sets
   `SetJumpImpulse(3)` (VRChat's default is 0) with the default walk/run/strafe/gravity.

3. **Never add a seat station unless the user explicitly asks.** No `VRC_Station`/`VRCStation`
   on any chair, sofa, bench, stool, bed, jacuzzi or prop, in any world. Strip stations off
   imported prefabs. Never re-add one that was removed. See `.omp/AGENTS.md`.

4. **The reviewers are the gate, not a courtesy.** Nothing modelled, built, generated, placed,
   textured, lit or made interactive is "done" until the matching reviewer returns SHIP IT (no
   blocker or should-fix finding, score ≥ 8): `asset-reviewer` for every model before it is
   imported or placed, `layout-` / `dressing-` / `final-reviewer` for their stages,
   `material-reviewer` for surfaces before and after the bake, `playtest-reviewer` for runtime
   behaviour at C.2 and before upload. Your own screenshots and numbers do not count; reviewers
   rerun the measured checks (`PropGate`) and never accept logs.
   Brief it with the stage, art direction, exact target and concerns. NEEDS WORK /
   MINOR FIXES is your next task list, not a report to relay. Whole worlds follow the
   `world-pipeline` skill. Exception: A.3 shell layouts, A.3 style-track images and style rounds are accepted by the
   **user's pick**; layout-reviewer only ranks them, and there is no SHIP IT loop before A.4.
   **Everything placed counts, small and hurried work included** (quick placements, tweaks,
   effects, pickups, finds). A state without a SHIP IT on its current commit is **unreviewed** and
   is called that in every report; "saved" or "build-ready" never implies reviewed. Don't stop,
   hand over or call a world ready while anything is unreviewed or has failed its review, unless
   the user stops the work, and then list the open items by name (user, 2026-11-29: "you stopped
   working before but half of the stuff either wasn't reviewed or failed reviews").
   **Every user finding is a permanent case** in the world's findings ledger
   (`python .omp/scripts/findings.py`), re-shot in every review round, fixed ones included.
   **Done needs a looked-at close-up of that exact thing; never scale, hide, bury, disable or
   re-shade something to satisfy a check.** Details: `.omp/AGENTS.md` "Visual acceptance gate".

5. **Drive the open Unity Editor through the editor bridge, never the files.** Use the bridge's
   `eval` action (and friends; skill `unity-editor-bridge`). Never hand-edit an open scene's YAML — the
   editor's in-memory state clobbers it. Scripted hierarchy edits need `MarkSceneDirty` before
   saving. After any script change, read the console and check for `error CS` before proceeding.

6. **Bake reflection probes immediately after every lighting bake.** A lightmap bake invalidates
   them and no luminance metric catches it. Probes only capture renderers flagged
   `ReflectionProbeStatic` — a different flag from `ContributeGI`.

7. **These git repos are local-only backups. Never push.** Commit a checkpoint after a
   significant chunk of work; `git add` can take minutes, so run it backgrounded. Images, video
   and raw captures are not tracked (template `.gitignore`; exceptions `Design/picks/`,
   `Design/lock/`, `Pictures/`, own product textures); history is pruned only when the user asks.

8. **People are 1.4 m tall (eye 1.3 m) in all worlds; shells and outdoor features are ×0.8 of
   real-world size, furniture is real-world size.** Use a 1.4 m person for every scale figure, camera and
   brief. Seats, tables, beds, counters, cabinets and their spacing (stool pitch, diner clearance) stay
   ×1.0 (seat ≈0.45 m, table ≈0.75 m); scaled-down furniture felt off in worlds (user, 2026-11-24:
   "in penthouse the scaled down furniture felt off", "the furniture shuold be normal size"). Only
   collision minimums (2.3 m clear height, 2.1 m doors, 2.0 m paths, 0.91 m stairs) never shrink.
   Details: spatial-design §5.9.

9. **Once the user confirms a 3D blockout, never go back to 2D plan rounds.** Changes to a
   confirmed shell or greybox (and to anything built after it) are made in 3D on the scene, shown
   from eye height and reviewed there; plan data is updated from the scene. Furniture is never
   planned in 2D or as greybox placeholders: it is placed in 3D in C.1 and recorded afterwards.

10. **Never model complex objects in Unity from primitives or generated meshes; shells come from
    Blender.** Unity-side geometry (primitives, or meshes generated by scripts and data generators)
    is for **boxes only**: plinths, quays, beams, square legs, stair treads and landings, small
    box trims, greybox massing. **Building shells (walls, floors, ceilings, roofs, soffits, slabs,
    window reveals) are always modelled in Blender as merged, welded meshes with no overlapping
    blocks**, then imported (user, 2026-11-08: "private rooms need to be made in blender with merged
    meshes not overlapping blocks cause then we get this weird shadows ... making shell is always in
    blender no placing unity blocks to form walls"). Overlapping boxes leave seams and blotchy baked
    shadows. Every other shape comes in as an imported prefab, made to match the
    picked concept art, in this order:
    1. **`asset-finder` first**: the local library, owned packs and free sources (tanks, pipes,
       trusses, rails, ladders, machinery, statues, plants …);
    2. **`blender-modeler`** for simple geometric non-box pieces nothing fits (cylinders, tanks,
       domes, pipes, flanges, valve wheels, trusses and lattice frames, rails, caged ladders, drums,
       gates, cranes, cabins, waterfall ribbons), as a low-poly reusable kit;
    3. **Tripo image-to-3D** (`image-to-3d` tool) for organic or irregular shapes (crystals,
       complex machines, hulls, statues, rubble) from the picked concept sheets, cleaned in Blender
       (`blender-optimizer` / `blender-modeler`); trees by the tree skill.
    A faceted lathe, tube or lattice built in Unity is a blocker in review (user, 2026-11-03:
    "never model complex objects in unity using primitives, NEVER", "don't we have asset finder and
    blender modeler and tripo???"). **"Box" means the finished object IS one plain box** (a plinth,
    a beam, a slab). An object assembled from several boxes (a switch post with plate, lever and
    lamp; a sign; a lamp; furniture; a roofed post) is a complex object, never a "boxes only"
    case: source it (owned packs first, e.g. QuickBrown LuraSwitch2 for in-world switches) or model
    it (user, 2026-11-21: "rule allows boxes?!??? do any of this shit looks like a box to you??").

11. **Test bakes are QUICK and never longer than 10 minutes.** Every test, iteration, fix-loop or
    review-round bake uses the QUICK preset (lowest samples, half texel density, bounces equal to
    final) and is cancelled if it runs past 10 minutes of wall time; shrink the scope and relaunch.
    Re-baking is fine. Only the final bake the user asks for may be slow. Details and the cancel
    procedure: `bakery-light-baking` "Baking rules" (user, 2026-11-05: "don't bake more than 10
    min", "you can do rebakes I meant just do low samples so a quick test doesn't take 1h").

    **One bake on the machine at a time; bake only when the GPU is free.** Several agents share one
    GPU. Before launching any bake (Bakery, GLIM, Progressive), run
    `python .omp/scripts/gpu_bake_gate.py acquire --owner "<project>/<agent>"`; exit 1 = busy (a lock
    held by another agent, a Bakery tracer process running, GPU ≥ 60 % over 10 s, or ≥ 50 % of VRAM
    in use; user, 2026-11-26: "memory matters just as much"): don't bake, do
    other work and retry later. Release with `... release --owner ...` the moment the bake finishes,
    fails or is cancelled (user, 2026-11-11: "not to bake unless GPU is free cause I have multiple
    agents running so we don't start two bakes at the same time").

12. **The user's decisions and picked art are binding: record them, feed them, never override them.**
    Each project keeps a decision database, `<project>/STEER.jsonl`, and its generated digest
    `<project>/DECISIONS.md` (picked art with absolute paths, rejected art, the design lock, every
    decision labelled by world part, aspect, target and aliases). A recorded decision beats
    workspace defaults, skill defaults (a skill's "pickups get gravity" loses to the project's
    "fumos have no gravity") and briefs; a task that contradicts one stops for the user.
    - **Orchestrator** (the main session): knows the decisions, checks them before deciding or
      asking, and records every new one in the user's exact words before acting:
      `python .omp/scripts/steer.py --project <project> add|pick ...` (`pick` copies liked art to
      `Design/picks/`, `pick --reject` disliked art to `Design/picks/rejected/`; only an explicit
      like is a pick, only an explicit dislike a rejection, uncommented art is no signal). Every
      subagent brief carries the decisions and picked image paths the task depends on, under
      "## User decisions (binding)".
    - **Subagent:** follow the "User decisions (binding)" section of your brief; when unsure
      whether the user decided something, `steer.py --project <project> find --like "<words>"`.
    Details: `.omp/AGENTS.md` "User decisions and picked art" (user, 2026-11-05: "persistent
    important goals and decisions like the concept art and all the kind of user made decisions";
    "the only agent that needs to know all decisions is the orchestrator and he needs to basically
    feed all the relevant decisions to the sub-agents").

13. **Every world has world sounds, switchable at spawn.** A world with a video player gets an idle
    playlist that plays when nobody queued anything (VizVid idle mode PlayDefaultPlaylist, ≥ 4 h,
    verified playable, pure-music uploads only: no music videos with talking, skits or other
    non-music sound). A world without one gets looping global 2D ambience matching the world (rain
    where it rains, wind and rustling leaves for forests and tree worlds, waves at the sea or
    coast). The spawn settings menu turns world sound off or quieter, local only, saved with
    Persistence. Details: `.omp/AGENTS.md` "World sounds" (user, 2026-11-12: "all worlds need to
    have some kind of world sounds ... this should all be togglable off or made quieter in the
    spawn menu").
