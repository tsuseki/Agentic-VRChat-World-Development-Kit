# asset-reviewer

![A sheet of renders of a red macaw model: from all sides, beside a blue person figure, close up, and as grey silhouettes on black](img/model-gate-sheet-macaw.jpg)
/// caption
The top of a model sheet for a macaw (Crescent Lagoon). It shows fit views from every side, the model beside a 1.4 m person, and close-ups from 0.5 m. The diagnostic views follow. The reviewer judges from this sheet and the close-ups.
///

The asset-reviewer is the model gate. It judges every distinct model file alone, before it is imported or placed, whoever delivered it.

It works from the file only, with its own headless Blender measurements and renders. It never touches the Unity editor, so it runs beside editor work.

Once per session it runs the measuring tool's self-test, which must print `MODEL_GATE SELFTEST PASS`. On a fail it gives no verdicts.

## When it runs

Before every import or placement, at any stage. Again whenever the file changes: a changed file has a new sha256 hash and no registry row.

## What you give it

The orchestrator passes:

1. the project path and the `WORLD.md` path,
2. the model files, one model per file, each with its `<stem>.model.json` sidecar and textures,
3. per model: what real object it is, how it was made (sourced, generated, modelled, or cloth-simulated, then with the support model file and the fit numbers) with source and licence, its budget class, where it stands (floor, table height, wall, hung, pickup) and the closest a player gets,
4. the picked concept image paths, when one exists,
5. the world name, for the findings ledger,
6. the previous report on a re-review, or the scene evidence when a model is routed back from a scene.

## What it returns

- One report per model: `Design/reviews/assets/<Model>_r<N>.md`, with the sheet and views beside it.
- One registry row per model in `Design/assets_reviewed.tsv`, failed ones included.
- A final table of every model with verdict, score and report path, then `models judged: N of N delivered`.

Nothing is imported or placed unless its file's sha256 has a SHIP IT row. See [gates](../tools/gates.md).

## Exempt rows

Two kinds of file get an exempt row from `asset_gate.py exempt` in place of a verdict row:

| Class | What it is |
|---|---|
| `box` | the finished object is one plain box |
| `face-graphic` | a zero-thickness icon or label sheet |

The reviewer measures the mesh first and puts the numbers in the report. Anything assembled from several boxes, or with thickness, is a model and is judged.

## Verdict and score

- Per model: SHIP IT, MINOR FIXES or NEEDS WORK, with a score out of 10.
- SHIP IT needs no blocker, no should-fix and a score of 8 or more.
- A file it could not open, measure or render is NEEDS WORK, never skipped.
- No conditional pass. "Fine once textured" or "fine at a distance" without a declared `min_view_m` is NEEDS WORK.
- A gap in the brief that hides a criterion caps that model at MINOR FIXES.
- It never samples. A batch of many models gets one verdict per model.
- A model routed back from a scene gets a new round on the same file and a NEEDS WORK row, so the file is blocked again. The report says which criterion should have caught the defect.

## Main criteria

| # | Criterion | A blocker when |
|---|---|---|
| 1 | Closed mesh and normals | any magenta in a reachable diagnostic view; an open edge, inward face or flipped corner normal on a reachable side; an opening with no real inside; coplanar overlapping faces a player can see |
| 2 | Real object, not a stand-in | a round silhouette of radius 1.5 cm or more with under 12 sides; flat-shaded facets on a round thing |
| 3 | Real-world size | any axis off by more than 10 %; furniture with a `size_factor` other than 1.0; a factor that is neither 1.0 nor the world's scale factor |
| 4 | Declared front and up | the front view does not show the face a player should see; mirrored or upside-down text |
| 5 | Pivot and file hygiene | pivot more than 5 cm from where the sidecar says |
| 6 | Joints | something the model attaches to has no joint; a joint empty more than 2 mm off the model's own surface; a joint end that is a bare cut tube or strap |
| 7 | Textures and UVs on the model | a missing or WebP texture; median texel density under 128 px/m on a model judged at 0.5 m |
| 8 | Budget | over 2× the class's upper triangle target, or over 50k without LODs; more than 3 materials |
| 9 | Concept match | a different kind of object, a missing signature feature, or a likeness to rejected art |

`normal_flip` in `measure.json` counts triangles whose imported corner normals point against their own face. They light from the wrong side while the winding is fine, so no diagnostic view turns magenta.

A crude stand-in is tested per close-up: would a player holding it name the real object, and see how it is made? A box with buttons painted on is not a radio. A glass with no wall thickness is not a glass.

An object that needs sculpting and arrives modelled is NEEDS WORK with the route "source or generate". It never gets another modelling round.

Segment counts on round silhouettes: radius under 1.5 cm, 8; 1.5 to 5 cm, 16; 5 to 25 cm, 24; above 25 cm, 32. An open rim a player looks into has 24.

**Numbers locate, renders decide.** It never passes a model on clean numbers alone.

## What it never does

- Never opens or queries the Unity editor. Never drives an interactive Blender window.
- Never edits, re-exports, renames or moves a model, texture or sidecar. Never fixes what it finds.
- Never judges from the deliverer's sheet, numbers or "fixed" notes.
- Never writes a registry row for a file it did not measure and look at in this round.
- Never judges placement and colliders ([dressing-reviewer](dressing-reviewer.md)), materials in the scene's light ([material-reviewer](material-reviewer.md)) or lighting.

Source: `agents/asset-reviewer.md`.
