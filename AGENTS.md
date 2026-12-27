# Unity workspace guidance

This file is the entry point of the **Agentic VRChat World Development Kit (AWDK)**, which lives in
`.omp/` (skills, agents, knowledge notes, docs, templates, the `com.awdk.agenttools` Unity package).
Paths written as `.omp/...` resolve from the workspace root; Markdown links resolve from this file.

**`.omp` is only a folder name; oh-my-pi (omp) is not required.** If the kit isn't wired into your
agent program yet (you don't see its skills, such as `world-pipeline`), follow
[`.omp/docs/install.md`](docs/install.md) first.

- **Who reads what.** This repository is for agents. Two parts are for people and stay free of
  commands, script paths and file formats: `README.md` (what the kit is, the documentation link) and
  `website/` (source of <https://docs.tsuseki.si/>; a person there only talks to the agent). A user
  who is new: point them to <https://docs.tsuseki.si/start/never-used-ai/>.
- Given the repository link to set up: [`.omp/docs/install.md`](docs/install.md). New machine:
  [`.omp/docs/bootstrap.md`](docs/bootstrap.md). New world: [`.omp/docs/new-world.md`](docs/new-world.md).
- User says "make me a world" or the project has a `WORLD.md`: load the world-pipeline skill
  ([`.omp/skills/world-pipeline/SKILL.md`](skills/world-pipeline/SKILL.md)) and act as the orchestrator.
- Stage- and task-specific rules live with the agent or skill that does that stage; "Routing" below
  finds each in one hop.

**Personal layer.** `.omp/local/` holds this machine's owner setup and is never committed to the kit.
Read `.omp/local/AGENTS.local.md` now if it exists (it overrides defaults here). Paths and the asset
library are in `.omp/local/config.md`, the backends behind the generation tools in
`.omp/local/tools.json`, personal notes in `.omp/local/notes/`, personal skills in
`.omp/local/skills/`. Anything specific to one person or machine (names, absolute paths, accounts,
owned packs, hardware) goes there, never in the shared files; the pre-commit leak check enforces
this. Template: `.omp/local.example/`.

**Generation tools have fixed names.** Skills and agents call `image-gen`, `image-edit`,
`image-to-3d` and `blender` through `python .omp/scripts/tool.py <tool> ...`, never a product. Each
user picks what runs behind each name (paid services first, free local ones as fallbacks); guide
and setup: [`.omp/docs/tools.md`](docs/tools.md). Exit code 3 hands the step to you or the user;
exit code 4 means ask the user to approve the spend.

## Scope and prerequisites

- The workspace contains independent Unity projects, not a shared project or build; use each project's own repository.
- This file loads from the workspace and its project subfolders; project context does not. Before editing a project, read its own `AGENTS.md`, plus `WORLD.md`, `DESIGN.md` and `TASKS.md` when present.
- Target: **Unity 2022.3.22f1**, VRChat Creator Companion (VCC / VPM), VRChat Worlds SDK, UdonSharp, **Built-in Render Pipeline only** (URP/HDRP materials import magenta), PC primary; an Android/iOS version is an optional secondary port ([`.omp/skills/vrchat-android-worlds/SKILL.md`](skills/vrchat-android-worlds/SKILL.md)). Optional: Bakery, Blender.
- Dependencies include `Packages/vpm-manifest.json`; change packages through VCC/ALCOM/vrc-get, never by hand.
- Editor checks run through the `com.awdk.agenttools` package (`.omp/unity-package/`; [`.omp/docs/unity-tools.md`](docs/unity-tools.md)). Driving the Editor from an agent: [`.omp/skills/unity-editor-bridge/SKILL.md`](skills/unity-editor-bridge/SKILL.md).
- Prioritize world creation. The owner's project list and priorities are in `.omp/local/AGENTS.local.md`. Inspect a project's actual SDK before applying world assumptions.
- Project-specific layouts and progress belong in project context, not this file.

## Unity Editor safety

- **Drive the open Editor through the editor bridge. Never hand-edit an open scene's YAML or scene/asset state on disk**: the Editor can overwrite it. The kit names bridge actions (`target`, `eval`, `console`, `refresh`, `find`, `delete-asset`, `capture`); the bridge skill maps them to the installed product (MCP for Unity, TunaSync Unity MCP), and `unity-bridge` in `.omp/local/config.md` says which one this machine uses. Missing bridge: [installer](scripts/install-unity-bridge.py). Host without native MCP tools: `.omp/scripts/unity_mcp.py` (stdio client, see `.omp/scripts/README.md`).
- With several editors open, `target` the intended editor on every call (a session-wide pin doesn't always stick), then confirm `Application.dataPath`. Verify current scene state rather than trusting remembered state; other sessions may be editing it.
- **Worktrees do not isolate the Editor. Only one agent mutates the editor at a time.** Assign non-overlapping object/asset ownership and serialize shared mutations. One owner coordinates editor-global bakes, refreshes/compilation, scene loads and play-mode transitions; other sessions pause conflicting work.
- A bridge `eval` call freezes the editor while it runs and the bridge gives up after about 10 s. Keep each call short; give every loop over scene geometry a time budget (an unbounded O(n²) triangle loop hangs the editor with unsaved work). Long jobs use the `com.awdk.agenttools` `Start`/`Status` pattern.
- **Never destroy a camera after `Render()`**: it crashes the editor on the next repaint. Reuse one persistent `__CapCam__`; sweep `__*__` objects before saving, baking or building.
- The editor may run under a comma-decimal locale: hardcode float literals and parse/format with `CultureInfo.InvariantCulture`.
- After every script change, read the console and resolve `error CS` before proceeding. Compile errors can silently cancel play-mode requests and block every other agent.
- Scripted hierarchy edits need `MarkSceneDirty` before saving; parenting/renaming alone may not persist.

## Visual acceptance gate

**Anything built, generated, modelled, placed, textured, lit or made interactive in Unity or Blender needs the matching reviewer's SHIP IT before completion.** Own screenshots and numerical audits do not replace this gate.

| Reviewer | Gate: what it judges | Stages |
|---|---|---|
| `layout-reviewer` | structure: shell-layout blockouts (the concept's geometry), zoning plans, greybox variants with their rough furniture zones in 3D, world size limits | A.3, B.1, B.2 |
| `asset-reviewer` | **model**: each distinct model alone, from its file (closed mesh and normals, crude stand-in or real construction, real size, declared front, material read, pivot, declared joints, budget). File-only, so it runs beside editor work | before every import or placement (any stage) |
| `dressing-reviewer` | **placement**: Build-out passes and placed interaction objects, statically: furniture as placed, judged in 3D (seating and layout rules), contact, facing, joints, scale in context, style and board match (separate style and build scores), colliders, z-fighting; decides lock gaps | C.1, C.2 |
| `playtest-reviewer` | **runtime**: walks the world in play mode (ClientSim) itself: particles, movers, pickups, teleports, toggles and persisted options, spawn, jump, respawn, colliders at runtime, video and audio defaults, console. Writes what ClientSim cannot show into the user's Build and Test list `<project>/Design/worlds/<World>/BUILD_AND_TEST.md` | C.2 (after the interactions pass), D.3 (upload gate, after final-reviewer) |
| `material-reviewer` | **surface**: every surface in the scene's own light: light response and emission, material identity, texture quality, shader and settings (culling, transparency), lightmapped vs Light-Volume-lit consistency, water | M1 before the bake (after dressing SHIP IT), DRAFT on the passed QUICK bake (before the normal bake), M2 after the normal bake + probes (before final-reviewer) |
| `final-reviewer` | **final**: lighting mood vs the boards, bake quality, shadows, probes, Light Volumes, final polish, visual regressions after perf fixes; the visual sign-off for a finished area/world | D.1 (DRAFT on the passed QUICK bake, then FINAL after the normal bake + probe re-bake and M2), D.2 |

- **One gate per defect.** Each reviewer judges only its own row; a defect that belongs to another gate is routed there, never scored twice.
- **Verdict.** Every review gives `SHIP IT | MINOR FIXES | NEEDS WORK` plus `Score: N/10` with reasons (dressing: `Style N/10 · Build N/10`). SHIP IT needs no blocker or should-fix finding and a score ≥ 8; the score never overrides findings. A.3 style rounds have no reviewer: the user picks.
- **Model registry.** Nothing is imported or placed unless its file's sha256 has a SHIP IT row in `<project>/Design/assets_reviewed.tsv` (pipeline skill "Model gate").
- **Measured checks are hard gates.** `PropGate` (`com.awdk.agenttools`: mesh scan, vertex contact sweep, overhang, particle audit, unlit-prop audit, generated-mesh census, joint check; [`.omp/docs/unity-tools.md`](docs/unity-tools.md)) runs on every root a builder touched before it returns, and every reviewer reruns the checks in its scope and quotes its own numbers. Checks locate defects; they never declare a visual result good.
- **Findings ledger.** Everything the user points out in a world becomes a permanent case in `<project>/Design/worlds/<World>/FINDINGS.jsonl` (`python .omp/scripts/findings.py`), added by the orchestrator the moment he reports it, next to the steer record. Every reviewer round re-shoots every case in its scope, fixed and verified ones included; a case that fails again is reopened and is a blocker. Only a reviewer sets `verified`. Procedure: pipeline skill "Findings ledger".
- **NEEDS WORK / MINOR FIXES means fix and re-review.** Never waive findings or lower acceptance to claim completion. Order, briefing, the fix loop and when to report blocked: [review-protocol.md](skills/world-pipeline/references/review-protocol.md) "For the agent that dispatches reviewers".
- **Unreviewed is called unreviewed, and open reviews are the next work.** Each world's `WORLD.md` keeps a review ledger: every area and pass root with its last change, last verdict and state. Whatever has no SHIP IT on its current state, however small or hurried, is named as unreviewed in every report; "saved" or "build-ready" never implies reviewed. Don't stop, hand over or call a world ready while a row is unreviewed or has open findings, unless the user stops the work (pipeline skill "Plan → Build → Review loop").
- **Upload readiness.** A world is ready for the user's upload only with final-reviewer FINAL SHIP IT **and** playtest-reviewer UPLOAD GATE SHIP IT on the same commit, no findings case open, and the Build and Test list handed to the user. A row he marks `fail` on that list blocks the upload until it passes again (pipeline skill "Runtime gate").
- **Sweep before commit, bake or build.** A reviewer may leave `__CapCam__` and an active realtime directional `__CapLight__`. Delete every `__*__` object (your own rigs too) and assert realtime/mixed light count is 0; the SDK saves the open scene on build.
- **Visual fixes are proven by a rendered before/after from the same camera.** Numbers locate defects; they never declare one fixed. A zero-defect result counts only alongside a positive control: the same poses/mask/threshold against a known-failing state, with both numbers quoted ([`.omp/skills/agent-verification/SKILL.md`](skills/agent-verification/SKILL.md)).

## Routing

| Task | Load |
|---|---|
| Build a world from a description, or resume one with `WORLD.md` | [`.omp/skills/world-pipeline/SKILL.md`](skills/world-pipeline/SKILL.md) |
| Record, look up or apply a user decision or art pick (any project) | "User decisions and picked art" below; `python .omp/scripts/steer.py` |
| Gather information for a world (ask only about gaps) | [`.omp/skills/world-pipeline/references/intake.md`](skills/world-pipeline/references/intake.md) |
| Concept (shell-layout blockouts + concept art, style rounds), floor plans, greybox | agent `world-architect`, `layout-reviewer`; [`.omp/skills/spatial-design/SKILL.md`](skills/spatial-design/SKILL.md) (guide, research, case studies) |
| Scale, reference eye height, dimensions | spatial-design guide ([spatial-design.md](skills/spatial-design/references/spatial-design.md)) §5.9, §5.11 |
| Clip planes, fog vs far clip, float precision, world extent, teleport-island placement, distant scenery/skybox backdrops, z-fight separation | [`.omp/skills/clip-planes/SKILL.md`](skills/clip-planes/SKILL.md) |
| Mirrors (personal mirror included) showing players or objects beyond the far clip; hiding rooms by distance | kit `.omp/templates/mirror-far-clip/` (README: cause, install, two-client tilted-mirror test) |
| Separate rooms as teleport islands | agent `world-architect` "Separate rooms: teleport islands" (design); `world-builder` "Unity rules" (doors, landings) |
| Build a teleport island (private or hidden room, VIP area, separate floor) in its own Unity project in parallel to the main world, then merge it | [`.omp/skills/world-pipeline/references/island-projects.md`](skills/world-pipeline/references/island-projects.md) |
| Execute a build stage (Build-out, interactions, lighting); collision fitting, lie-down colliders, geometry standard, in-world UI ("show, don't tell"), underwater effect on enterable water | agent `world-builder`; kit `.omp/templates/underwater/` |
| Review anything visual; dispatching reviewers and the fix loop; rerunning measured checks; the findings re-shoot | agents in "Visual acceptance gate"; [`.omp/skills/world-pipeline/references/review-protocol.md`](skills/world-pipeline/references/review-protocol.md) |
| Gate a delivered model before import or placement (modelled, optimized, found, image-to-3D or a pack prefab) | agent `asset-reviewer`; pipeline skill "Model gate" |
| Check runtime behaviour (particles, movers, pickups, teleports, toggles, persistence); the user's Build and Test list | agent `playtest-reviewer`; pipeline skill "Runtime gate" |
| Judge materials, shaders, emission and textures in the scene (before and after the bake) | agent `material-reviewer`; pipeline skill "Surface gate" |
| The user reports a defect in a world | `python .omp/scripts/findings.py --project <p> --world <W> add` and `steer.py add`; pipeline skill "Findings ledger" |
| Prove your own work: renders vs metrics, positive controls, before/after, handoffs | [`.omp/skills/agent-verification/SKILL.md`](skills/agent-verification/SKILL.md) |
| Decide an asset's route (find, model, cloth-sim, generate) | `.omp/agents/blender-modeler.md` "What you model, and what you never model"; pipeline skill "Assets on demand" |
| Find existing models/textures; local library and owned packs | agent `asset-finder`; [`.omp/skills/worldbuilding-assets/SKILL.md`](skills/worldbuilding-assets/SKILL.md) (licences, `.unitypackage` import, prop shader default) |
| Import a model or prefab (FBX/GLB/unitypackage, Blender or image-to-3D output): scale, axes, UV2, mesh and prefab hygiene | [`.omp/skills/asset-import/SKILL.md`](skills/asset-import/SKILL.md) |
| Materials, textures, shaders | [`.omp/skills/materials-shaders/SKILL.md`](skills/materials-shaders/SKILL.md) |
| Model a custom prop; avatar exports to Blender, avatar clothing | agent `blender-modeler` ("Avatar work"); [`.omp/skills/lowpoly-tree-generation/SKILL.md`](skills/lowpoly-tree-generation/SKILL.md) |
| Make an existing rigid model cheaper (tris, materials) without a visible change or a re-bake | agent `blender-optimizer`; [`.omp/skills/vrchat-world-optimization/SKILL.md`](skills/vrchat-world-optimization/SKILL.md) |
| Optional trial tools: Building Tools (shells), PyMeshLab / AutoRemesher (cleanup, retopo), xatlas (UV2), Material Maker (procedural textures) | [`.omp/docs/mesh-tools.md`](docs/mesh-tools.md) |
| Image-to-3D props, GLB scale and placement | [`.omp/skills/image-to-3d-props/SKILL.md`](skills/image-to-3d-props/SKILL.md); the `image-to-3d` tool ([`.omp/docs/tools.md`](docs/tools.md)) |
| Plush / fumo of a character or avatar: concept views, generation, prep, pickup, fire screams, placement | [`.omp/skills/fumo-plushie/SKILL.md`](skills/fumo-plushie/SKILL.md) |
| Generate images (concepts, references, textures, outfits) | the `image-gen` / `image-edit` tools ([`.omp/docs/tools.md`](docs/tools.md)) |
| Scene setup, VRC components, build and upload | [`.omp/skills/unity-vrc-world-sdk-3/SKILL.md`](skills/unity-vrc-world-sdk-3/SKILL.md) |
| Android/Quest/iOS version of a world: intake decision, port-friendly design choices, porting a finished PC world (mobile shaders, ASTC and lightmap-encoding overrides, EasyQuestSwitch, mobile budgets, Build & Test on device, same-blueprint upload) | [`.omp/skills/vrchat-android-worlds/SKILL.md`](skills/vrchat-android-worlds/SKILL.md) |
| UdonSharp code, sync, workspace code conventions | [`.omp/skills/unity-vrc-udon-sharp/SKILL.md`](skills/unity-vrc-udon-sharp/SKILL.md), [`.omp/skills/vrc-udon-workflow/SKILL.md`](skills/vrc-udon-workflow/SKILL.md) |
| Lightmap bake: Bakery (paid), else GLIM (free), else Progressive GPU; lighting standard (no realtime/Mixed, darker interiors, VRC Light Volumes in every world, probes only as fallback) | [`.omp/skills/bakery-light-baking/SKILL.md`](skills/bakery-light-baking/SKILL.md) "Workspace lighting standard" |
| Bake workflow: QUICK bake → post-bake steps → look check of every surface kind → tweak and re-QUICK → normal bake; what a partial bake must prove unchanged; Light Volumes re-fitted whenever rooms, walls or islands move | [`.omp/skills/bakery-light-baking/SKILL.md`](skills/bakery-light-baking/SKILL.md) "Baking rules", "Bake loop", "Light Volumes follow the geometry" |
| Which renderers are lightmapped, Light-Volume-lit or dynamic (LV shader); texel density, Scale In Lightmap, lightmap groups and atlas share; UV2 quality; pre-bake UV2 audit and post-bake allocation checks (glass in the atlas, faceted pillows, starved parts, atlas hogs) | [`.omp/skills/lightmap-allocation/SKILL.md`](skills/lightmap-allocation/SKILL.md) |
| Low FPS, perf comparison, performance budgets, editor-vs-VR benchmark | agent `perf-optimizer` ("Default budgets"); [`.omp/skills/vrchat-world-optimization/SKILL.md`](skills/vrchat-world-optimization/SKILL.md); `.omp/local/benchmarks/<hostname>.json` + `.omp/scripts/perf_grade.py` |
| Drive the Unity Editor from an agent (bridge calls, long jobs, saving, captures) | [`.omp/skills/unity-editor-bridge/SKILL.md`](skills/unity-editor-bridge/SKILL.md) |
| Multi-player behaviour ClientSim can't show (sync, other players, personal mirror, ownership): autonomous tests with several local Build & Test clients | [`.omp/skills/vrc-e2e-multiplayer/SKILL.md`](skills/vrc-e2e-multiplayer/SKILL.md) |
| Something behaves oddly | [`.omp/skills/vrchat-world-gotchas/SKILL.md`](skills/vrchat-world-gotchas/SKILL.md), then grep `.omp/knowledge/notes/` |
| Unity won't launch from ALCOM, UPM ignores packages, HTTP 413 screenshots | [`.omp/docs/troubleshooting.md`](docs/troubleshooting.md) |
| Unity check tools (z-fight, capture, perf, audit, `PropGate` and its measured checks, joints, bake checks: what a bake rewrote, Light Volume coverage) | [`.omp/docs/unity-tools.md`](docs/unity-tools.md) |
| Machine setup / host wiring | [`.omp/docs/bootstrap.md`](docs/bootstrap.md), [`.omp/docs/hosts.md`](docs/hosts.md) |
| Trial-run or wear-test the pipeline itself | [`.omp/skills/pipeline-trial/SKILL.md`](skills/pipeline-trial/SKILL.md) |

Before debugging anything from scratch, grep `.omp/knowledge/notes/` (or read
[`.omp/knowledge/INDEX.md`](knowledge/INDEX.md)): single-lesson notes, symptom → cause → fix → verify.

**World defaults** (lighting standard, performance budgets, scale and clip planes, teleport islands,
geometry, pickup physics) live in the homes above. Unlike the hard rules (`.omp/RULES.md`), the user may
change any of them for a specific world; record the change and the user's words in that world's decision
database (below), and every agent then follows it.

## User decisions and picked art

Every project keeps one **decision database**, so a picked image or an earlier decision is never
forgotten and never silently undone by a skill default:

| File | Holds |
|---|---|
| `<project>/STEER.jsonl` | every decision, steer, pick and rejection the user makes, in their exact words, one record per line, append-only, written only through `python .omp/scripts/steer.py` (`--help` lists every command) |
| `<project>/Design/picks/` | every image the user liked, copied there by `steer.py pick`; rejected art in `Design/picks/rejected/` |
| `DECISIONS.md`, `DECISIONS.json`, `STEER.md` | generated on every write, never edited: the digest (picked art with absolute paths, the design lock, rejected art, decisions in force by part), its machine form, the full history |

Record labels: `affects` (WHERE: world parts and areas from the project's `steer_parts.txt`, created
from the template on first use), `aspect` (WHAT KIND: size, layout, design, style, materials,
lighting, behaviour, audio, script, performance, process), `targets` (the concrete objects, scene
paths, scripts and assets it governs; globs such as `Fumo_*`) and `aliases` (other words for the
subject). **The newest record on a topic (by its `when` time) holds.**

1. **Record on the spot, before acting.** `steer.py add` for decisions, `steer.py pick` (or
   `pick --reject`) for images; always with `--aspect`, with `--target` whenever specific objects or
   scripts are meant, and with `--alias` for the words people will use when the subject comes up
   again. A decision that only lives in the chat is lost at the next compaction.
2. **One topic per facet** (`canal-width` and `canal-depth`, not one `site-water`). A record that
   replaces a topic restates in `--decision` everything from the older records that still holds.
3. **Art signals: only likes are a clear signal.** `pick` only what the user explicitly liked (his
   words name or point at the image, or he made or marked it himself). An uncommented image is
   neither liked nor rejected and is never recorded or inferred as a pick. `pick --reject` only on
   an explicit dislike of that image; criticism that asks for a change ("needs more machinery") is
   a decision (`add`).
4. **The orchestrator holds the decisions; subagents get theirs in the brief.** Before deciding,
   building or asking the user anything, the orchestrator checks the decisions; a question already
   answered is not asked again. Every subagent brief carries the decisions and picked image paths
   its task depends on, under "## User decisions (binding)". Subagents follow that section and may
   search when unsure; they never need the whole digest.
5. **Decisions beat defaults.** A recorded decision outranks workspace defaults, skill defaults and
   briefs. A task that would contradict one stops for the user.
6. **Search softly.** `steer.py find --like "<free text>"` ranks records by shared words (stemmed),
   meaning (a small local embedding model, `pip install fastembed`; lexical-only without it) and
   alias or target hits. Exact filters: `--affects <part> --aspect <kind> --target <name>
   --text <words>`.

The `world-decisions` omp extension (`.omp/extensions/world-decisions/`, loads when omp starts in the
workspace root) does the feeding mechanically, in the main session only:

| When | It injects |
|---|---|
| the session first touches a project (its name in a prompt, a path, a Unity instance name) | the rules, the picked and rejected art, the decisions most relevant to the request |
| each later prompt | the relevant decisions not shown recently; new records as they are added |
| each `task` call | the decisions relevant to each brief, appended to it; the orchestrator is told which went where and adds any the ranking missed |
| a tool call that names a record's `targets` or `aliases` | that record as a reminder |

Ranking runs in one `steer.py serve` process per omp session (model loaded once; record embeddings
cached in `<project>/STEER.emb.npz`). `WORLD.md` keeps the pipeline state and the reasoning behind
agent picks; the user's own words live in the database.

## Scale

**Scale: people are 1.4 m tall (eye 1.3 m) in all worlds; shells and outdoor features are ×0.8 of
real-world size; furniture is real-world size.**

- Use a 1.4 m person for every scale figure, review camera, capture, fit test and brief.
- ×0.8: the shell (walls, floors, ceilings, doors' surrounds), decor props and outdoor features.
- ×1.0: furniture, built-in or loose (seats ≈0.45 m, tables ≈0.75 m, beds, sofas, counters,
  cabinets) and the spacing between furniture (stool pitch, diner clearance, seat-to-coffee-table);
  scaled-down furniture felt off. Fix an import to real size first (asset-import skill).
- Collision minimums (clear heights, doors, stairs, paths) never shrink. Details: spatial-design
  §5.9, §5.11. Existing worlds are not rescaled unless the user asks.

## Collision, seats and pickups

### Movement collision

- **No colliders on small props**: chairs, stools, couches, armchairs, coffee/side/bedside tables, decoration and ground clutter are walked through; remove primitive auto-colliders. Add collision only for walk surfaces (floors, terrain, decks, bridges, stair ramps), building walls, rocks and large solid masses, tree trunks, big furniture below, or explicitly requested pickups below.
- **No barrier colliders.** No invisible walls, world-edge, shore or coast boundaries, sea gates or wading walls, and no colliders on fences, railings, balustrades or low walls. Players may walk into water, step off edges and jump over fences; the scene descriptor's respawn height catches falls (check it from the sea and from every edge). A hazard that must stay closed is made visible (a real wall), never an invisible box, and only when the user asks.
- **Every tree trunk gets a collider**: one capsule per tree instance fitted to the visible trunk at 0.5–1.5 m (radius within ~+5 cm), tilted with leaning trunks; multi-stem trees, clump culms and prop or pillar roots get one capsule each. Shrubs and ground cover get none; tree-sized variants of shrub families count as trees. Audit coverage: every tree instance covered, no capsule oversized or floating.
- **Buildings are enterable from their approach**: a path, jetty or boardwalk leading to a building lands at an entrance (door ≥ 1.0 m wide, 2.1 m tall), and a deck linking the approach to a door is ≥ 1.2 m wide. Walk-test approach → door → interior → terrace for every building; never land an approach at a closed wall.
- **Jumping is on in every world** (VRChat's default jump impulse is 0). One local UdonSharp movement-settings script per world calls `SetJumpImpulse(3f)` (plus the default walk 2, run 4, strafe 2, gravity 1) for the local player in `OnPlayerJoined`. A world without it is a C.2 blocker.
- **Big furniture is solid.** Dining, kitchen, work and other big tables, kitchen counters and islands, bar counters, cabinets, sideboards, dressers, wardrobes, bookcases and appliance-sized pieces get a child GameObject named `SolidCollider` with one always-on, non-trigger `BoxCollider` over the piece's footprint from the floor to its top surface (plan JSON `solid: true`). Players can't walk through them and pickups rest on them. Beds and couches don't get one; they keep the lie-down collider.
- **Lie-down colliders.** Beds, couches and other lie-on furniture (cuddle platforms) get a collider on their top surface: a child GameObject named `LieDownCollider` with one non-trigger `BoxCollider`, **disabled by default** (inactive in the saved scene), switched on by ONE world-wide "lie-down colliders" Udon toggle. It is for non-full-body players; full-body players leave it off. Details: world-pipeline skill "Furniture colliders".
- Prefer one `BoxCollider`; otherwise a small number of locally axis-aligned boxes. `MeshCollider` is a last resort, **never on surfaces players walk on or brush past**.
- Stairs, steps and terraces get one thin rotated ramp box per flight, never per-tread collision. Fitting building boxes and automated wall fitting: agent `world-builder` "Unity rules".

### No seats unless explicitly requested

**Never add `VRC_Station` / `VRCStation` to furniture or other props without an explicit user request.** Strip stations from imported prefabs; never restore removed stations or add them for convenience. This is a user preference, not a performance tradeoff. When the user does ask for seats, record it in the world's `WORLD.md`.

### World sounds

Every world has world sounds.

- **With a video player:** an idle playlist that plays when nobody has queued anything (VizVid `idleMode` PlayDefaultPlaylist; pure-music uploads only, no music videos with talking or skits).
- **Without one:** ambient sound matching the world as one or a few looping global 2D sources (rain where it rains; wind and leaves rustling for forests and tree worlds; waves added for sea or coast worlds).
- **Spawn settings menu:** controls the ever-present sound only, local only, saved with Persistence (below). Global ambience gets its own control: on/off plus quieter (a volume step or slider). A video player gets its own on/off switch, which is all its music needs; no quieter control. The two are separate: the video player switch never turns the ambience off or down, and the ambience control never touches the video player.
- **Ambience control near the video player:** a world with both ambience and a video player repeats the ambience control (on/off plus quieter) near each video player's screen or controls. It drives the same saved setting as the spawn control, and both show the same state.
- **One video player per area, heard only there:** every video player belongs to one area (a room, a teleport island, a lounge) and is fully separate from the others: its own player instance, queue and playback state, sync and on/off switch, never one shared player mirrored to several screens. A player hears only the video player of the area he is in; every other one is silent for him. Do it with `VideoAudioZones` (`.omp/templates/udon/`), which sets `AudioSource.enabled = false` on every speaker outside the local player's area; never rely on mute, volume or 3D falloff for that, and never put an audio filter component on a video speaker (hard rule 16). Falloff only shapes the sound inside the area. Proof: `AWDK.AgentTools.VideoAudioGate.Check()` says OK, ClientSim shows only the area's own speaker enabled in each area, and a Build & Test row confirms it by ear.
- **Small local sounds** (a running shower or tap, a fireplace, prop effects) are not world sound: they get no off or quieter control and follow no setting.
- **Loops** are CC0/licensed, compressed (Vorbis, streaming or compressed-in-memory), credited, and loop seamlessly: smooth the beginning and end (crossfade the tail into the head, short fades, cut at a zero crossing) and prove the wrap (last + first seconds joined) has no click, gap or level step.

### Working taps and showers

Every beer or drinks tap and every shower in a world works: the player clicks the fixture's own handle or valve and liquid runs; the next click stops it. This is a standing request for all worlds, so these fixtures need no per-world request.

- **Click target:** one tight trigger collider on the existing handle or valve of the placed model (within its mesh bounds + 2 cm), interaction `proximity` 0.1 m like pickups: the player has to put a hand on it, and it never highlights or fires from across the room or the far side of a counter. No switch object added beside it, no remote proxy.
- **Liquid:** one shared particle prefab per kind (tap stream, shower spray) with a lit material that reads as beer or water in the room's light; no emission. It starts at the spout or nozzle face and ends at the drip tray or shower floor (collision or lifetime), never through a counter, floor, glass or wall. Systems are stopped when off, not left emitting zero.
- **Script:** one shared UdonSharp script per world for all such fixtures; on/off synced so others and late joiners see it; default off; a fixture inside a room that resets when empty switches off with it.
- **Sound:** optional short-range 3D loop per running fixture; it follows the world-sound setting.
- **Proof:** in ClientSim each fixture is clicked on and off as a player and captured in both states; the particle audit is clean. playtest-reviewer checks every one.

### Player options persist

Every setting or option a player picks in a world (toggles such as lie-down colliders, language, sliders, quality or comfort choices) is saved with VRChat Persistence and re-applied on later visits.

- Use `PlayerData` (local player only, SDK >= 3.7.4): apply the default in `Start`; write in the handler that changes the option (`PlayerData.SetBool(key, v)`; the setter takes `(key, value)`, no player argument); read in `OnPlayerRestored(player)` for the local player (`PlayerData.TryGetBool(player, key, out v)`) and re-apply the option and its UI state there; guard writes with a flag set in `OnPlayerRestored`.
- One namespaced key per option (`<script>.<option>`). Nothing synced, no `VRCEnablePersistence` needed.
- Proof in ClientSim: change the option, read `ClientSimStorage/PlayerData/PlayerData_1_World_<Name>.json`, stop, play again, read the option back (reset the JSON to `{}` afterwards).
- Reference: `.omp/skills/unity-vrc-udon-sharp/references/persistence.md`.

### Pickups

- Only explicitly requested objects become pickups.
- Every pickup uses **`VRC_Pickup.proximity = 0.1f`** (10 cm), never 0, 0.2 or the SDK default 2 m.
- Every pickup uses **`VRC_Pickup.AutoHoldMode.No`**, never `Yes` or `AutoDetect`. Preserve gravity and networking.
- Apply both settings to scene instances, new/imported pickups and authored/exported prefabs. Audit existing pickups whenever modifying their scene.
- Use one tight primitive collider around the actual grabbable prop (a requested pickup is a grabbable object, not a furniture collider). Never oversize it or add remote interaction proxies. Investigate stray triggers for excessive reach; do not increase proximity as a workaround.
- Desktop reach compensation means desktop and VR effective reach can differ.

## Knowledge, recurring checks and backups

- **Record useful discoveries before moving on:**

  | What | Where |
  |---|---|
  | session-local gotchas and preferences | auto-memory |
  | project facts | the project's `AGENTS.md` or `WORLD.md` |
  | a transferable technique | a note in `.omp/knowledge/notes/` (format and sanitizing rules: [`.omp/knowledge/README.md`](knowledge/README.md); then `python .omp/scripts/build-knowledge-index.py`) |
  | a change to how a pipeline stage runs | an edit to `.omp/skills/world-pipeline/SKILL.md` or the relevant `.omp/agents/*.md` |
  | a skill-sized workflow | a skill in `.omp/skills/` (create or update one) |

  Preserve measured evidence and context; never duplicate project status in workspace guidance.
- **Lessons capture: self-improvement after fixing poor first attempts.** When the user judges something you built as bad (broken, ugly, wrong) and a later fix produces a result the user confirms is better, capture the lesson before moving on: what was built, the user's words, what went wrong in the first attempt and why, and what fixed it, filed by the table above. Save the working scripts/tools that produced the fix next to the note or skill, or in the project's `Tools/`. Only the user's word counts for both the "bad" and the "better" verdict: reviewer findings, your own screenshots or metrics never trigger or confirm a lesson. Do not log routine work, first-try successes or unconfirmed fixes.
- **Notes are compiled into skills.** Each knowledge topic has a checklist in its owning skill (`references/lessons-<topic>.md`, or `reference/` where the skill uses that folder): one line per note, `- **rule** — why.`, no links. Adding a note means adding its line there too; skills never link notes (grep `.omp/knowledge/notes/` when you need the evidence).
- **AWDK lives in `.omp/` and is the single source of truth**: pipeline skill (`.omp/skills/world-pipeline`), agents (`.omp/agents/`), knowledge notes (`.omp/knowledge/`), docs (`.omp/docs/`), templates (`.omp/templates/`), the Unity package (`.omp/unity-package/com.awdk.agenttools`), helper scripts (`.omp/scripts/`) and `.omp/CREDITS.md`. Edit these files directly; credit every external source in `.omp/CREDITS.md`. **Keep this file to always-relevant rules**: stage- or task-specific guidance goes to the agent or skill that does that stage, with a routing row here.
- **Sources never inline.** A skill's sources go only in `.omp/skills/<skill>/SOURCES.md` (grouped by the citing file); kit-wide ones in `.omp/CREDITS.md`. `SKILL.md`, references, agents, templates and this file carry no citation tags, source links or note links. Keep only URLs an agent must open to do the task (downloads, asset sites, tools, APIs). Open `SOURCES.md` only to check where a claim came from.
- **The kit repo.** `.omp/` is the kit's own git repo, published as the public AWDK repo. Commit a checkpoint after each meaningful skill/agent/knowledge change and before and after each kit test run's fixes: `git -C .omp add -A && git -C .omp commit -m "<what changed>"`. The pre-commit leak check must pass (personal content goes to `.omp/local/`; never `--no-verify`). Agents never push; the owner pushes, or asks for it explicitly. Every push is a release: run `python .omp/scripts/check_kit.py`, bump `.omp/VERSION` (semver; pre-1.0 minor = rule/brief changes, patch = fixes), add a dated entry to `.omp/CHANGELOG.md` covering every commit since the last tag, commit, tag `vX.Y.Z`, push with `--follow-tags`.
- **Recurring checks.** Turn recurring factual audits into reusable executable checks; reuse existing tooling first. Keep one-off checks disposable. Default read-only, report object/asset IDs and observed values; fixes need explicit mutation scope. Checks never replace visual review.
- **Project backups.** After significant project work, make a local backup commit in that project's repo: background `git -C <project> add -A` (can take minutes), then commit with a concise checkpoint message. **Never push or add remotes.** Before a new world's first `git add`, copy [`.omp/scripts/unity-world.gitignore`](scripts/unity-world.gitignore) to the project root as `.gitignore` and install the pre-commit hook (size guard + review prune): `printf '#!/bin/sh\nexec python ../.omp/scripts/git_size_guard.py\n' > <project>/.git/hooks/pre-commit`.
- **No project litter: use `<project>/_tmp/` and delete when done.** Every temporary agent output — review and validation captures, contact sheets, raw frames, PropGate/audit/perf TSVs, logs, temp JSONs and working review `.md` reports — goes **only** inside `<project>/_tmp/<task>/` (gitignored), never in `Design/`, `SourceAssets/`, `Source/`, `Captures/`, `E2E/` or `Tools/`. Re-reviews overwrite `_tmp/<task>/` rather than spawning `_r1`/`_r2`/`_r3` trees. As soon as a validation pass finishes or a gate returns SHIP IT, record the durable summary (`WORLD.md` review ledger, `Design/assets_reviewed.tsv`, `FINDINGS.jsonl`, `BUILD_AND_TEST.md`) and **delete `_tmp/<task>/`**. `WorldCapture` writes JPEG; ask for `"png":true` only for pixel-diff proofs. On every commit the hook runs [`prune_reviews.py`](scripts/prune_reviews.py): it sweeps `_tmp/` files untouched > 24 h, cleans legacy `Design/reviews/` and `Design/_reviews/` litter and removes empty folders, while always protecting permanent ledgers, images referenced by `FINDINGS.jsonl` or `STEER.jsonl`, `Design/picks/`, `Design/lock/`, source assets and user-facing pictures (beauty shots, promo, thumbnails, `00_Deliverables/`, `Pictures/` — never put those in `_tmp/`).
- **Images, video and raw captures are not tracked**: the template ignores `*.png`, `*.jpg`, `*.exr`, `*.mp4` and similar everywhere, lightmaps included; `.meta` files stay tracked. Tracked exceptions: `Design/picks/`, `Design/lock/`, `Pictures/` and the project's own hand-made product textures (one `!/<folder>/**` line per folder in its `.gitignore`). Never `git add -f` an ignored image.
- **History is pruned only when the user asks, by hand; never automatically.**
- Never edit or commit `Library/`. Unity caches/build outputs (`Library/`, `Temp/`, `Logs/`, `UserSettings/`, generated `.csproj`/`.sln`, builds) remain ignored.
