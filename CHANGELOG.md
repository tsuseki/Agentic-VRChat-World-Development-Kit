# Changelog

Semantic versioning, one git tag `vX.Y.Z` per release; the current version is in `VERSION`.

## 0.13.3 — 2026-12-27

- `AGENTS.md` now opens by saying that oh-my-pi is not required and that an agent that doesn't see the
  kit's skills follows the install guide first.

## 0.13.2 — 2026-12-27

- **The install guide says that oh-my-pi is not required.** `.omp` is only the folder's name; the kit
  is wired into Claude Code, Codex, Gemini CLI, Antigravity and others by `install.py`.
- **Fixed: the model gate read tiny closed parts far from the origin as inside-out** (an 8 mm bulb
  4 m out), or missed ones that really were.
- Model sidecars accept `"pivot": "host_pivot"` for a model fitted to another object's own pivot,
  such as a light wrap modelled on a tree.
- Tree generator, all opt-in: uneven frond gaps (`az_jit`), extra trunk rings and first-stem-only
  trunk profiles, thinner side stems, and frond clearance that ignores the frond's own stem.
- Antigravity: the kit's agents use the model you picked (`inherit`) instead of always `pro`.

## 0.13.1 — 2026-12-27

- The documentation site's title, homepage heading, intro and search description now say what the kit
  does ("Build VRChat Worlds with AI") instead of naming it.

## 0.13.0 — 2026-12-27

### Agents

- **Every world agent now opens with a professional role**: two sentences with its trade, its
  specialty and what it cares about (for example "You are a professional 3D game artist who builds
  low-poly props for real-time VR").
- The Opus and Sonnet agents move from 5.5 to 5.6.
- **New agent host: Google Antigravity.** `install.py --host antigravity` writes its skills, agents
  and rules; see `docs/hosts.md`.

### Rules

- **New hard rule 15: no project litter.** Temporary captures, reports and logs go only in
  `<project>/_tmp/<task>/` and are deleted when the check is done. The pre-commit hook
  (`prune_reviews.py`) sweeps what is left after 24 hours and protects ledgers, picks, evidence and
  pictures made for the user.
- **Rule 11: the bake gate looks at free video memory, not at how much is in use.** It keeps 4096 MiB
  free by default (`--min-free-mib`), so idle apps can stay open; it also refuses while VRChat runs
  or when the graphics card cannot be read.

### Trees

- Tree generator, all opt-in: solid succulent leaves, modelled 3D flowers (`tree_flowers.py`), cane
  leaf strips, limbs with their own leaf pad, low limbs with bare tips, clipped-hedge layouts, and
  named thin limbs that far levels keep.
- Far levels: leaf cards are ranked by the crown they cover from the side, a fluted trunk keeps one
  radius all round, and far tube rings no longer fold.
- **Far LODs are checked for floating parts against LOD0 in both directions**, in the tree lessons and
  the reviewer's checklist.

### Fixes, tools and lessons

- New note: a model re-exported over a placed one must keep the original's root axes.
- **Preview pictures from Blender render about seven times faster.** `tool.py blender` now renders and
  denoises Cycles pictures on the graphics card; on a busy processor the denoising alone took 14 of 15
  seconds. It stays on the processor while a bake or VRChat is running.
- Queued Blender runs now start in the order they were asked for; before, a run could wait while later ones went first.
- **Trees are planned for sloped ground.** The tree skill and its review checklist now require every
  ground-rooted stem to run below the pivot by 0.7 x the root flare's radius (at least 0.3 m) in every LOD, checked on
  a 20 and a 35 degree slope.
- **New hard rule 16: never two video players heard at once.** Rule 13, `AGENTS.md` and
  playtest-reviewer accepted 3D falloff or mute; they now require `AudioSource.enabled = false`
  through the new template `VideoAudioZones`.
- **Fixed: the underwater kit broke video player sound.** Its installer put a disabled low-pass
  filter on every AudioSource; on an AVPro speaker that makes the real client ignore distance falloff
  and mute. **The underwater sound muffle is removed altogether**; the look is unchanged. Worlds that
  already have the effect: upgrade steps in `templates/underwater/README.md` ("No sound muffle").
- `VideoAudioGate` (agenttools 0.5.0) blocks the SDK build when a speaker is not covered by a zone
  script or carries an audio filter.
- **Fixed: Bakery's progress window still popped over other apps during the scene export.**
  `EditorQuiet` now stops the window from opening instead of closing it afterwards.
- E2E scenarios `video_isolation.py` and `video_falloff.py` with `proc_audio.py`: record a real test
  client's own sound and prove which video players are heard in each area, the distance fade and the
  sound after switching off and on; harness ops 21-23. `launch()` refuses a taken OSC port.

## 0.12.0 — 2026-12-19

### Docs and repository

- **The documentation site and the README are for people; the repository is for agents.** The
  site carries no commands, script paths or file formats: a person installs VS Code or Orca, signs
  in with a Claude or ChatGPT subscription, gives the agent the repository link and talks to it.
  The Install page lists what the agent installs and the optional services (image generation,
  image to 3D, light baking, asset packs) with where to get them.
- `docs/install.md` (new): the steps for an agent that was given the repository link, with the
  wiring per agent host. `docs/contributing.md` (new): versions, leak check, site build.
  `docs/beginner.md` is gone; its contents are in `docs/tools.md` and `docs/bootstrap.md`.
- README: what the kit is, the documentation link at the top, a plain list of what is inside.

### Rules

- **Rule 11: the normal (final) bake is capped at 30 minutes of wall time.** The Bakery skill's
  normal preset is the cheapest clean one under that cap, with a time estimate.
- **Rule 13: one video player per area, heard only there.**
- Worlds with teleport-island rooms always install the mirror far clip fix; the fix now uses a
  full-byte stencil sentinel and a scrub stage, so avatar stencils are never opened to the sky.
- world-builder: every light is a visible emitter, never a light in the air.
- lightmap-allocation: furniture of any size and static props over 0.5 m are always lightmapped;
  props in dark spots must not read brighter than their surroundings.
- Sky textures stay at full resolution; soft goods rest rule with staged pillow checks.

### Tools and skills

- asset-import: texture spec check at import for every source; the asset gate checks leaf card
  normals.
- lowpoly-tree-generation: ground-plant options (rosettes, stem tips, young ranks, bare limbs).
- unity-editor-bridge: unsticking hung editors, no Frame Debugger window in play mode, the
  ClientSim menu hidden before play-mode captures.
- `gpu_bake_gate.py`: `--mem-limit` for per-project graphics memory limits.
- blender-modeler and world-builder agent model settings updated.

### Knowledge

- New notes on Bakery point-light wash, light-mesh self shadow, bake launcher assembly locks,
  reflection probe leaks, and video speakers that ignore mute in the client.

## 0.11.0 — 2026-12-06

### Rules

- **Rule 13: the spawn sound control is for ever-present sound only.** Global ambience gets its
  own control (off plus quieter). A video player gets its own on/off switch and needs no quieter
  control. The two are separate: the video player switch never turns the ambience off. A world
  with both repeats the ambience control near each video player (same saved setting, same state
  shown). Small local sounds (a running shower or tap, a fireplace, prop effects) get no control
  and follow no setting.
- Same wording in `AGENTS.md` "World sounds", world-builder (C.2 world sounds), playtest-reviewer
  (audio check) and the Build and Test template (row C4).

### Docs

- Docs site pages brought up to 0.10.0 (rule 14, far clip and mirrors, QUICK bake loop and DRAFT
  rounds, island projects, tools), edited for plain writing, with new world captures; the
  Crescent Lagoon page shows the owner's picked shots.

## 0.10.0 — 2026-12-05

- **Mirrors ignore the far clip when viewed off-axis; new template `templates/mirror-far-clip/`.**
  A mirror camera's oblique near plane removes its far plane a few degrees off the mirror normal,
  so personal mirrors and `VRC_MirrorReflection` draw players and objects at any distance, also
  with Show World off. The template (one shader, one editor setup script, readme) adds a
  mirror-only depth sheet at the camera's far distance. Checked in the desktop client and in VR
  in the personal mirror; Android untested.
- clip-planes and world-SDK lessons: a world that hides something by distance installs the
  template and tests mirrors tilted, never head-on. Knowledge note with the measurements, the
  cause, the client-side one-line fix and its limits; routing row in `AGENTS.md`.

## 0.9.1 — 2026-12-05

- clip-planes: three-zone summary of the far-clip rule: show within `far`, keep nothing that
  matters between `far` and 2.6 × far, hide beyond 2.9 × far.

## 0.9.0 — 2026-12-05

### Rules

- **Rule 14: taps and showers work.** Every beer or drinks tap and every shower runs when the
  player clicks its own handle (tight collider, proximity 0.1 m, never from across the room) and
  stops on the next click. world-builder builds it in C.2; playtest-reviewer check 15b.
- **The far clip is a plane, not a sphere** (clip-planes skill). The corner of a view draws
  further than the far clip: 2.0–2.3 × far on common headsets, 2.6 × far on the Valve Steam
  Frame. Whatever only the far clip hides (teleport islands, a tower's cut end) is placed
  2.9 × far away (2.6 × covers 95% of the Steam survey's headsets, plus 10%), and the far clip
  itself is the largest 3D distance an eye can be from its area's geometry + 10 m. VRChat has no spherical cull.
  Per-headset table with Steam shares; world-architect and layout-reviewer rows.

### Baking

- **A QUICK bake is checked completely before the slow bake:** the post-bake chain runs on the
  QUICK result and every kind of surface is looked at (lightmapped shell and furniture,
  Light-Volume-lit props, picture canvases, lamps, glass, plants, the areas left unbaked).
- The GPU bake gate reports busy while VRChat is running.

### Pipeline and agents

- **Island projects:** a teleport island can be built in its own Unity project and merged in
  (pipeline reference, routing row, docs page).
- world-architect: variant labels are unique across rounds; picks are confirmed by root name.
- Review captures: only the latest round of each review keeps its images, pruned on commit;
  `WorldCapture` writes JPEG.

### Tools

- `asset_gate.py exempt --class box|face-graphic --reason …`: registry rows for plain boxes and
  flat graphics the model gate does not judge (asset-reviewer "Exempt rows").
- `model_gate`: counts flipped corner normals. `findings.py list` no longer crashes on history
  rows without a round. `tree_family_build`: opt-in tube ring phase for far levels.
- TunaSync bridge: consent record format and auto-consent; agents enable it themselves.

### Knowledge and docs

- Notes: captures after a bake or reimport read stale editor state; reload lock; per-triangle
  texel density. Tree skill: snowy winter state.
- Docs: pictured example of a texture and a lightmap compressed too much, corrected after a
  reviewer finding.

## 0.8.0 — 2026-11-29

### Review gates

- Six gates instead of three reviewers. New: **asset-reviewer** (every model alone, from its file,
  before it is imported or placed), **playtest-reviewer** (everything that runs, in play mode;
  writes the Build and Test list) and **material-reviewer** (materials, shaders and textures in
  the scene's light, before and after the bake).
- **dressing-reviewer** judges placement only, with close-ups of every distinct prop.
- Builders hand over a prop census, mesh scan and contact sweep; reviewers rerun them.
- **Review ledger** in `WORLD.md`: whatever has no SHIP IT on its current state is named as
  unreviewed in every report; work does not stop while a row is open.
- **Findings ledger**: every user finding is a permanent case, re-shot every review round.
- **Declared joints**: a model lists what it attaches to and the largest allowed gap.
- Done rules: a looked-at close-up of the exact thing; never scale or hide to satisfy a number.

### Pipeline and agents

- Reviewer, builder, modeller, pipeline and rules files rewritten shorter, no rule dropped.
- Pass plans carry a **Route** column per asset (find, model, cloth-sim, generate), decided by
  "does it need sculpting?".

### Tools

- `com.awdk.agenttools` 0.4.0: `PropGate` and its checks (`MeshScan`, `ContactSweep`,
  `OverhangCheck`, `ParticleAudit`, `UnlitPropAudit`, `GeneratedMeshCensus`, `JointCheck`);
  `EditorQuiet` silences importer popups and Bakery's progress window.

### Documentation

- Documentation site at <https://docs.tsuseki.si/>, source in `website/` (pipeline guide, getting
  started incl. a page for people new to AI agents, agents, tools, rules, worlds built with the kit).
- README: current pipeline picture, gate table, one-sentence setup.
- Removed the outdated `docs/pipeline-overview/AWDK-pipeline.pdf`.

### Editor bridge

- The kit no longer names one Unity MCP product. Files use bridge actions (`target`, `eval`,
  `console`, `refresh`, `find`, `delete-asset`, `capture`); skill `unity-editor-bridge` (renamed
  from `unity-mcp-scripting`) maps them to MCP for Unity and TunaSync Unity MCP.
- The bridge is chosen per machine with `unity-bridge` in `local/config.md` (unset = MCP for Unity).
- `install-unity-mcp.py` is now `install-unity-bridge.py` (`--bridge`, TunaSync through vrc-get);
  `unity_mcp.py` takes `--bridge`.

## 0.7.0 — 2026-11-26

### Rules

- **Scale**: furniture stays real-world size; shells, decor and outdoor features stay ×0.8
  (scaled-down furniture felt off).
- **Rule 10**: an object assembled from several boxes is a complex object, never a "box".
- **GPU bake gate**: also busy at ≥ 50 % VRAM in use.
- **Git backups**: images, video and raw captures untracked (template rules + exceptions),
  pre-commit size guard, history pruned only by hand on request.

### Reviewers

- **dressing-reviewer**: measured furniture orientation check on every piece (faces the room, not
  the wall; faces its target; no odd angles); visible back faces need culling off.

### Tools

- Optional trial mesh/texture tools: Building Tools, PyMeshLab, AutoRemesher, xatlas, Material Maker.
- **lowpoly-tree-generation**: opt-in golden-angle limbs, K-K cypress knees, K-C clipped shells,
  crown surface clamp / clamp_m / inner cards and edges, levels floor, sink, end_yaw, inner
  up/slide/fit_m; off = identical builds.

## 0.6.0 — 2026-11-20

### Lighting

- **Lightmap or Light Volume rule** (lightmap-allocation SKILL §1): volumes win on look, not memory;
  move a small (≤ ~0.5 m), complex-UV2 static object to a Light Volume when its UV2 is botched at
  its baked density (< 16 texels per chart, ≥ half its charts under 4 texels); never move
  self-shadowing objects (slats, shelves, tree crowns), soft goods, furniture bodies or books;
  0.25–0.5 m voxels suffice. From a 16-object lab bake (new note, checklist line).

## 0.5.0 — 2026-11-19

### Lighting

- **Lightmap vs Light Volume is decided by a test** (look and VRAM) per complex object; a bad UV2
  can still win on volumes. Measured case: low-poly trees with a clean UV2 stayed lightmapped
  (8.1 MB lightmap vs +17.7 MB volume, worse trunks); trunks and thin parts lose shading on any
  volume (lightmap-allocation lessons, new note).
- **Light Volume atlas packing**: read the generated atlas size, not box voxels; the greedy packer
  leaves 30–45 % empty and swings ~±1 MB between similar layouts (new note).
- **End-of-world lightmap pass**: drop lightmaps with 0 renderers and repack big atlases tightly at
  the same texel density (new note); isolate experiment bakes from other lightmaps (Bakery lessons).

### Since 0.4.0

- E2E multi-client test scaffold (harness, build hook, driver, mirror scenarios, skill) and knowledge
  notes on the personal-mirror Player-layer sky wall, island fly-in guard and tiny-player detection.
- WorldUploader: agent batch world upload with a one-time ownership agreement; the upload request is
  the confirmation.
- lowpoly-tree-generation: crown mound, bark `--albedo-cap`, `bloom_atlas.py`, opt-in "dome"
  crown-normal proxy for ground mounds.
- Android skill gotchas: static batching before strip callbacks, per-platform defines, platform-switch
  MCP dropouts, re-switch before Android upload.
- fumo-plushie: `tripo_studio.py` dismisses promo modals and forces FBX export.

## 0.4.0 — 2026-11-13

### Rules

- **World sounds** (RULES 13): every world gets an idle playlist (video player) or matching looping
  ambience, with an off/quieter control at spawn saved with Persistence; loops must be seamless
  (crossfaded, zero-crossing cut, wrap proof).
- **Player options persist** with VRChat PlayerData; PlayerData setter signature fixed in the
  UdonSharp docs and template.
- **Shells always modelled in Blender** as merged, welded meshes, never Unity blocks (rule 10,
  blender-modeler shell section).
- **Bake GPU gate**: one bake on the machine at a time (`scripts/gpu_bake_gate.py`).
- perf-optimizer: the part-off table at the worst view is the mandatory first deliverable;
  CPU drill threshold and regression bisect procedure.

### Underwater effect kit (new)

`templates/underwater/` with installer and docs, a C.2 default for every enterable water body:
surface ripples and splash rings from all players, refraction, caustics with distance fade, far dome,
current-volume underside, seas with adaptive grids, proof jobs (sweep, dive, jump, splash, Udon);
per-eye UV fix for single-pass stereo.

### Trees, materials, tools

- `tree_family_build`: crown `hang_side`, `unstack` (card roll pass, far levels replay LOD1 rolls,
  `view=` pass), `stem_cover` for hanging conifers, buttress tip/dive keys.
- materials-shaders: window glass recipe and `AWDK/WindowGlass` shader.
- Default `openai` image model: GPT Image 2.6 Sunburst.
- Knowledge: BC6H block-straddle lightmap blobs, scoped Bakery group bakes darkening volumes,
  async shader compilation baking cyan into Bakery albedo.

### README

- The pipeline diagram is now an image (`docs/images/pipeline.png`): four phases with their steps and
  the plan → build → review loop every step runs until the reviewer says SHIP IT.

## 0.3.0 — 2026-11-05

### User decisions and picked art (new)

Agents forgot picked concept art and earlier user decisions; in one world a skill default
(pickups with gravity) silently undid the user's "fumos should not be affected by gravity".

- **Decision database per project** (`<project>/STEER.jsonl`, written only through
  `scripts/steer.py`): every user decision, pick and rejection in the user's exact words, with a
  timestamp and labels. Labels: `affects` (world part, from `steer_parts.txt`), `aspect` (size,
  layout, design, style, materials, lighting, behaviour, audio, script, performance, process; new
  `templates/steer_aspects.txt`), `targets` (objects, scripts, scene paths, globs) and `aliases`.
  The newest record on a topic, by timestamp, holds; backfilled old records never override newer ones.
- **Picked art is kept:** `steer.py pick` copies liked images to `<project>/Design/picks/`,
  `pick --reject` to `Design/picks/rejected/`. Only an explicit like is a pick, only an explicit
  dislike a rejection; uncommented art is no signal.
- **Generated digest** `DECISIONS.md` (+ `DECISIONS.json`, `STEER.md`): picked and rejected art with
  absolute paths, the design lock, decisions in force by part.
- **Soft search:** `steer.py find --like "<free text>"` ranks by stemmed words (BM25), meaning (optional
  local embeddings, `pip install fastembed`) and alias/target hits (`scripts/steer_rank.py`). New
  commands `tag` (labels and aliases on existing records) and `serve` (ranking server).
- **Hard rule 12:** decisions beat workspace defaults, skill defaults and briefs. The orchestrator
  holds them, records new ones on the spot and feeds the relevant ones into every subagent brief
  under "## User decisions (binding)". New `AGENTS.md` section "User decisions and picked art".
- **`world-decisions` omp extension** (`extensions/world-decisions/`, main session only): injects the
  relevant decisions when a project comes up, appends ranked decisions to each `task` brief, and
  reminds the orchestrator when a tool call names a decision's target or alias.
- All nine agents take their decisions from the brief; for reviewers, a contradiction is a blocker.
  Pipeline skill, review protocol, WORLD template and `bootstrap.md` / `hosts.md` updated; the
  fumo skill's gravity-on pickup is now only a default under the project's decision.
  `unity-world.gitignore` ignores the embedding cache `STEER.emb.npz`.

### Rules

- **Hard rule 10: code builds boxes only.** Every other shape comes from asset-finder, then
  blender-modeler, then Tripo; a faceted lathe, tube or lattice built in Unity is a review blocker.
- **Hard rule 11: test bakes are QUICK and capped at 10 minutes.** Re-bakes are allowed; only the
  final bake the user asks for may be slow. Cancel procedure in the Bakery skill; mesh-light count is
  the quick-bake lever.
- **Reachability:** everything that looks walkable is reachable, with ≥ 2 connections per level pair,
  proven by a flood-fill check.
- Traceability (every visible element traces to a picked image), interior illumination coverage, and
  the far-ring skybox as a one-off render source.

### Skills and agents

- blender-modeler: soft goods (pillows, cloth, bedding) are out of scope; face-orientation check per
  connected part before export.
- unity-mcp-scripting: never render through `PreviewRenderUtility` (fatal LightmapSettings modal).
- Light Volumes lessons: crop volumes to rooms, Shadows lift 0, island bits in LV Manager bitmasks.
- lowpoly-tree-generation: composed single-leaf atlas for plate-like leaves, hanging/ledge recipe,
  opt-in bark fixes in `tree_family_build` (collar, stride, blunt, relax).

## 0.2.1 — 2026-11-03

- The 0.2.0 notes below now cover every change since 0.1.0, not only the last push.

## 0.2.0 — 2026-11-03

First versioned release. It covers everything since the initial public release (tagged `v0.1.0`,
2026-10-16).

### Kit structure and generation tools

- The kit is named **Agentic VRChat World Development Kit (AWDK)**.
- **Knowledge notes are compiled into skills.** Each skill has a lessons checklist (one line per
  note, no links). Sources live only in `SOURCES.md` and `CREDITS.md`, and `check_kit.py` enforces
  both. A knowledge audit merged duplicate notes and fixed about 25 stale or contradicting ones.
- **Generation tools have fixed names** (`image-gen`, `image-edit`, `image-to-3d`, `blender`),
  all called through `scripts/tool.py`. Each user chooses the backends: paid services first, free
  local ones as fallbacks.
  - ComfyUI backend: starts automatically, takes numbered reference inputs, and ships Qwen-Image
    text-to-image and edit workflows. A TRELLIS.2 wrapper is included too.
  - `tool.py blender` has a machine-wide limit on parallel Blender processes (default 2) and on
    threads, and runs Blender at below-normal priority.
- New docs: a beginner guide, project creation by the agent with ALCOM registration, a package
  update routine, and a recipe for the modal dialogs on a project's first open.
- Knowledge was extracted from long-running agent transcripts: 38 new notes, plus script
  templates (GroundCells, LightmappedProbes, perf_tour, bundle_size, marker_profile).

### Scale and pipeline

- **One scale for every world:** the reference person is 1.4 m tall (eye height 1.3 m), and
  everything new is ×0.8 of real-world size (furniture, props, pickups, outdoor features, trees).
  Collision minimums never shrink. Hard rule 8.
- **Pipeline stages redrawn:** B.1 is zoning only, and B.2 is massing plus rough furniture zones.
  In C.1, furniture is placed in 3D and recorded from the scene.
  - Hard rule 9: once the user confirms a 3D blockout, no more 2D plan rounds.
  - New seating and layout rules.
- **New world defaults (hard rule 2):**
  - No barrier colliders: no invisible walls, shore or sea gates, and nothing on fences or
    railings.
  - A fitted capsule collider on every tree trunk.
  - Every building can be entered from the path that leads to it.
  - Jumping is on in every world (`SetJumpImpulse(3)`), using the shipped
    `PlayerMovementSettings` template. A new `NO_JUMPING` check in WorldAudit catches worlds
    without it.
- **Paths never end in nothing.** This is a builder step, and the reviewer raises a should-fix
  when a path does.
- **NAV empties** for each floor, site and room (EditorOnly), so agents can navigate the scene.
- **Progress log:** an append-only visual HTML log per world, with thumbnails embedded as data
  URIs. It records the user's steering quotes and keeps blog notes and drafts.

### Lighting and lightmaps

- **New `lightmap-allocation` skill:**
  - Which renderers are lightmapped, lit by Light Volumes, or dynamic.
  - Texel density, Scale In Lightmap and lightmap groups.
  - UV2 quality, with a measured pre-bake UV2 audit (adds a `negSO` column and a `NEG_SO` flag).
  - Post-bake allocation and near-reach checks.
- **VRC Light Volumes are the kit-wide default for everything not lightmapped.** Light probes are
  only a coarse fallback, and nothing static is lit by probes. Small props whose UV2 fails the
  audit may be lit by Light Volumes instead.
- **GLIM is the free lightmapper.** The skill now covers GLIM trial findings (black bounce from
  double-sided GI, skybox-only ambient, dialogs in scripted bakes) and Bakery traps (a stale
  `__ExportTerrain` breaks exports, the registry trap, negative chart rects at cm scale).
- New notes: unbaked Baked lights render as realtime, small flush wall fittings should be
  probe-lit, grass shadow casters print texel smudges.

### Reviewers

- `final-reviewer` was rewritten with DRAFT MOOD, FINAL and PERF REGRESSION modes. New checks:
  - A near-reach bake check on every new lightmapped piece.
  - A pass per object with lightmap-only renders, plus a check of merged pieces against the
    originals.
  - Parts of the same object that are lit differently.
  - A mandatory measured UV2 audit.
- `dressing-reviewer` gained a contact sweep per object, close-ups of fixtures, beds and counters,
  checks of the source config for copied models, material red flags, a measured mid-floor clearance
  check, and a backface check that looks into open objects.

### Performance

- **LODs:** levels are bounded by error, and switch distances are derived from that error. There is
  a billboard LOD3 tool per object, and `blender-optimizer` is limited to LOD0.
- `perf-optimizer` reduces textures selectively and never reduces a visible skybox.
- Ground cover built as a continuous density field: light weighting (open sun gets the densest
  grass), an exclusion map, an A/B test with shadow casting off, and the cost per clump.
- `bundle_size` refreshes the descriptor's DynamicMaterials before measuring (a stale list
  inflated one A/B by 26 MB).

### Trees (`lowpoly-tree-generation`)

- **Fuller crowns:** bigger cards with open, small-leaved sprays, and a full-crown standard checked
  by a fullness metric. Every leaf atlas cell must be an open spray, and `branch_atlas.py`
  SPRAYCHECK enforces it. Texture sheets are approved as PNGs before any build.
- **VR leaf shimmer fix:** A2C, a mip bias applied only far away, and a lower cutoff. The SoftCrown
  shader replaces FoliageCutout. Edge-on cards fade out, and the edge fade uses camera-relative
  positions so it no longer breaks into noise far from the origin. Wind is coherent, and small
  plants tremble sideways.
- **Mesh quality:**
  - Every card is snapped onto the bark mesh.
  - Base cones stay inside the parent tube.
  - Merging never leaves a child's bark floating.
  - Optional root flare with a closed skirt below ground.
  - New checkers: `bark_clash.py` (bark through bark, elbow sockets, socket rims, and a silhouette
    metric for trunks crossing on screen), `bare_limbs.py` and `tree_checks.py`.
- **Lightmaps:** a hand-built Lightmap UV (`lightmap_uv.py`) replaces Smart UV, with a bbox sizing
  model, texel margins and ribbon splitting. A note covers how transparent leaf quads starve the
  bark of lightmap space.
- **Far LODs** (`--lods`): levels set per tree, cards thinned by coverage, rosette fronds resampled.
  No impostors.
- **Many new opt-in builder keys** for new tree types: palms, bamboo, banyan with pillar and aerial
  roots, weeping, pagoda and umbrella crowns, hedges (hug and surface skin), vines, sag and wave.
  Each one leaves existing builds identical when off, verified by mesh hash.

### Other skills

- **New `fumo-plushie` skill:** character plush pickups end to end.
  - A studio recipe with grading, a review gate, an AO test, and lineup and close-up scripts.
  - Cycles renders on the GPU.
  - Smart UV with `transfer_bake.py`.
  - Plushies go on shelves, never on seats or beds.
- `image-to-3d-props`: Smart UV on every generated prop.
- `blender-modeler`: a self-check loop against the reference and an order for adding detail.
- `vrchat-world-thumbnail`: `title_render` with subtitle, credit and crop options, glow controls,
  and nature-theme fonts.
- `materials-shaders`: UV tiling set at the scale reference.
- Credits: unity-stylized-water (BSD-3), adapted as a tropical water shader.

### Concept art now binds what is in each area, not only its feel

Before, images set only mood, palette, materials, lighting and density. A structure pass could
ignore the per-area concept art and build every area from the same generic block kit, so
every floor came out the same. Now:

- **Images are content and feel references, not blueprints.** They decide *what is there*
  (structure and object types, silhouettes, signature pieces) as well as the feel. Exact positions,
  proportions and layout still come from the plan and greybox.
- **New WORLD.md section "Area references (binding per-area targets)"**: one row per area with its
  target image(s), signature pieces, the user's pick and the user's exact words. Every B.2, C.1 and D.1
  brief copies its row. Template updated.
- **Always build from concept art**: each area gets a blockout, captures from several angles,
  concept art over those captures, then a pick, all before the area is built.
- **Several concept variants per view.** The user picks. If the user leaves a pick open,
  `dressing-reviewer` decides it in a new **CONCEPT PICK** mode. The built area matches the image's
  style but is not a copy of it. Area folders get descriptive names.
- **Reviewers check content match and distinctness**: `layout-reviewer` (for structures beyond plain
  massing) and `dressing-reviewer` check that each area contains what its image shows and doesn't
  look like its neighbours.
- `dressing-reviewer` now reviews whatever a C pass placed (inner buildings, machines, set pieces,
  shell finish, furniture, dressing), not only furniture passes.
- `asset-finder` and `blender-modeler` match the picked image's object type and silhouette.
- New knowledge note `concept-art-binds-content-not-just-feel.md` (the failure where every floor
  came out identical) and a matching line in `lessons-verification.md`.

### Spatial design: structures inside halls

- **No outdoor roofs on buildings that stand indoors** (no pitched or gabled roofs, pediments or eaves).
  The top of such a structure is a usable area (terrace, garden, deck, lookout, catwalk), or the
  structure is built into the ceiling.
- In tall halls, tie the big structures to the floor, the ceiling and the walls, and join neighbouring
  structures with bridges.
- No outdoor building types indoors, and nothing that needs open sky.

### Movement between floors

- **Stairs come first:** every floor can be reached on foot, and big worlds get at least 2 walking routes
  between each pair of main floors.
- **VR stair comfort** (spatial-design §5.6): long straight flights, no spiral stairs, no short zigzags.
- **Teleport lifts** have a button per floor. **Ladders are click-to-teleport only**: Interact at one end
  takes you to the other end. Players never climb them.
- New template `templates/udon/TeleportDoor.cs.txt`: one local Interact → `TeleportTo` script shared by
  doors, lifts and ladders (3 m interaction distance, optional sound effect). Its clickable part has a
  trigger collider, which never blocks movement.
- Rules in `world-builder` and the world-pipeline C.2 row.

### Agent models

- `world-architect`, `layout-reviewer`, `dressing-reviewer` and `final-reviewer` run on Opus.
- `perf-optimizer` and `blender-optimizer` run on Sonnet.

### Docs

- `review-protocol.md`, `intake.md`, `PIPELINE-LAYOUT.md` and `pipeline.html` updated to match.
