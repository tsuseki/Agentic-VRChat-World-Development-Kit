---
name: world-pipeline
description: End-to-end procedure for building a complete VRChat world from a description. Covers information gathering, the concept (text → image style concept art and style rounds, plus shell-layout blockouts in Unity shown as plain captures) and one Design Lock (phase A), a 2D zoning plan inside the locked shells and a greybox of massing and rough furniture zones (B), Build-out as the main plan → build → review loop per area where real furniture is placed and judged in 3D, plus interactions and playability (C), then lighting, performance, ship and retro (D), to a ready-to-upload world. Load at the start of any "make me a world" request, or when resuming a world that has a WORLD.md.
---

# VRChat world pipeline

You are the **orchestrator**. You talk to the user, own `WORLD.md`, run every stage in order,
dispatch builders and reviewers, and stop where the user asked to decide. Subagents cannot ask
the user anything, so every question to the user comes from you.

Phase A locks the world's style, shells, purpose and targets; after that, agents build the whole
world to the end. The user decides the concept and style (up front) and the final upload.

| Phase | Stages | Who decides |
|---|---|---|
| **A · Concept** | A.1 Setup · A.2 Information gathering · A.3 Concept (shell layout + concept art) · A.4 Design Lock | the user |
| **B · Blueprint** | B.1 Floor plan · B.2 Greybox | agents (one optional user review, on in "Every step") |
| **C · Build** | C.1 Build-out (the main loop, one pass after another) · C.2 Interactions & playability | agents |
| **D · Finish** | D.1 Lighting · D.2 Performance · D.3 Ship · D.4 Retro; any change needed loops back to C | agents, then the user uploads |

A stylistic choice the lock did not settle is a **lock gap** ("Lock gaps"): a missing
information-gathering question.

## Files

Paths written as `.omp/...` resolve from the workspace root (`<workspace>`); Markdown links
resolve from the file that contains them.

| File | Purpose |
|---|---|
| `<project>/WORLD.md` | The brief, the involvement settings, the Design Lock table, the shell layout, floor plan and greybox pick, the prop schedule, the Build-out area tracker, the review ledger, decisions log, lock gaps, stage status. Single source of truth. Template: `.omp/templates/WORLD.template.md` |
| `<project>/STEER.jsonl` (+ generated `DECISIONS.md`, `DECISIONS.json`, `STEER.md`; vocabulary `steer_parts.txt`) | The **decision database**: every decision, steer, pick and rejection from the user, in their exact words. Rules, labels and commands: `.omp/AGENTS.md` "User decisions and picked art". Here: record the moment the user steers, before acting; check the decisions before every brief, resume and question to the user; every brief carries the records and picked image paths it depends on under "## User decisions (binding)" (the world-decisions extension appends the ranked ones; add what it missed). New world: add its floors and areas to `steer_parts.txt`. The `WORLD.md` Decisions log keeps the reasoning behind agent picks |
| `<project>/Design/picks/` | Every image the user liked, copied by `steer.py pick` (`S-NNNN_<name>.png`); `rejected/` holds the art the user turned down. Never move or rename these files |
| `<project>/Design/lock/` | Every image the user approved for the lock, plus `lock.json` (captions, tags, feel lines). The feel target every builder and reviewer works to |
| `<project>/Design/concepts/genNN-<route>/` | A.3 images only, **one folder per generation** (route `text`, `3d` or `style`): `<letter>_<view>.png` (3D route: plain Unity captures, no paint-overs). This is the only folder the user looks at |
| `<project>/Design/_prompts/genNN-<route>/` | Agent-only: the prompt files, pitches and notes for the matching generation. Never shown to the user; pitches are summarised in chat |
| `<project>/Design/layout/` | A.3 shell layouts as data (`vN.json`: building and tree volumes, levels, bridges and paths, ground/water, spawn, extent); the picked one is also the scene root `SHELL_PICK` |
| `<project>/Design/plans/` | B.1 zoning plans inside the locked shells (`vN.png` + `vN.json`: rooms, doors, circulation, rough `furnitureZones`), refined from the 3D greybox in B.2; C.1 records the placed big furniture in the `furniture` list, exported from the scene |
| `<project>/Design/assets_reviewed.tsv` | The model gate's registry: one row per reviewed model file (model, file, sha256, verdict, score, round, date), written by asset-reviewer ("Model gate") |
| `<project>/_tmp/` | Gitignored disposable scratch for all agent validation pics, captures, logs, TSVs and working review notes; deleted on pass completion / SHIP IT and auto-swept > 24 h on commit |
| `<project>/Design/worlds/<World>/FINDINGS.jsonl` | The findings ledger: one permanent case per thing the user pointed out, written only through `python .omp/scripts/findings.py` ("Findings ledger") |
| `<project>/Design/worlds/<World>/BUILD_AND_TEST.md` | The user's Build and Test list, written by playtest-reviewer: everything ClientSim cannot show, each line with what to do and what to look for ("Runtime gate") |
| [references/intake.md](references/intake.md) | Information gathering: the checklist of required facts, extraction from what the user supplied, gap questions, concept rounds, defaults, involvement, lock-gap questions |
| [spatial-design](../spatial-design/SKILL.md) | Architecture and interior-design guide (`references/spatial-design.md`): space archetypes, massing, per-archetype rules, intimacy gradient, checklists for architect and reviewers; plus the research and case studies behind it |
| [clip-planes](../clip-planes/SKILL.md) | Clip planes, fog vs the far cut, float precision and world extent (256/512 m radii), teleport-island placement, distant scenery, z-fight separation; setup checklist |
| [references/review-protocol.md](references/review-protocol.md) | Shared rules for all reviewers (capture, verdict and score, images as content and feel references, judging against the lock, reviewers by stage, trial logging) and for the agent that dispatches them |
| [references/island-projects.md](references/island-projects.md) | Building a teleport island in its own Unity project in parallel to the main world: setup, what stays in the main project, build rules, ready-to-merge test, the merge, reviews after it |
| [pipeline-trial](../pipeline-trial/SKILL.md) | Trial runs: checkpoint after every stage, `Trial/log.jsonl` event log, HTML/PDF reports, agreement rate |
| `ZFightScan`, `WorldCapture`, `ZFightRender`, `PerfSample`, `WorldAudit`, `PropGate` (`MeshScan`, `ContactSweep`, `OverhangCheck`, `ParticleAudit`, `UnlitPropAudit`, `GeneratedMeshCensus`, `JointCheck`) | Editor package `com.awdk.agenttools` (`.omp/docs/unity-tools.md`); the checks every gate uses |

## Agents

| Agent | Role | Stages | Mutates |
|---|---|---|---|
| `world-architect` | World kind and optional VIP island; A.3 style-track concept art and style rounds, shell-layout blockouts with a pitch per option; B.1 zoning plans; B.2 greybox variants. Never places furniture | A.3, B.1, B.2 | Scratch roots / shell and greybox only |
| `world-builder` | Executes one pass of a build stage in Unity: Build-out areas, interactions and colliders, lighting | C.1, C.2, D.1 | Scene, within the pass's scope |
| `asset-finder` | Finds existing models and materials as each Build-out pass needs them, before anything is modelled or generated | C.1 | No |
| `blender-modeler` | Models custom props and architecture pieces; drapes cloth by simulation | C.1 | Blender + exports |
| `perf-optimizer` | Play-mode measurement, per-system cost attribution, reversible fixes with proof | D.2 | Scene (reversible fixes) |

- **Reviewers** (`layout-`, `asset-`, `dressing-`, `playtest-`, `material-`, `final-reviewer`):
  "Gates around the build". They mutate nothing.
- **No style reviewer.** A.3 style rounds and text-route images are judged by the user. The rest of
  that job is split between world-architect's pitches, the user's picks, dressing-reviewer's
  board-match criterion and final-reviewer's mood check.
- **Unity is one shared editor.** One agent uses it at a time: a builder, or one editor reviewer
  (layout, dressing, material, final), or playtest-reviewer, which needs it to itself in play mode.
  File-only agents (asset-reviewer, blender-modeler, blender-optimizer, asset-finder, image work)
  run in parallel with editor work.

## Decisions and involvement

Ask the involvement preset at the end of information gathering and store it in WORLD.md. Every
decision is either `user` (stop and ask, with options, the reviewer's scores and ranking and your
recommendation) or `agent` (the top-scored option is taken, logged and reported in the next
message). The user can change the setting at any time ("from now on just go").

| Preset | User decides |
|---|---|
| **Design lock, then autopilot** (default) | A.2 (answers to gaps), A.3 concept pick (layout + look) and each style round, A.4 lock, D.3 upload |
| **Every step** (trials and calibration) | the default plus a checkpoint after every stage, including the B review (floor plan and greybox) |
| **Custom** | the default plus the stops the user names |

Who decides at each stage, and the rule an `agent` decision follows (the stage's gate, top score
on a ranking): the table in "Stages and gates".

- **A.3 stays `user` in every preset**: the concept and style are the user's taste. If the user
  says "you decide" for a round, take the best fit (the top-scored shell layout) and show it on the
  lock sheet for the A.4 approval.
- **D.3 is always `user`**: uploading needs the user's own VRChat login. Every preset ends with the
  ready-to-upload report ("D.3 Ship") and the user decides whether to upload.
- **At every `user` decision** show images (never ASCII plans), every option's score and reasons,
  your recommendation, and the option to "pick with changes".
- **Record** every user decision in the decision database the moment it is made (`steer.py add`;
  images with `steer.py pick`, rejections with `pick --reject`), and every agent pick in WORLD.md
  Decisions (the scores and ranking).

## Stages and gates

Every stage from A.3 to D.2 runs the "Plan → Build → Review loop". Load the matching skill before a
stage: Udon → `unity-vrc-udon-sharp`; SDK/components → `unity-vrc-world-sdk-3`; bake →
`bakery-light-baking`, plus `lightmap-allocation` for who gets texels; assets →
`worldbuilding-assets`; perf → `vrchat-world-optimization`; clip planes, fog, world extent →
`clip-planes`; odd behaviour → `vrchat-world-gotchas`. Under `pipeline-trial` every builder and
reviewer appends events to `<project>/Trial/log.jsonl` and you stop at a checkpoint after every
stage (that skill's "Checkpoints").

| Stage | Who | Output | Gate (the rule an agent decision follows) | Decides: default / Every step |
|---|---|---|---|---|
| A.1 Setup | orchestrator | ready editor | console has no `error CS` | none |
| A.2 Information gathering | orchestrator | WORLD.md Brief + References table + involvement | user answers the gap questions and confirms the one-paragraph summary and the reference captions | user / user |
| A.3 Concept (style track + layout track) | world-architect | `SHELL_*` roots, images-only `concepts/genNN-<route>/` per generation, agent-only `_prompts/genNN-<route>/`, `layout/vN.json`, lock images | layout-reviewer ranks and scores the shell layouts (structure, massing, scale vs reference eye height, world extent, divergence) → **user picks** layout + look together (the pick is the acceptance; no SHIP IT loop at A.3); style track and style rounds: no reviewer → **user picks** per round until approved | user / user |
| A.4 Design Lock | orchestrator | `Design/lock/` + `lock.json`, WORLD.md Design Lock | **user approves once** | user / user |
| B.1 Floor plan (zoning) | world-architect | `plans/vN.png` + `plans/vN.json` (schema in world-architect) | layout-reviewer ranks and scores (spatial-design §1–§4) → top score is the pick | agent / user (B review) |
| B.2 Greybox | world-architect | `GREY_PICK`, plan JSON with `furnitureZones` | layout-reviewer ranks and scores the variants in 3D from eye height → top score is the pick; then SHIP IT on the refined pick incl. world size limits (clip-planes §7) | agent / user (B review) |
| B review | orchestrator | none | optional user review of plan and greybox: off by default, on in "Every step" | none / user |
| C.1 Build-out | world-builder (+ asset-finder, blender-modeler, asset-reviewer) | finished, furnished areas; furniture record; PropGate output | per area: asset-reviewer SHIP IT on every model before import → z-fight scan clean + PropGate output → dressing-reviewer SHIP IT per pass, judged in 3D | agent / checkpoint |
| C.2 Interactions & playability | world-builder, then playtest-reviewer | working Udon, collision, the filled WORLD.md C.2 table, PropGate output, underwater job logs and preset sheet, world-extent data; `PLAYTEST_r<N>.md`, `BUILD_AND_TEST.md` | console clean; z-fight scan + WorldAudit clean (incl. `NO_JUMPING` 0) + PropGate output → dressing-reviewer SHIP IT on the placed interaction objects (statics) **and** playtest-reviewer SHIP IT from its own play-mode walk ("Runtime gate") | agent / checkpoint |
| D.1 Lighting (QUICK bakes, then the normal bake) | world-builder (`bakery-light-baking`, its Progressive GPU section without Bakery; `lightmap-allocation`), material-reviewer, final-reviewer | baked scene + lightmap/probe timestamps + UV2 audit TSV; per bake the QUICK evidence (pair sheets, look table, fingerprint output); `MATERIAL_<area>_r<N>.md` | material-reviewer SHIP IT at M1 → QUICK bake passed by builder and orchestrator → DRAFT OK from final-reviewer and material-reviewer → normal bake → material-reviewer M2 SHIP IT → final-reviewer FINAL SHIP IT | agent / checkpoint |
| D.2 Performance | perf-optimizer | measured report + applied fixes | budgets in `perf-optimizer` (`.omp/agents/perf-optimizer.md`) "Default budgets" met (or the brief's own); any visual change → final-reviewer PERF REGRESSION SHIP IT | agent / checkpoint |
| D.3 Ship | orchestrator (+ playtest-reviewer) | build, `BUILD_AND_TEST.md`, the ready-to-upload report | final-reviewer FINAL and playtest-reviewer UPLOAD GATE SHIP IT on the same commit, no findings case open → the user uploads; never an agent decision | user / user |
| D.4 Retro | orchestrator | notes/skills, intake.md | none | none |

What each stage does:

- **A.1 Setup.** Project exists (VCC), Unity open, editor bridge connected and targeted, packages
  (Worlds SDK, VRC Light Volumes `red.sim.lightvolumes` 3.x, Bakery if licensed),
  `com.awdk.agenttools` (WorldCapture for the A.3 captures), `WORLD.md` and the project's own
  `AGENTS.md` created (`.omp/docs/new-world.md` step 5; create them now if missing). The editor
  must be ready: A.3 builds in it.
- **A.2 Information gathering.** Extract the checklist facts from whatever the user supplied
  (description, design doc, reference images, an existing WORLD.md), then ask only about gaps,
  batched ([intake.md](references/intake.md)). Reference images are saved to `Design/references/`
  and tagged.
- **A.3 Concept, A.4 Design Lock.** "Design Lock" ("Rounds", "A.4 Design Lock").
- **B.1 Floor plan.** Zoning only, inside the locked shells, **no furniture**: 2–3 variants on
  *different plan organisations* (spatial-design §1.3), with rough furniture zones as labelled
  areas ("seating for 5"), never pieces.
- **B.2 Greybox.** 3–4 variant blockouts of the picked plan (roots `GREY_A`, `GREY_B`, …) in a
  scratch area: massing **plus at most rough furniture zones** as flat labelled floor patches,
  never true-to-size furniture placeholders. One is picked, refined and renamed `GREY_PICK`. No
  furniture transforms are exported. **Not playable**: no colliders, spawn, stair ramps, teleport
  doors or clip planes yet. Contents of both stages: world-architect "Deliverables per stage".
- **C.1 Build-out.** "Build-out: the main build loop". Built at the real origin from the plan
  JSON, replacing `GREY_PICK`; the other `GREY_*` roots are deleted at the start of C.1.
- **C.2 Interactions & playability.** "C.2 work list"; **D.3 Ship:** "D.3 Ship".
- **D.1 Lighting.** The bake workflow is owned by `bakery-light-baking` "Baking rules" and "Bake
  loop"; this is its place in the stage. In order:
  1. material-reviewer M1 on the unbaked scene; the pre-bake allocation audit; Light Volumes
     fitted to every playable area with the coverage check clean, plus a coarse fallback probe
     grid.
  2. QUICK bake (10 minutes at most) → the whole post-bake sequence on its result → the look
     check of every surface kind in every baked area and of every area outside the bake's scope,
     as same-camera pairs against the last accepted bake. Anything unexplained fails the QUICK:
     the builder tweaks and re-QUICKs until everything looks all right.
  3. The orchestrator opens every sheet of the builder's QUICK evidence and writes down, per
     area and kind, what he saw and what he did not look at. A return without that evidence
     goes back to the builder.
  4. One reviewer round on the passed QUICK: final-reviewer DRAFT and material-reviewer DRAFT.
  5. Only then, and only when the user asked for the final lighting, the normal bake (a full
     Render bakes the volumes) → post-bake sequence, reflection probes included → the same look
     check again → post-bake allocation checks → material-reviewer M2 → final-reviewer FINAL.

  The orchestrator never briefs a normal bake while step 2, 3 or 4 is open for the current
  commit, and the builder refuses one. A bake of one area or island also proves the rest of the
  world unchanged ("Bake loop", "Partial bakes").
- **D.2 Performance.** Measure, attribute, reversible fixes.
- **D.4 Retro.** "Lessons capture"; every lock gap becomes an information-gathering question or a
  lock item ("Lock gaps").

**Confirmed 3D is never redrawn in 2D.** Once the user confirms a 3D blockout, never go back to 2D
plan rounds for what it settled. Shell changes after the A.3 pick are made on `SHELL_PICK` (B.1
only zones the interior inside it). Once the greybox (or any built state after it) is confirmed,
every change, a room swap or re-zoning included, is made on the scene, captured from eye height
and reviewed there, and the plan JSON is updated from the scene.

### C.2 work list

Built once the real objects exist; details in world-builder "Interactions & playability".

- **Collision:** colliders on walls, floors and big solid masses; "Furniture colliders (C.2)"; one
  ramp box per stair flight; spawn.
- **Jumping on:** `PlayerMovementSettings` from `.omp/templates/udon/`, placed at project setup;
  standard, never a question for the user.
- **Underwater effect on every body of water players can enter:** `.omp/templates/underwater/`,
  one `UnderwaterKit.Install` per water body, preset Subtle unless the user picked Strong, tint
  matched to the water; a world default like jumping, never a question. Proof per its README:
  `sweep`/`bob`/`dive` in ClientSim, fog restored bit-exact, nothing visible from above,
  Subtle/Strong frames rendered in play mode.
- **Udon** (load `unity-vrc-udon-sharp`): clickable teleport doors on the real doors; teleport
  islands inside the clip-planes §4 radii; **movement between floors** (stairs first, then teleport
  lifts with a button per floor and click-teleport ladders, all on
  `.omp/templates/udon/TeleportDoor.cs.txt`); toggles incl. the lie-down toggle; video; pickups
  (only if requested); the VIP gate if the plan has one.
- **No world mirrors** (VRChat has personal mirrors); only real ones in bathrooms, gyms and
  dance/dressing rooms.
- **Clip planes and fog:** Reference Camera near/far, runtime near/far Udon script (cuddle worlds:
  near 0.001–0.01) and fog per clip-planes §2 (scene fog on in any world with enterable water).
- **Walk test:** the builder's own, in play mode; it never replaces the runtime gate.

### D.3 Ship

1. Sweep `__*__` objects and assert 0 realtime/mixed lights.
2. Thumbnail ([`.omp/skills/vrchat-world-thumbnail/SKILL.md`](../vrchat-world-thumbnail/SKILL.md)).
3. playtest-reviewer UPLOAD GATE on the state to upload, then SDK build & test.
4. **Upload readiness:** final-reviewer FINAL SHIP IT and playtest-reviewer UPLOAD GATE SHIP IT on
   the same commit, every review-ledger row `SHIP IT`, no findings case open.
5. The ready-to-upload report: both verdicts with their scores, the Build and Test list for the
   user to run, the findings cases by id and status, the thumbnail, the lock gaps decided
   provisionally.
6. **The user runs the list and uploads.** A row he marks `fail` becomes a findings case and blocks
   the upload until it passes again ("Runtime gate").

### Furniture colliders (C.2)

Which pieces are big furniture or lie-on furniture: `.omp/AGENTS.md` "Movement collision". Small
props get none.

| Plan JSON flag | Child GameObject | Collider |
|---|---|---|
| `solid: true` (big furniture) | `SolidCollider` | one always-on, non-trigger `BoxCollider` over the footprint, floor to top surface; requested pickups rest on it |
| `lieDown: true` (beds, couches, cuddle platforms) | `LieDownCollider` | one non-trigger `BoxCollider` on the top surface (seat or mattress height), **inactive in the saved scene** |

- ONE world-wide "lie-down colliders" toggle (UdonSharp `LieDownColliderToggle`) enables them all,
  for non-full-body players. Full-body players leave it off: they set their own height and pose.
- Chairs, stools, couches, armchairs and coffee, side and bedside tables stay walk-through.
- WorldAudit flags any other prop collider, a `LieDownCollider` that is active and enabled, a
  trigger or not a BoxCollider, and a `SolidCollider` that is off, a trigger or not a BoxCollider.
  It can't tell big from small furniture: dressing-reviewer checks that every `solid` piece has
  one and no small piece does.

### Loop back (D → C)

Any change needed in phase D (a lighting or perf review exposes a build issue, or the user wants a
change) goes back to C:

1. The fix runs as a C.1 or C.2 pass with its gates for the affected area; a replaced or
   re-exported model passes the model gate first.
2. Redo the affected D steps: re-fit and rebake the Light Volumes when geometry moved
   (`bakery-light-baking` "Light Volumes follow the geometry"), rebake the area by the bake loop
   (QUICK, look check, DRAFT rounds, then the normal bake), rebake the reflection probes,
   re-measure performance, rerun material-reviewer M2 and final-reviewer, and rerun
   playtest-reviewer when the fix touched anything that runs.
3. Log each loop back in WORLD.md Decisions; under `pipeline-trial` also as a `loop_back` event in
   the D stage (`to`: the C stage, `reason`, `ref`: the review that raised it, `redo`: the D steps
   to repeat).

### Z-fighting gate (C.1, C.2, D.1, D.2)

- After **every** placement batch the builder runs `ZFightScan.Start(rootPath)` and polls
  `ZFightScan.Status()` (bridge `eval`) with `rootPath` set to the area it touched, fixes every
  pair ≥ 4 cm² on a player-visible surface, and re-runs until `PAIRS=0 COMPLETE`.
- Only a report ending `PAIRS=0 COMPLETE` is clean. `PARTIAL` (cancelled or superseded by a new
  `Start()`), `ABORTED`, `ERROR` or `STATE=idle` (a script reload dropped the job) mean re-run.
  Never start a second scan while one is running.
- For close-up views also run `ZFightRender`: per-renderer ID passes with a depth-tie tolerance
  modelling VRChat PC's 32-bit float reversed-Z depth buffer (independent of the near clip); it
  shows which overlaps are visible. Set `ZFightRender.DepthFormat = ZDepthFormat.Fixed24` for
  worlds that also ship to 24-bit platforms.
- The builder attaches the final scan output to the reviewer brief.
- Fixes, in order of preference:
  1. delete the hidden face/duplicate;
  2. inset or shorten the hidden part;
  3. offset the *smaller* surface along its normal by at least 2 mm on PC (2×10⁻⁶·(R + d) once
     R + d > 1000 m, R = largest |coordinate|, d = longest view distance), or, for worlds that also
     ship to 24-bit platforms, by `ZFightRender.Tolerance(d)` under `Fixed24` rounded up (≈ 1 mm at
     10 m, 5 mm at 20 m, 2 cm at 40 m; never under 2 mm);
  4. merge the two into one mesh.

  Never fix by nudging a whole building.
- Positive control (once per new scanner version, and whenever a clean result is surprising): two
  quads, same plane, overlapping by 0.5 m² in a temporary additive scene, so the scanner must
  report 1 pair; offset one by 5 mm, so it must report 0.

### Measured gate: PropGate (C.1, C.2, every loop-back fix)

Before a builder returns it runs `PropGate.Start(rootPath, outDir)` on every root it touched and
polls `PropGate.Status()` until its report ends `COMPLETE` (`rootPath` takes several roots
separated by `;`). The run writes one TSV per check and `<outDir>/propgate_summary.tsv`
(`.omp/docs/unity-tools.md`): `MeshScan`, `ContactSweep`, `OverhangCheck`, `ParticleAudit`,
`UnlitPropAudit`, `GeneratedMeshCensus` and `JointCheck` (every declared `Joint_*` point against
the surface it attaches to; an open joint is a blocker).

- A return without PropGate output for its roots is not accepted: send it back.
- The builder fixes the cause of every row or reports it. It never scales, hides, buries, disables
  or re-shades something to clear a row (world-builder "Done rules").
- Every reviewer reruns the checks in its scope and quotes its own numbers; the builder's TSVs are
  not evidence (review-protocol "Measured checks: rerun them").
- Checks locate defects. A clean PropGate never declares a visual result good.

### Unity safety

Editor rules (bridge time limit, time budgets on geometry loops, `MarkSceneDirty`): `.omp/AGENTS.md`
"Unity Editor safety". Save at the end of each stage and commit a checkpoint (never push).

**Regenerable layout:** encode the shell as data (room polygons, doors, furniture zones) consumed
by a builder script, so "make the hallway wider" is a data change, not hand surgery. Keep furniture
and hand dressing outside generated roots; the `furniture` list records them, it never drives them.

## Plan → Build → Review loop

Every build stage (A.3 shell layouts, B.1, B.2, C.1, C.2, D.1, D.2) runs its passes with this loop;
"Stages and gates" only names the scope and the reviewer.

1. **Plan.** Before each pass the builder writes a short pass plan: area, goal, what changes,
   which assets, the review criteria it expects to meet. Log it in WORLD.md (Build-out area
   tracker or Stage status); under `pipeline-trial` also as a `decision` event, and the pass as an
   `attempt` event.
2. **Build.** Execute that plan only; nothing outside its area or list. Z-fighting gate after every
   placement batch; `PropGate` on every touched root before returning.
3. **Review.** The stage reviewer's verdict and score (review-protocol "Verdict and score"). The
   reviewer reruns the measured checks and re-shoots the findings cases in its scope. **NEEDS WORK
   / MINOR FIXES is the next task list**: its findings plus the area's unfinished work become the
   next pass plan.

- The loop ends on SHIP IT with nothing left on the plan. Nobody waives a finding.
- After three rounds with no improvement on the same finding, change approach; if nothing
  actionable remains, report blocked with the evidence (review-protocol "For the agent that
  dispatches reviewers").
- After A.4 every reviewer judges against the Design Lock (review-protocol "Judging against the
  Design Lock").
- Scores show progress across passes; trials log them next to the user's own score.

**Review ledger: nothing drops out of the loop.** WORLD.md keeps a review ledger (template "Review
ledger"):

- One row per area or pass root: the commit and date of its last change, its last review per gate
  that applies (model: asset-reviewer; placement: dressing-reviewer; runtime: playtest-reviewer;
  surface: material-reviewer M1/M2; final: final-reviewer; each with verdict, scores, commit
  reviewed, report path) and its state: `SHIP IT`, `open findings` or `unreviewed`.
- A row is `SHIP IT` only when every gate that applies to it has SHIP IT on its current state and
  none of its findings cases is open. A row whose last change is newer than its last review is
  `unreviewed`.
- The orchestrator updates the row on every build pass and every verdict.
- Quick placements, tweak passes, effects, pickups, finds and loop-back fixes get rows like any
  area: small or hurried work is not exempt.
- While any row is `unreviewed` or has open findings, that row is the next task. The orchestrator
  does not stop, call the world ready or move to the next stage with open rows.
- The one exception is the user pausing the work or uploading it himself; then every report,
  including the last one before the stop, lists the open rows by name.
- A defect the user finds on a row marked SHIP IT reopens the row and is traced to the criterion
  that missed it (review-protocol "For the agent that dispatches reviewers").

**The orchestrator opens every sheet.** Before relaying any result (a builder's return, a
reviewer's verdict, a model sheet), open its contact sheets and close-ups and report what you saw,
not what the agent said. A result whose images you have not opened is reported as "not looked at".
A SHIP IT whose sheet shows a defect goes back to that reviewer with the image.
At D.1 that means every pair sheet of a bake: per area and surface kind, the outside-scope sheet
and the play-mode sheet (`bakery-light-baking` "Bake loop" step 6). "The lightmaps look clean" is
not what was asked; name the Light-Volume-lit props, pictures, lamps, reflections and unbaked
areas you looked at.

## Gates around the build

```
model delivered → asset-reviewer (file-only) → import + place (world-builder, PropGate) →
dressing-reviewer (C.1) → interactions (C.2) → dressing-reviewer (C.2 statics) + playtest-reviewer →
material-reviewer M1 → QUICK bake + post-bake steps + look check (repeat until it passes) →
final-reviewer DRAFT + material-reviewer DRAFT → normal bake + probes + look check →
material-reviewer M2 → final-reviewer → perf →
final-reviewer (regression) → playtest-reviewer (upload gate) → the user's Build and Test list →
upload
```

| Gate | Reviewer | Stages | Judges | Never judges |
|---|---|---|---|---|
| Structure | `layout-reviewer` | A.3, B.1, B.2 | ranks A.3 shell layouts, B.1 zoning plans and B.2 greybox variants in 3D from eye height, plus world size limits; signs off the refined greybox | furniture pieces, materials, lighting |
| Model | `asset-reviewer` | before every import or placement | one model alone, from its file and its own headless renders; writes the registry. File-only, never the editor | placement, the scene |
| Placement | `dressing-reviewer` | C.1, C.2 | what each Build-out pass placed and the placed interaction objects, statically, with separate **style** and **build** scores; CONCEPT PICK; decides lock gaps | model quality, material quality, runtime, lighting |
| Runtime | `playtest-reviewer` | C.2, D.3 (upload gate) | everything that runs, from its own play-mode (ClientSim) walk; writes the user's `BUILD_AND_TEST.md`. Leaves the editor out of play mode, scene not dirty | looks of static things |
| Surface | `material-reviewer` | D.1: M1 before the bake, DRAFT on the passed QUICK bake, M2 after the normal bake + probes | materials, shaders, textures in the scene's own light | mood, bake quality, placement, a model alone |
| Final | `final-reviewer` | D.1, D.2, D.3 | modes DRAFT (on the passed QUICK bake: mood vs the boards, nothing broken or changed outside the bake's scope), FINAL (lighting, bake quality, probes, final polish, world extent; the visual sign-off) and PERF REGRESSION (perf-driven visual losses) | composition, models, materials, runtime: anything the gates above own |

A defect seen by the wrong gate is routed to its owner, never scored twice.

### Model gate

Every model passes `asset-reviewer` before it is imported or placed, whoever delivered it:
blender-modeler, blender-optimizer, asset-finder, image-to-3D or a pack prefab.

- **Dispatch** as soon as models are delivered, in batches (many models per run, one registry row
  each). The gate is file-only, so it runs while the editor's one mutator keeps working.
- **Pass:** the WORLD.md path, each model's file and its JSON (`front`, `real_size_m`, `joints`),
  the picked concept image when one exists, the closest distance players see it from, and the
  previous report on a re-review. It makes its own renders; the deliverer's sheet is not evidence.
- **Result:** the verdict/numbers returned in the message and a durable row in
  `Design/assets_reviewed.tsv`; scratch renders in `_tmp/asset_gate/<Model>/` are deleted on SHIP IT.
- **Gate:** world-builder imports or places a file only while its current sha256 has a SHIP IT
  row. A re-export changes the hash and goes through the gate again. NEEDS WORK / MINOR FIXES go
  back to whoever delivered the model.
- **Misses:** a model that dressing-reviewer or the user finds bad in the scene goes back to this
  gate and is logged as an asset-reviewer miss in WORLD.md Decisions (under `pipeline-trial`, a
  `ledger` entry with fix target `reviewer-criterion`).

### Runtime gate

`playtest-reviewer` checks everything that runs, in play mode (ClientSim), itself. Builder logs are
not evidence.

- **When:** at C.2 after the interactions pass; after any later pass that adds or changes
  something that runs (an effect, a mover, a pickup, a teleport, a toggle, Udon); and at D.3 as
  the UPLOAD GATE, after final-reviewer's SHIP IT and the D.2 regression check, on the saved and
  committed state that will be uploaded.
- **Pass:** the WORLD.md path, the mode (C.2 / UPLOAD GATE), the scene and roots, the commit, the
  WORLD.md C.2 table (every teleport, lift, ladder, toggle, pickup, water body, video and sound
  source), the findings ledger path, the previous report and, when the user filled it in, the
  Build and Test list.
- **Result:** the verdict/report returned in chat (logged in `WORLD.md`; `_tmp/playtest/` deleted on
  SHIP IT) and the user's durable list `Design/worlds/<World>/BUILD_AND_TEST.md`
  (template `.omp/templates/BUILD_AND_TEST.template.md`):
  everything ClientSim cannot show (sync, late joiners, VR grab feel, real video playback,
  build-only rendering differences), each line with what to do and what to look for. "Cannot
  judge" is never silent: it is a line on that list.
- **The user's results:** the ready-to-upload report hands the user the list. For every row he
  marks `fail`, and for anything else he reports back, the orchestrator adds a findings case at
  once. A `fail` row blocks the upload until it passes again.

### Surface gate

`material-reviewer` judges whether every surface reads as the thing it is, in the open scene and
its own light. It uses the editor (edit-mode captures; DRAFT and M2 add one play-mode pass,
because Light Volumes push no data in edit mode) and reruns `UnlitPropAudit` itself.

| Round | When | Catches |
|---|---|---|
| **M1** | after dressing-reviewer's SHIP IT, before the bake | wrong shader, emissive props, texel density, mirrored images: cheap to fix before a bake |
| **DRAFT** | once, on the QUICK bake that builder and orchestrator passed, before the normal bake | Light-Volume-lit props white, black or off their lightmapped neighbours; pictures and screens gone dark, blocky or glowing; surfaces reading unlit |
| **M2** | after the normal bake and the reflection-probe re-bake, before final-reviewer | rim highlights, glass, "reads unlit", Light-Volume-lit vs lightmapped mismatch |

- **Pass:** the WORLD.md path, the round (M1 / DRAFT / M2), the area and roots, the commit, the
  boards' materials sheet, DRAFT and M2: the bake and probe timestamps, DRAFT: the bake's scope
  and the builder's QUICK evidence, the findings ledger path, the previous report.
- **Result:** the verdict/report returned in chat and logged in `WORLD.md` (`_tmp/material_<area>/`
  deleted on SHIP IT).
- A material fix after M2 that changes what was baked means re-bake, probes and M2 again.

## Findings ledger

Everything the user points out in a world is a permanent case in
`<project>/Design/worlds/<World>/FINDINGS.jsonl`, written only through
`python .omp/scripts/findings.py --project <p> --world <W> add|list|set|shots|sheet`
(`.omp/scripts/README.md`).

- **Add the case the moment the user reports it**, one case per thing, next to the `steer.py`
  record and before acting: his exact words, his screenshot path, the targets, the class and the
  linked decision id. The camera pose stays `unknown` until someone reproduces his view; whoever
  does records it with `set`.
- **Status:** `open` → `fixed-unverified` (the orchestrator, when a builder reports the fix) →
  `verified` (only a reviewer, with its name and round) → `reopened` (a later round failed it).
- **Every reviewer brief names the ledger.** `shots` emits a WorldCapture shots file for every
  case with a pose and `sheet` builds the user-vs-now pairs. Every review round re-shoots every
  case in its scope, fixed and verified ones included (review-protocol "Findings re-shoot").
- A `reopened` case is a blocker and its row's next task. Cases are never deleted. A world is not
  ready while a case is `open`, `fixed-unverified` or `reopened`, and every report to the user
  lists the cases by id and status.

## Design Lock

The lock is everything the build needs to reproduce the user's taste without asking. It is made
in phase A and approved once at A.4; it is the user's last decision before D.3.

| Item | Stage | Artefact (in `Design/lock/` unless noted) | Made by | Scored by |
|---|---|---|---|---|
| Brief: world kind, event type and function, purpose, archetypes and people each, capacity, reference eye height, cuddling, mood, realism, darkness, the style answers, the interactions list | A.2 | WORLD.md Brief | orchestrator | user confirms |
| Concept | A.3 | style track: the picked text → image concept art; layout track: the picked shell layout (`SHELL_PICK` + `layout/vN.json`) and its plain captures; pitch with strengths and tradeoffs | world-architect (`image-gen` tool text → image; Unity blockout + captures) | style: none, user picks; layout: layout-reviewer ranks the shell layouts /10 → user picks |
| Style sheets: palette; materials (floors per zone, walls, trims and frames, fabrics, metals); lighting and time of day (darkness level, warm/cool, light sources per archetype) | A.3 (style rounds) | `NN_palette.png`, `NN_materials.png`, `NN_lighting.png` | world-architect (`image-edit` tool, lock images as references) | none: user picks |

- The lock images show the world's **general feel**; each area's content target is its picked
  image in WORLD.md "Area references" (made before that area is built).
- The shells are locked as the `SHELL_PICK` blockout and its JSON, never taken from an image.
- The zoning plan and greybox that follow and the furniture placed in C.1 are agent decisions
  recorded in WORLD.md and the plan JSON, not lock items; under "Every step" the user reviews plan
  and greybox at the B checkpoint.

**Images are content and feel references, not blueprints.** AI images don't translate into 3D
(perspective, scale and layout are unreliable), so concept art never sets exact positions,
proportions or layout; those are judged against `SHELL_PICK`, the approved greybox and
spatial-design. It **does** bind **what is there** (structure and object types, silhouettes, each
area's signature pieces) as well as mood, palette, materials, lighting character and density. An
area whose picked image shows tanks, cranes or furnaces must have them; generic filler in their
place is a blocker ("Area references"; review-protocol "Images are content and feel references").

**Every visible element traces to a picked image, the exterior included.**

- Before a pass adds a generated element (roof towers, skyline, outbuildings, surroundings), its
  brief names the picked image and the part of it that shows that element.
- An element with no picked image behind it waits for reference art and a user pick before it is
  built. Its look never comes from a text description alone, and never reuses an interior kit such
  as hall window bays.
- Every user pick and every "I like this" is recorded on the spot with `steer.py pick` (the image
  is copied to `Design/picks/`) and listed in `WORLD.md` "Area references" with that path.
- When the user rejects a look, record it with `pick --reject`, then reread the recorded picks and
  show what they contain; new art comes from those picks, never from a fresh text prompt.
- Each C.1 pass ends with an exterior silhouette capture next to the site picks, which the
  reviewer judges.

**Rounds.** The concept (A.3) is decided in rounds on two separate tracks, then the style rounds.
Running the rounds with the user: intake.md "Concept rounds". Making the images and blockouts:
world-architect "Deliverables per stage".

- **Style track = text → image only.** `image-gen` concept art from the brief and tagged
  references, showing the **lived-in, furnished world, never empty spaces**. Refining changes the
  prompt text; a picked image is never passed as input. No reviewer: the user picks.
- **Layout track = 3D shell blockouts, plain captures only.** 2–3 divergent shell layouts (massing
  only, roots `SHELL_A`, `SHELL_B`, …) shown from fixed shots; **no image-model paint-overs at
  all**. layout-reviewer ranks them; the user's pick is the acceptance and becomes `SHELL_PICK` +
  `layout/vN.json`, the locked shell geometry.
- **A text image never defines geometry**: if the user wants a layout like a text image,
  world-architect builds a matching blockout and shows its captures.
- **Style rounds** then generate palette, materials and lighting sheets text → image, conditioned
  on the tagged references and **every lock image already approved**, each with a one-line caption
  of what it fixes (in the prompt notes and in chat).
- The user is shown images only; pitches are summarised in chat.
- The user picks, picks with changes (the next round changes only what their feedback names), or
  rejects all (the next round starts from their words). Rounds continue until the user has picked
  **and approved** the set. With no image generator on the host, show a captioned reference
  collage per theme and say so.

**Refining the pick.** A.3 has no reviewer sign-off and no detail sweeps: layout-reviewer ranks,
the user's pick accepts. After the pick, change only what the user asks for, rebuild and recapture.
Headroom, stairs, railings, rope clearances, sightline/occlusion and view-stop checks belong to
B.1/B.2; carry the ranking's findings there.

**Saving.** Copy each approved image to `Design/lock/NN_<item>.png` and add a `lock.json` entry
`{file, item, tags, caption, feel, free, approved, user_words}`: `tags` uses the References tag
list; `caption` says what the user approved in one line; `feel` lists the mood, palette,
materials, lighting character and density the build must carry; `free` lists what the image shows
but does not bind (positions, proportions, layout, scale, structure). Add the same row to
WORLD.md's Design Lock table.

**Precedence.** For style (colour, material, light, mood, density) the lock outranks the
references, which outrank spatial-design's defaults. For geometry and dimensions `SHELL_PICK`, the
approved greybox (plan JSON) and spatial-design's numbers and collision minimums rule; furniture
placement follows spatial-design and "Seating and layout rules (C.1)" inside the greybox's
furniture zones. No image ever does.

**A.4 Design Lock.** Show one lock sheet: the brief summary (with the interactions list), the
picked shell layout with its concept art, the style images with their `feel` lines, and the
involvement preset. The user approves it once; record the date and their words in Decisions. From
then on a lock item changes only when the user reopens it; log the reopen and redo the affected
stages.

## Area references

Per-area concept images and the user's picks and words about an area's content are requirements,
not history.

- Keep them in one WORLD.md table, "Area references (binding per-area targets)": one row per area
  with its target image(s), the pick, the signature pieces and the user's exact words, updated the
  moment the user picks or comments.
- Every area pass brief (B.2, C.1, D.1) copies its row.
- Before asking the user about an area's content, read that row and `DECISIONS.md`; if the answer
  is there, don't ask. The user never has to repeat something already said or shown.

**Same style, not a copy.** The build is not a replica of the picture: layout, exact proportions
and composition follow the plan and greybox. But it must clearly belong to the same picture: the
same kinds of structures and signature pieces, silhouettes, materials, density, wear and
overgrowth. A build that shares only the palette fails review.

**Always build from concept art, never from memory.** Nothing (structure, set piece, area
dressing) is built until it has a picked concept image:

1. Blockout of the piece or area in a scratch area; captures from several angles (eye level close
   and far, ¾, top, a detail).
2. Concept art over the captures with the `image-edit` tool: the capture gives composition and
   scale, the area's target or picked image is the **primary style reference** and the prompt asks
   for a full repaint in its style and density (a literal paint-over of greybox colours is a failed
   image). **Several images per view**: 3–4 variants for hero views, at least 2 for the rest.
3. One subfolder per area under a new `Design/concepts/genNN-*/`, named code + programme
   (`B2_waterworks/`, `L3_production/`), files prefixed the same
   (`B2_waterworks_pump_house_eye_close_A.png`); never bare codes like `L1/`.
4. **Pick the best:** the user picks when he wants to (pick page with filenames under every image,
   light background, embedded images). Otherwise, or for areas he leaves open, `dressing-reviewer`
   runs a CONCEPT PICK: ranks the variants per view against the lock and the area's existing
   references, scores each /10 and names the pick and why. The user can overrule any pick later.
5. The pick goes in the Area references row and steers the style of the build; the builder opens it
   while building and the brief names it. A text description or a remembered look is never enough.

## Lock gaps

A decision during B–D is a lock gap when it is genuinely stylistic (the user would have an
opinion) and neither the lock, the brief, spatial-design nor a reviewer criterion settles it: the
colour of window frames nobody discussed, a secondary piece the schedule doesn't cover.

- Don't stop: **dressing-reviewer decides it provisionally against the boards**.
- Log it in WORLD.md Lock gaps (and as a `lock_gap` event in trials) and list it in the D.3
  ready-to-upload report.
- At D.4 every lock gap becomes a question in [intake.md](references/intake.md) "Lock-gap
  questions" or a new lock item, so the next information gathering asks it.
- Technical choices (bake settings, LODs, collider shapes) are never lock gaps.

## Build-out: the main build loop

C.1 turns the approved greybox, a bare shell with rough furniture zones, into the finished,
furnished world, **one area per pass**, until every area is ready for lighting. It is where most of
the world gets built, and it runs the "Plan → Build → Review loop".

**Work items.** Each pass picks whatever its area still needs from three items:

- **Shell finish**: real walls, floors, roofs, windows, doors, trims and materials (the materials
  board's feel, UV2, real-world texel scale) replacing the greybox geometry.
- **Furniture, placed in 3D**: the pass plan names the area's furniture program (the seat groups,
  beds, tables and storage its archetype and people need, inside the B.2 furniture zones) and the
  room's dressing rule; the builder sources real models and places them directly in the room,
  composed per spatial-design §5.1–§5.3 and "Seating and layout rules (C.1)".
  dressing-reviewer judges the placement in 3D from eye height. There is no planned furniture
  position to match.
- **Dressing**: secondary pieces and decor by the room's dressing rule (density, style, examples).

**Assets on demand.** There is no separate asset stage; each pass sources what it needs, at the
size the pass plan gives (×k, fitting its furniture zone). This covers structures and machines
too, not only furniture: **code builds boxes only** (`.omp/RULES.md` rule 10).

- **The orchestrator decides each asset's route before dispatching** and writes it in the pass
  plan's prop schedule, column `Route`: `find | model | cloth-sim | generate`. The one test is
  "does it need sculpting?", owned by `.omp/agents/blender-modeler.md` "What you model, and what
  you never model".

  | Route | For | Who |
  |---|---|---|
  | `find` | anything an existing asset fits | asset-finder: the `object`-tagged references, the local library, owned packs, free sources. It searches first for every asset, whatever its fallback route |
  | `model` | no sculpting needed: hard-surface and turned objects, structures, shells | blender-modeler, as a reusable kit |
  | `cloth-sim` | draped cloth | blender-modeler, by cloth simulation on the real support mesh |
  | `generate` | needs sculpting and nothing was found | `image-to-3d` from the picked concept sheets (spend approved by the user per batch), cleaned in Blender |

- A modeller handed a `generate` item reports a routing error; fix the route, never the rule.
- Where the asset came from goes in the prop schedule's `Source` column.
- Every delivered model goes through the model gate before the builder gets it ("Model gate").
- **Briefing a modeller.** Point it at `WORLD.md` (Pitch, Brief rows for the asset, references) and
  state that greybox shapes and zones are rough massing only, never the model's shape.
- **Place every gate-passed model in its room** right away so the user can look; revisions export
  to the same paths, pass the model gate again and are swapped in place.

**Record what was placed.** At the end of every pass the builder exports the area's big pieces
**from the scene** into the plan JSON `furniture` list and completes the WORLD.md prop schedule
rows from it (id, type, size, `lieDown`, `solid`, source). Sizes, positions and sources follow the
scene; they are never written ahead of placement.

**Gate per pass:** every model placed has its asset-reviewer SHIP IT → z-fight scan clean and
PropGate output for the touched roots → dressing-reviewer SHIP IT on the area as placed, against
spatial-design, the seating and layout rules, the boards' feel and the area's picked image (content
match), with board match as a separate criterion and separate style and build scores. Track each
area's passes, scores and verdicts in WORLD.md's Build-out area tracker. C.1 ends when every area
has SHIP IT with nothing left on its plan.

### Seating and layout rules (C.1)

World-builder builds to these and dressing-reviewer checks every one; door zones and spacing are
measured from the scene, never estimated from shots. Numbers are scene metres.

- **Replace, never add beside.** New furniture (lie-on seating, a new group) replaces the existing
  layout of that spot as one composed group, keeping its composition (the U, L or facing pair);
  it is never dropped beside or between existing pieces. The replaced pieces are archived as a group.
- **Nothing stands alone in open floor.** Every piece faces something (a view, a table, a fire or
  other seats) and sits on a rug or against a wall or rail.
- **Door zones stay clear**, checked programmatically per door: a box ≥ 1.2 m deep into the room ×
  (door width + 0.3 m each side) holds no furniture in the body-height band, and a ≥ 0.9 m clear
  route leads on from it into the room.
- **Group spacing.** Sofa ends never touch: ≥ 0.35 m apart or a side table between them. Seat
  fronts sit ≈ 0.45–0.55 m from the coffee table.
- **Archiving clears what sat on it.** Decor that stood on an archived piece is moved to a new
  surface or archived with it: no books left lying on beds or seats.
- **Archived pieces leave no LOD ghosts.** When an archived piece was part of a perf merge or an
  LOD group, rebuild those LOD chains and verify no LOD copy renders outside an active LODGroup
  (every enabled renderer of a LOD copy is referenced by an active LODGroup).

## Progress log

Every world keeps a visual, append-only progress log for the user: mostly pictures, one or two
sentences each.

- The orchestrator adds an entry after every stage result, review verdict and user decision that
  changed what the world looks like, with 2–5 of that step's captures:
  `python .omp/scripts/progress_log.py add <project> --stage "C.1" --title "..." --text "..." --img <path> "<caption>" ...`.
- Entries go to `<project>/Design/progress/entries.json`; the page `Design/progress/index.html`
  (light background, newest at the bottom) is rebuilt on every add. Give the user the page path
  when you add to it.
- Never edit or delete old entries; a correction is a new entry.
- Every entry that followed a user steer carries the user's exact words (`--steer "..."`,
  repeatable), so the log shows how the user steered the build, not only what was built.
- When the user plans a write-up (blog post, showcase), also keep
  `<project>/Design/blog/blog_notes.md` (one append-only line per thing worth showing: date, what,
  why, paths) and a draft in `Design/blog/blog_draft.md`.

## Navigation empties

Every world scene has editor-only navigation empties so the user can select one and press F to
jump the Scene view there:

- **One root empty per floor** (main floors, roof decks, walkable crowns), named
  `NAV <floor> — <title> (y <elevation>)`, at the floor's area-weighted centre, 1.3 m above the slab
  (reference eye height). Ordered top floor first at sibling index 0…n, above every other root.
- **One root empty per notable outdoor place** (spawn, plazas, landmarks, islands, far
  destinations), named `NAV Site — <place>`, right after the floor empties.
- **One child empty per notable room** under its floor's empty, named `NAV <floor> · <room>`: the
  floor's hub, stores, offices, head rooms, anything players will look for. The teleport menu's
  destinations are the minimum set.
- All are plain empties tagged `EditorOnly`, so they are stripped from the build. No components,
  never start with `__` (the capture sweep deletes `__*__`).
- **Who:** world-architect creates the floor and site empties with the A.3 shell pick and keeps
  them in step with the plan in B.1/B.2 (positions from the plan JSON). world-builder adds and
  moves room empties in C.1 as areas are built, and checks them in C.2 against the teleport menu.
  Nobody deletes or reorders them; a moved slab moves its empties.

## Measured reference person

Scale rule: `.omp/AGENTS.md` "Scale". In the pipeline:

- Gather the capacity *and the typical avatar eye height* of the group at A.2. The default
  reference is a **1.3 m eye** (avatar about 1.4 m); full-size groups use 1.6 m. Record it in
  WORLD.md; every reviewer uses it.
- **×k = 0.8, fixed:** shell, stair risers and goings, decor props, pickups, outdoor features
  (trees, shrubs, rocks, landmarks).
- **×1.0:** furniture (seat ≈0.45 m, table ≈0.75 m, beds, sofas, counters, cabinets) and the
  spacing between furniture.
- **Never scaled:** the player-collision minimums (≥2.3 m clear over paths, door 2.1 × 0.81 m,
  stair and path widths; spatial-design §5.9).

## Lessons capture (mandatory)

Whenever the **user** rejects something built and a later fix is **confirmed by the user** to be
better, record it before moving on: what, his words, why it failed, what fixed it, and the script
that produced the fix. Where each kind of lesson goes and what never counts as one: `.omp/AGENTS.md`
"Knowledge, recurring checks and backups" (Lessons capture). When a world finishes, also append to
`.omp/skills/spatial-design/references/case-studies/`.
