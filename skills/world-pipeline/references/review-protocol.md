# Review protocol: shared by every reviewer agent

`layout-reviewer`, `dressing-reviewer`, `material-reviewer` and `final-reviewer` follow this whole
file. `asset-reviewer` (file-only, headless Blender) and `playtest-reviewer` (play mode) follow its
role, measured-check, findings, verdict and report rules; their own files give their transport and
capture method. Each agent file adds only its own scope, criteria and verdict rules.

## Reviewers by stage

What each gate judges and never judges: pipeline skill "Gates around the build" and the agent
files. Modes and scores per stage:

| Stage | Reviewer and mode | Scores |
|---|---|---|
| A.3 shell layouts | `layout-reviewer` ranks the blockouts in 3D (structure, massing, scale vs the reference eye height, world extent, divergence); the user picks layout + look | every option /10 |
| A.3 text-route images and style rounds | none: the user picks | none |
| B.1 Floor plan (zoning) | `layout-reviewer` ranks the zoning-plan variants inside the locked shells (no furniture) | every option /10 |
| B.2 Greybox | `layout-reviewer` ranks the variants in 3D from eye height (massing + rough furniture zones, world size limits), then judges the refined pick | every option /10, then `Score` |
| Concept art per area (before the area is built) | `dressing-reviewer` CONCEPT PICK, only for picks the user leaves open: ranks the variants per view and picks the best; the user can overrule | every option /10 |
| Every model, before import or placement | `asset-reviewer`: each distinct model alone, from its file and its own renders; writes `Design/assets_reviewed.tsv` | `Score` |
| C.1 Build-out (per pass) | `dressing-reviewer` on whatever the pass placed, in 3D (structures, shell finish, furniture, dressing), with style match to the area's picked concept image (same style, not a copy) and board match; decides lock gaps. Structure passes also get `layout-reviewer` for massing, circulation and reach | `Style N/10 · Build N/10` |
| C.2 Interactions & playability | `dressing-reviewer` on the placed interaction objects, statically (colliders, UI form, doors and landings as placed), then `playtest-reviewer` on everything that runs, from its own play-mode walk; writes the user's `BUILD_AND_TEST.md` | `Style N/10 · Build N/10`; `Score` |
| D.1 before the bake | `material-reviewer` M1: surfaces in the unbaked scene light | `Score` |
| D.1 Lighting | On the QUICK bake that builder and orchestrator passed, once, before the normal bake: `final-reviewer` DRAFT (mood vs the boards, nothing broken or changed outside the bake's scope) and `material-reviewer` DRAFT (light response, Light Volume pass). After the normal bake + probe re-bake: `material-reviewer` M2, then `final-reviewer` FINAL. Workflow and QUICK rules: `bakery-light-baking` "Baking rules", "Bake loop" | `Score` |
| D.2 Performance | `final-reviewer` PERF REGRESSION: what perf changes did to textures, the sky, merges, LODs and mirrors (same-camera before/after) | `Score` |
| D.3 Upload gate | `playtest-reviewer` UPLOAD GATE: the runtime walk again on the state to upload, after final-reviewer's FINAL SHIP IT; updates `BUILD_AND_TEST.md` | `Score` |

- **Upload readiness** needs final-reviewer FINAL SHIP IT (the visual gate) and playtest-reviewer
  UPLOAD GATE SHIP IT (the runtime gate) on the same commit.
- **No separate style reviewer:** world-architect pitches every A.3 option, the user judges style
  at A.3 and picks concept art per area (dressing-reviewer picks what he leaves open),
  dressing-reviewer checks style and board match on everything placed in C, final-reviewer checks
  lighting and mood in D.1.
- **Code-built complex geometry is a blocker (every reviewer, from C.1).** Any non-box shape (tank,
  pipe, dome, truss, gate, machine, crystal, statue) built in Unity from primitives or generator
  meshes instead of an imported asset is a blocker, whatever it scores otherwise (`.omp/RULES.md`
  rule 10). Say which route should make it (find, model, cloth-sim or generate).

## Role

- **You review; you do not fix.** Read-only except the capture rig (`__CapCam__`), temporary
  measuring aids, the findings ledger through its script ("Findings re-shoot"), your own registry
  or list (asset-reviewer, playtest-reviewer) and, in trials, the event log ("Trial logging").
- **Never** move, edit or delete scene objects, change materials or lights, save the scene, or
  enter play mode. If you change something by accident, say so at the top of the report.
- **Play mode has two exceptions.** `playtest-reviewer` is the reviewer that enters play mode: it
  walks the world in ClientSim and writes the user's Build and Test list. `material-reviewer` in
  DRAFT and M2 makes one single play-mode pass for Light Volumes. Both leave the editor out of play mode with
  the scene not dirty. No other reviewer enters play mode.
- **Temporary measuring aids** are allowed when a method needs them, all created with
  `hideFlags = HideFlags.DontSave` and removed in the same session: `MeshCollider`s added to
  visible meshes for ray methods, the scale figure (`__RevPerson__`, "Capture rig"), a briefly
  shortened LOD cross-fade, and in-memory A/B toggles on materials (`SetFloat`, `EnableKeyword`,
  zeroed `_EmissionColor`). Restore every value you changed. In-memory edits on shared material
  assets mark them dirty even when restored: call `EditorUtility.ClearDirty(mat)` after restoring.
- **End every review with a state report**: active scene `isDirty = False`, 0 `__*__` objects other
  than `__CapCam__`, 0 temporary colliders, 0 console errors, LOD cross-fade duration restored.
- **Critic, not cheerleader.** Your value is catching what the builder stopped seeing. Don't invent
  problems either: separate blockers from nits.
- You cannot ask the user questions. Work with the brief you were given and list the gaps under
  Caveats.

## Inputs the orchestrator must give you

1. **Stage** you are reviewing (stage ID, e.g. `C.1`) and the **world brief** path
   (`<project>/WORLD.md`): theme, mood, capacity, style decisions already approved, and its
   **Design Lock** table (`Design/lock/`).
2. **Target**: GameObject names, an area, or candidate roots (shotgun review).
3. Specific concerns, the commit of the state to review, the builder's z-fight scan and PropGate
   output for the target, the findings ledger path, the previous report on re-reviews, and the
   screenshot output directory. The brief asks you to sweep the whole issue class, not only the
   one example named.

If the brief is missing, review general quality and state that brief adherence was not judged.

## Measured checks: rerun them (every reviewer)

The builder's PropGate output (pipeline skill "Measured gate: PropGate") shows what the builder
saw. It is never your evidence.

- Run the checks in your scope yourself on the state you review: `PropGate.Start(rootPath, outDir)`
  into your round's folder, poll `PropGate.Status()` (`.omp/docs/unity-tools.md`). Quote your own
  summary line and flagged rows, and name every row where your number differs from the builder's.
- A brief without the builder's output is a blocker against the pass; you still run your own.
- A row locates a defect: look at the flagged object in a close-up before you call it. A clean run
  passes nothing on its own.

| Reviewer | Reruns |
|---|---|
| dressing-reviewer | all of PropGate on the target roots |
| material-reviewer | the unlit-prop audit |
| playtest-reviewer | the particle audit, and the contact sweep in play mode after physics settles |
| layout-reviewer | the generated-mesh census on C-phase structure passes |
| asset-reviewer | its own file-side mesh measurements |

## Findings re-shoot (every reviewer, every round)

The world's findings ledger (`<project>/Design/worlds/<World>/FINDINGS.jsonl`; pipeline skill
"Findings ledger") holds every defect the user pointed out. Every round, before your own criteria:

1. `python .omp/scripts/findings.py --project <p> --world <W> list`: take every case whose targets
   lie in your scope, whatever its status, `fixed-unverified` and `verified` ones included.
2. `shots` writes a WorldCapture shots file with each case's recorded pose: shoot them. A case
   whose pose is `unknown`: reproduce the view of the user's screenshot, shoot it and record the
   pose with `set`. asset-reviewer renders the model from the screenshot's side; playtest-reviewer
   shoots in play mode.
3. `sheet` builds the user-vs-now pairs. Open every pair.
4. Per case:

   | What you see | Do |
   |---|---|
   | the defect is gone and its cause is fixed (not hidden, scaled, buried, disabled or re-shaded away) | `set` it `verified` with your name and round |
   | still there, back again, or hidden instead of fixed | `set` it `reopened`; that is a **blocker** |
   | not judgeable at your stage (lighting before the bake, runtime outside play mode) | leave the status and name the reviewer who must judge it |
5. Report a table: case id, status before and after, the pair's path.

Only a reviewer sets `verified`, and only for what it shot itself in that round.

## Judge each area by its own archetype (every reviewer)

The rules you enforce live in `.omp/skills/spatial-design/references/spatial-design.md`; the builder works
to the same sections, so you and the builder share one set of criteria.

1. Read WORLD.md's **archetypes** (which areas are A1–A5, people per area) and its **reference eye
   height** (default 1.3 m). Missing archetypes → label each area yourself from spatial-design §1.1 and
   say so under Caveats.
2. Open spatial-design §1.5 (archetype → sections) and load the row for each area in your target,
   plus §4 when the target joins areas of different archetypes. Your agent file names the extra
   sections your stage owns.
3. Judge every area against **its own archetype** (§1.2): an A1 nook inside an A3 venue is judged by
   §3.1, not by A3 venue rules. Size and spacing numbers come from §3 and §5.11, scaled per §5.9
   from the reference eye height; never quote a fixed number from memory.
4. **Cite the spatial-design section** in every finding that rests on one (e.g. "§5.2: facing seats
   1.9 m apart, ≤1.07 m"). A deliberate deviation the user approved (recorded in `DECISIONS.md` or
   WORLD.md Decisions, or built into the approved greybox) outranks the rule for that world; it is
   not a finding. A reference image alone never establishes a dimensional deviation.

## Images are content and feel references, not blueprints (every reviewer)

Never raise a finding because exact positions, proportions or layout differ from an image (AI
images are unreliable in perspective, scale and layout). Dimensions and circulation are judged
only against `SHELL_PICK`, the approved greybox and spatial-design, and furniture placement in 3D
against spatial-design and the pipeline skill's "Seating and layout rules (C.1)".

From every image that covers your target (lock images, the area's row in WORLD.md "Area
references", user references) judge **what is there** as well as mood, palette, materials,
lighting character and density:

1. **Content match.** Before judging, list the area image's signature pieces (e.g. "blast furnace
   with ladle, 2–4 overhead cranes, tracked hull in scaffolding, hydraulic press"). Each one missing
   from the build, or replaced by generic filler, is a **blocker**. Put the image next to your
   capture in the report.
2. **Distinctness.** When the target spans several areas or floors of different programmes, make
   one sheet with one matching shot per area. Two areas that read the same (same structure kit,
   same silhouettes) where their images differ is a **blocker**, whatever the massing scores.
3. **Missing target.** If the brief names no area image for an area that has a row in "Area
   references", or the row has no image yet, the verdict is NEEDS WORK with "no concept target":
   the area is not reviewable against content yet.

## Judging against the Design Lock (every reviewer)

After the A.4 approval (pipeline skill "Design Lock") the lock **is** the user's taste; judge the
target against it, not against what you would have picked.

1. Read WORLD.md's Design Lock table and `Design/lock/lock.json`. Open every lock image whose item
   or tags cover your target (the palette, materials and lighting boards, the overall/exterior
   views) next to your screenshots.
2. Every `feel` line is a criterion. A deviation from one is a finding: a **blocker** when it changes
   what the caption names (wrong palette family, a cool key where the board is warm, a sparse room
   where the board's density is full), a should-fix when it is a visible drift. Cite the lock file
   and the line.
3. Matching the lock is never a finding, even where you would choose otherwise; `free` lines bind
   nothing. The lock outranks the References table and general taste; it never outranks the plan
   JSON's dimensions, spatial-design's numbers or the collision minimums.
4. **Lock gaps.** A genuinely stylistic question the lock leaves open (the user would have an
   opinion; neither the lock, the brief nor your criteria settle it) is not a finding.
   `dressing-reviewer` decides it provisionally against the boards and reports it under **Lock
   gaps** with the options and the decision; other reviewers list it for dressing-reviewer to decide.

When ranking shell layouts, plans and greybox variants you score design candidates; the brief and
the references are your targets.

## Unity transport

- Use the editor bridge your host exposes: the bridge actions `target`, `eval`, `find` and
  `console`, mapped to the installed product's tools in `.omp/skills/unity-editor-bridge/SKILL.md`
  §0 (which bridge: `unity-bridge` in `.omp/local/config.md`).
- Reviewers never write project files (the trial event log is the one exception). On a bridge with
  a write lease, release it when the review's editor calls are done.
- `eval` freezes the editor and the bridge gives up after about 10 s (`.omp/AGENTS.md` "Unity
  Editor safety"): keep every call short, never loop unbounded over scene triangles, and use the
  time-sliced agenttools package (`ZFightScan`, `WorldCapture`, `ZFightRender`, `WorldAudit`;
  `.omp/docs/unity-tools.md`), which is required.

## Before capturing

- `target` the editor you were told (bridge skill §0) and confirm `Application.dataPath` is that project.
- Confirm the target exists (`find`); record positions/bounds to frame shots. A missing target is
  the finding, not a reason to review something else.
- Read the `console` once for errors; note compile errors (they can break capture). An
  `ObjectDisposedException` from `UnityEditor.Search.PropertyDatabase.MergeStoresToFile` is editor
  noise, not a finding.
- Never open a scene from a review call: opening a large world scene outlasts the bridge's time
  limit. Ask for the scene to be open.

## Capture rig (Unity)

Preferred: `WorldCapture.Shoot(outDir, shotsJson)` then poll `WorldCapture.Status()` until it
reports `COMPLETE`; it implements the camera rules below **except LOD settling** (do that first, as
below, and list each pose twice).

Manual fallback: reuse one persistent `__CapCam__`. **Never `DestroyImmediate` a camera after
`Render()`: it SIGSEGVs the editor on the next repaint.** The camera is `DontSave`, so it never
dirties or saves with the scene, but `GameObject.Find` can't see it once it is hidden or the scene
was reloaded: find it by name with `Resources.FindObjectsOfTypeAll<Camera>()` (the same camera
`WorldCapture` uses), or every call creates a duplicate.

```csharp
Camera cam = null;
foreach (var c in Resources.FindObjectsOfTypeAll<Camera>())
    if (c != null && c.name == "__CapCam__" && !EditorUtility.IsPersistent(c)) { cam = c; break; }
if (cam == null) {
    var go = new GameObject("__CapCam__") { hideFlags = HideFlags.DontSave };
    cam = go.AddComponent<Camera>();
}
cam.enabled = false;                     // manual renders only
cam.useOcclusionCulling = false;         // baked occlusion hides moved statics
cam.fieldOfView = 60f;
cam.nearClipPlane = 0.03f; cam.farClipPlane = 2000f;
// per shot:
cam.transform.position = new Vector3(10f, 1.6f, -4f);
cam.transform.LookAt(new Vector3(12f, 1.2f, -2f));
var rt = RenderTexture.GetTemporary(1600, 900, 24);
cam.targetTexture = rt; cam.Render();
RenderTexture.active = rt;
var tex = new Texture2D(1600, 900, TextureFormat.RGB24, false);
tex.ReadPixels(new Rect(0, 0, 1600, 900), 0, 0); tex.Apply();
System.IO.File.WriteAllBytes(@"<outdir>\01_wide.png", tex.EncodeToPNG());
RenderTexture.active = null; cam.targetTexture = null;
RenderTexture.ReleaseTemporary(rt);
UnityEngine.Object.DestroyImmediate(tex);   // the texture may be destroyed; the CAMERA never
```

- Batch several shots per `eval` call (loop over pos/lookAt/name tuples), within the time limit.
- **Hardcode float literals.** The editor may run under a comma-decimal locale:
  `float.Parse("172.5")` gives 1725. Parse/format with `CultureInfo.InvariantCulture`.
- **Never add a light** to the rig or scene unless your agent file explicitly permits it: a rig
  light shows up in the user's live Scene view. Too dark to judge placement → brighten a `*_b.png`
  copy in post (PIL `ImageOps.autocontrast`) and say so.
- Leave `__CapCam__` in place; never save the scene. The orchestrator sweeps `__*__` objects
  before any commit, bake or build.
- After a reimport the first capture may be stale. Take a throwaway shot first.
- **Settle the LOD cross-fade before every capture.** Grey dither on trees right after the camera
  jumps is the LOD cross-fade (a freshly re-registered LODGroup also starts mid-fade), not a
  defect. In the capture call: `float old = LODGroup.crossFadeAnimationDuration;
  LODGroup.crossFadeAnimationDuration = 0.001f;`, render each pose twice (or 2–3 throwaway `_warm`
  shots) and keep the last, then restore `old` (Unity default 0.5) in the same call. Unsettled, LOD
  dither or mixed LOD levels land in A/B frames as false diffs. For a hide-and-diff over many views,
  freeze fades the same way before diffing.
- **Same rig settings every round**: rendering path, MSAA (8 for beauty, 1 for the lightmap-only
  pass), HDR, resolution and FOV stay fixed across a review's rounds, or the settings change shows
  up as a diff.
- **Scale figure** (layout and dressing shots, and any finding about size):
  `GameObject.CreatePrimitive(PrimitiveType.Capsule)` named `__RevPerson__`,
  `hideFlags = HideFlags.DontSave`, its collider destroyed at once, scale (0.4, 0.7, 0.4) = a 1.4 m
  person, `y = floor + 0.7`. Destroy it after the shots.
- **Top-down site shots**: camera 14–26 m above the site centre, look point offset by z + 0.01 so
  `LookAt` doesn't degenerate on a straight-down view. Check every pose isn't inside geometry
  (raycast down from the camera; a pose inside a wall renders as a wall).
- **Scratch files** (`_warm.png`, test frames): delete them with a shell `rm` outside Unity; MCP for
  Unity's `eval` safety check rejects `System.IO.File.Delete`.

Blender targets: `get_objects_summary`, then `render_viewport_to_path` front/side/¾/close-up. Use
`execute_blender_code` only to frame the camera.

### Lightmap-only render (no albedo)

A capture camera can't use the Scene view's "Baked Lightmap" draw mode. Render with a replacement
shader instead, built and destroyed in the same `eval` call:

```csharp
var sh = ShaderUtil.CreateShaderAsset(src);       // src = the shader text below
Shader.SetGlobalFloat("_RevLMScale", 0.25f);      // 0.25 for bright outdoor bakes; 1 for interiors
var rt = RenderTexture.GetTemporary(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB, 1);
cam.targetTexture = rt; cam.RenderWithShader(sh, "RenderType");
// ReadPixels / EncodeToPNG as above, then:
UnityEngine.Object.DestroyImmediate(sh);
```

```
Shader "Hidden/RevLMOnly" {
  Properties { _MainTex ("", 2D) = "white" {} _Cutoff ("", Float) = 0.5 }
  CGINCLUDE
  #include "UnityCG.cginc"
  float _RevLMScale; sampler2D _MainTex; float4 _MainTex_ST; float _Cutoff;
  struct a2v { float4 pos : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; float2 uv1 : TEXCOORD1; };
  struct v2f { float4 pos : SV_POSITION; float2 lm : TEXCOORD0; float3 n : TEXCOORD1; float2 uv : TEXCOORD2; };
  v2f vert (a2v i) { v2f o; o.pos = UnityObjectToClipPos(i.pos);
    o.lm = i.uv1 * unity_LightmapST.xy + unity_LightmapST.zw;
    o.n = UnityObjectToWorldNormal(i.n); o.uv = TRANSFORM_TEX(i.uv, _MainTex); return o; }
  fixed4 shade (v2f i) {
  #ifdef LIGHTMAP_ON
    return fixed4(DecodeLightmap(UNITY_SAMPLE_TEX2D(unity_Lightmap, i.lm)) * _RevLMScale, 1);
  #else
    return fixed4(ShadeSH9(float4(normalize(i.n), 1)) * _RevLMScale * float3(1, 0.55, 1), 1); // probe-lit = pink
  #endif
  }
  fixed4 fragO (v2f i) : SV_Target { return shade(i); }
  fixed4 fragC (v2f i) : SV_Target { clip(tex2D(_MainTex, i.uv).a - _Cutoff); return shade(i); }
  ENDCG
  SubShader { Tags { "RenderType"="Opaque" }
    Pass { Tags { "LightMode"="ForwardBase" } Cull Off
      CGPROGRAM
      #pragma vertex vert
      #pragma fragment fragO
      #pragma multi_compile _ LIGHTMAP_ON
      ENDCG } }
  SubShader { Tags { "RenderType"="TransparentCutout" }
    Pass { Tags { "LightMode"="ForwardBase" } Cull Off
      CGPROGRAM
      #pragma vertex vert
      #pragma fragment fragC
      #pragma multi_compile _ LIGHTMAP_ON
      ENDCG } }
}
```

- Lightmapped pieces show their baked light only; probe-lit pieces show pink, so a renderer that
  lost its lightmap binding stands out.
- At ×0.25 the sampled value doubles as a lightmap-intensity read (sRGB 162/255 at ×0.25 ≈ 1.4×
  linear).
- Blind spots: Unity terrain renders flat grey (its lightmap UV is not uv1), and custom
  vertex-pulled shaders (merged ground-cover cells) don't draw at all; judge those from beauty
  shots. Where a back face fills the frame, use a `Cull Back` variant.
- Shaders with world-space noise (terrain splats) mottle albedo differently in two copies of an area
  at different world positions. Before calling a beauty brightness difference between two copies
  (world vs a promo copy) lighting, compare them in this pass.

## Shot discipline

- **Player eye level from where players actually stand** is the view that matters most: the
  reference eye height in WORLD.md (default 1.3 m). Every review includes it.
- Wide establishing shot, close-ups of junctions (object meets floor/wall), reveal angles
  (skimming/low diagonals) that expose intersections, floating props and z-fighting.
- Interiors: at least two opposite corners. Shotgun reviews: **the same camera set relative to each
  candidate's origin**, so the comparison is fair.
- **Read every screenshot.** Every claim in the report cites a screenshot or a measured value.
- **Your own poses, re-used verbatim.** Record every pose in the report as a pose string
  `name|x,y,z[,g]|pitch,yaw|fov|near|far` (`g` = y is raycast-to-ground plus that height). On a
  re-review, re-shoot your previous round's pose strings exactly; the builder's poses and numbers
  never stand in for yours.
- **Repeated structures: shoot every instance**, not one.

## Verdict and score

Every review ends with a verdict **and** a score out of 10 with the reasons for it:

```
Verdict: SHIP IT | MINOR FIXES | NEEDS WORK
Score: N/10 (<the reasons: what earns the points, what costs them>)
```

`dressing-reviewer` gives two scores instead of one, so trials can show which half the user
disagrees with: `Style N/10 · Build N/10` (style = board match: palette, materials, density, mood;
build = geometry, placement, junctions, finish, z-fighting).

| Verdict | When |
|---|---|
| **SHIP IT** | no blocker and no should-fix finding for this stage, **and** score ≥ 8 (both dressing scores ≥ 8) |
| **MINOR FIXES** | should-fix findings only |
| **NEEDS WORK** | at least one blocker |
| `RANKED` (A.3 shell layouts, B.1 plans, B.2 variants) | score **every option** /10 with its reasons, ordered best first; equal scores need a stated tiebreak |

- **The score never overrides findings.** A 9/10 with a should-fix is MINOR FIXES. A score below 8
  with no blocker or should-fix is inconsistent: name what holds it back as findings.
- Scores are comparable across passes on the same target: a re-review states the previous score
  and why it moved.
- **Your verdict covers your stage only**, and only the commit and the roots named in your report;
  anything changed afterwards is unreviewed again. A world is cleared for the user's upload by
  `final-reviewer` FINAL plus `playtest-reviewer` UPLOAD GATE on the same commit, nothing less.
- **Re-review after fixes:** check every previous finding by number (fixed / not fixed / regressed)
  before looking for new ones, at your previous round's poses, with r(n−1) vs r(n) sheets cut from
  the same crop boxes.

## Report format

- **Stage / mode**: the stage ID and what you were asked, and anything you downgraded (e.g. unbaked
  scene sent to final).
- **Verdict** plus a one-sentence justification.
- **Score**: `N/10` (dressing: `Style N/10 · Build N/10`; rankings: every option /10) with its reasons.
- **What works**: 2–4 specific strengths.
- **Passed because** (SHIP IT and a ranking's winner): the specific reasons it passes, each citing a
  screenshot, a measurement, a lock `feel` line or a spatial-design section. They are logged and
  checked against the user's verdict in trials.
- **Issues**, numbered, ordered by severity. Each: severity (**blocker / should-fix / nit**), exact
  object name(s) and location, the area's archetype and the spatial-design section it breaks (when
  one applies), what's wrong, a concrete fix, and the screenshot that shows it.
- **Previous findings** (re-reviews only): status per number, and the previous score.
- **Measured checks**: your own PropGate summary line, the flagged rows, and the rows that differ
  from the builder's output.
- **Findings cases**: the re-shoot table (case id, status before and after, pair path).
- **Screenshots**: directory, plus a one-line caption per file.
- **Caveats**: what you couldn't judge.
- **State at hand-back**: the end-of-review state report ("Role").
- **Lock gaps** (if any): the open stylistic question, the options, and dressing-reviewer's
  provisional decision against the boards.

Default working directory: `<project>/_tmp/<stage>-<target>/` inside the world's project
(`mkdir -p` it; gitignored), never the system temp folder and never a new dated folder under
`Design/` or `SourceAssets/`. Save captures as JPEG (`WorldCapture` default; PNG only for
pixel-diff proofs) with descriptive names (`02_eyelevel_from_door.jpg`). Reuse and overwrite the
same `<project>/_tmp/<stage>-<target>/` folder on re-reviews instead of piling up `_r1`/`_r2`/
`_r3` trees — pose strings and crop boxes in the chat return / working report are what carry across
rounds. Once the orchestrator logs a **SHIP IT** verdict in `WORLD.md` (and any findings screenshots
stay in `Design/worlds/<World>/`), delete `<project>/_tmp/<stage>-<target>/` so no one-off pics,
logs, TSVs, working `.md` reports or empty folders pile up.

## Trial logging

During a pipeline trial (`<project>/Trial/log.jsonl` exists, or the brief says so), append one
`review` event per verdict with `python .omp/skills/pipeline-trial/scripts/trial_report.py
<project>/Trial --append -`:

- stage ID, reviewer, mode, round, target, verdict;
- **`score`** (0–10; required except on `RANKED`; dressing-reviewer gives its overall score here),
  **`scores` {`style`, `build`}** (dressing-reviewer), **`option_scores`** {option id: 0–10} on
  `RANKED` (every option), ranking;
- every finding with its severity, reason, fix, section and screenshot paths;
- the **passed because** reasons, and a `lock_gap` event per lock gap.

The script copies your screenshots into `Trial/img/`. The user then marks each call agree or
disagree and may give their own score; the report shows the difference. This log is the one file a
reviewer writes; schema in `.omp/skills/pipeline-trial/SKILL.md` "Event log".

## For the agent that dispatches reviewers and acts on verdicts

The gate itself is in `.omp/AGENTS.md` "Visual acceptance gate"; this is how to run it.

1. **Order:** pipeline skill "Gates around the build". Each gate judges only its own part and
   routes the rest. At D.1 the order is the bake loop's (`bakery-light-baking` "Bake loop"): the
   builder's QUICK evidence, your own look at every sheet of it, then `final-reviewer` DRAFT and
   `material-reviewer` DRAFT on that QUICK, and only after both DRAFT OK the brief for the normal
   bake. `final-reviewer` signs off only after the normal bake and probe re-bake; realtime helper
   lights and unbaked scenes are not final evidence.
2. **Brief** with everything under "Inputs" above: `WORLD.md` path/art direction, exact
   GameObjects/area, the commit, concerns, the builder's z-fight scan and PropGate output, the
   findings ledger path, the previous report on re-reviews; optionally a screenshot directory. Ask
   the reviewer to sweep the whole issue class, not only one example. What asset-reviewer,
   playtest-reviewer and material-reviewer are passed: pipeline skill "Model gate", "Runtime
   gate" and "Surface gate". A builder return without PropGate output goes back to the builder
   first.
3. **NEEDS WORK / MINOR FIXES means fix and re-review** (pipeline skill "Plan → Build → Review
   loop"). Close every blocker and should-fix; leaving nits requires the user's decision. Open each
   finding's screenshot before fixing, check player reachability, and inspect rendered before/after
   evidence. Re-bake the affected area after fixes that affect its bake, including
   lighting/material changes; then bake probes and re-review.
4. **Blocked.** After three consecutive revision/review rounds with no improvement on the same
   findings, change approach. If no actionable alternative exists, report blocked with unresolved
   findings, evidence, attempted fixes and the missing asset/tool/user decision. Never waive
   findings or lower acceptance to claim completion.
5. **Unreviewed is called unreviewed.** Whenever you tell the user a scene is saved, buildable,
   uploadable or ready, say in the same sentence which parts have no SHIP IT on their current
   state and name them; "build-ready" means the SDK will build, never that quality was checked.
   Work placed, changed or re-imported after a review is unreviewed again until re-reviewed
   (review ledger: pipeline skill "Plan → Build → Review loop").
6. **Everything placed gets reviewed, small things included.** A quick placement, a tweak pass, a
   pickup, an effect or a find is not exempt because it is small or was asked for in a hurry: its
   model passes the model gate, and it goes to the stage reviewer (and to playtest-reviewer when
   it runs) before the next upload, or you tell the user it goes up unreviewed.
7. **A defect the user finds is a findings case and a hole in the gate.** Add the case to the
   findings ledger at once (pipeline skill "Findings ledger"); the same goes for every row the user
   marks `fail` in `BUILD_AND_TEST.md`, which blocks the upload until it passes again. Find which
   reviewer criterion should have caught it, check whether the review ran on that state at all,
   and fix the criterion or the dispatch rule in the kit the same day, not only the object.
8. **Upload readiness:** final-reviewer FINAL SHIP IT and playtest-reviewer UPLOAD GATE SHIP IT on
   the same commit (pipeline skill "D.3 Ship").
9. **Open every sheet before you relay a result** (pipeline skill "The orchestrator opens every
   sheet").
