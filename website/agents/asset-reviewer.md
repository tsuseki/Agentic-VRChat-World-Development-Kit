# asset-reviewer

![A sheet of renders of a red macaw model: from all sides, beside a blue person figure, close up, and as grey silhouettes on black](img/model-gate-sheet-macaw.jpg)
/// caption
The top of a model sheet for a macaw (Crescent Lagoon). It shows fit views from every side, the model beside a 1.4 m person, and close-ups from 0.5 m. The diagnostic views follow. The reviewer judges from this sheet and the close-ups.
///

The asset-reviewer is the model gate. It judges every model file alone, before it is imported or placed, whoever made or found it.

It works from the file only, with its own measurements and renders made in Blender. It never touches the Unity editor, so it runs while the builder keeps working. Once per session it first proves its measuring tool on a model with known defects. If the tool misses them, it gives no verdicts.

## When it runs

Before every import or placement, at any stage. Again whenever the file changes: a changed file counts as a new, unreviewed file.

## What you get from it

- One report per model with its sheet of renders, a verdict and a score out of 10.
- Every judged model on the world's list of reviewed models, failed ones included.
- A final count: models judged, out of models delivered.

Nothing is imported or placed unless its file, exactly as it is now, has SHIP IT. See [Gates](../tools/gates.md).

## Verdict and score

- Per model: SHIP IT, MINOR FIXES or NEEDS WORK. SHIP IT needs no blocker, no should-fix and a score of 8 or more.
- A file it could not open, measure or render is NEEDS WORK, never skipped.
- No conditional pass. "Fine once textured" or "fine from a distance" is NEEDS WORK, unless the model declares how close players get.
- It never samples. A batch of twenty models gets twenty verdicts.
- A model sent back from the scene with a defect is blocked again, and the report says which check should have caught it.

## What it checks

| # | Criterion | A blocker when |
|---|---|---|
| 1 | Closed mesh | holes, inside-out faces, or faces lit from the wrong side where a player can see them; an opening with no inside behind it |
| 2 | Real object, not a stand-in | a round thing with visible flat sides; something a player holding it would not recognise |
| 3 | Real-world size | any side off by more than 10 % against the declared size; furniture not at real size |
| 4 | Front and up | the front view does not show the face a player should see; mirrored or upside-down text |
| 5 | Pivot and file | the pivot more than 5 cm from where it should be |
| 6 | Joints | something it attaches to has no joint, or the joint end is a bare cut |
| 7 | Textures | a missing texture; too blurry for the closest viewing distance |
| 8 | Budget | more than twice the triangle target for its class, or more than 3 materials |
| 9 | Concept match | a different kind of object than the picked image, a missing signature feature, or a likeness to art you rejected |

A box with buttons painted on is not a radio. A glass with no wall thickness is not a glass.

An object that needs sculpting but arrives modelled is sent back with "find or generate". It never gets another modelling round.

**Numbers locate, renders decide.** It never passes a model on clean numbers alone.

## What it never does

- Never opens the Unity editor.
- Never edits, re-exports, renames or moves a model. Never fixes what it finds.
- Never judges from the deliverer's pictures, numbers or "fixed" notes.
- Never judges placement ([dressing-reviewer](dressing-reviewer.md)), materials in the scene's light ([material-reviewer](material-reviewer.md)) or lighting.

Full instructions: [asset-reviewer on GitHub](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit/blob/main/agents/asset-reviewer.md).
