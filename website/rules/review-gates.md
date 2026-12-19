# Review gates

A gate is a check that work must pass before it counts as done. In this kit a gate is a reviewer:
a separate agent that looks at the work itself and gives a verdict. The agent that built the work
never passes its own gate.

```mermaid
flowchart TD
    P[Plan the pass] --> B[Build, then run the measured checks]
    B --> R[Reviewer looks, reruns the checks, re-shoots the findings cases]
    R --> V{Verdict}
    V -->|MINOR FIXES or NEEDS WORK| F[Findings become the next pass plan]
    F --> P
    V -->|SHIP IT| S[Ledger row: SHIP IT]
    S --> N[Next open row, then the next stage]
    F -.->|Three rounds with no improvement| C[Change approach, or report blocked with the evidence]
```

## The three verdicts

Every review ends with a verdict and a score out of 10, with reasons.

| Verdict | When | What happens next |
|---|---|---|
| **SHIP IT** | No blocker, no should-fix finding, and a score of 8 or higher | The work counts as done for that stage |
| **MINOR FIXES** | Should-fix findings only | The agent fixes them and asks for a re-review |
| **NEEDS WORK** | At least one blocker | The agent fixes them and asks for a re-review |

A finding is one named problem. It has a severity: blocker, should-fix or nit.
Each finding names the object, what is wrong, a concrete fix and the screenshot that shows it.

MINOR FIXES and NEEDS WORK are the agent's next task list. It closes every blocker and should-fix
instead of relaying the report to you. Leaving a nit open needs your decision.

## The score rule

- The score never overrides findings. A 9 out of 10 with a should-fix is still MINOR FIXES.
- A score below 8 with no finding is inconsistent. The reviewer must name what holds it back.
- `dressing-reviewer` gives two scores, Style and Build. Both must be 8 or higher for SHIP IT.
- Early layout options get a ranking instead. Every option is scored out of 10, best first.
- A re-review states the previous score and why it moved.

Shell layouts, style images and style rounds at the concept stage are the exception. You accept
them by picking, and the reviewer only ranks the layouts.

## Who gates what

| Reviewer | Judges | When |
|---|---|---|
| [`layout-reviewer`](../agents/layout-reviewer.md) | Structure: shell blockouts, zoning plans, greybox | Concept and structure stages |
| [`asset-reviewer`](../agents/asset-reviewer.md) | Each model alone, from its file | Before every import or placement |
| [`dressing-reviewer`](../agents/dressing-reviewer.md) | Placement: furniture and props as placed, colliders, style match | Build-out and interactions |
| [`playtest-reviewer`](../agents/playtest-reviewer.md) | Runtime: it walks the world in play mode | After interactions, and before upload (UPLOAD GATE) |
| [`material-reviewer`](../agents/material-reviewer.md) | Surfaces in the scene's own light | M1 before the bake, DRAFT on the passed quick bake, M2 after the normal bake and the reflection probes |
| [`final-reviewer`](../agents/final-reviewer.md) | Lighting, bake quality, final polish | DRAFT on the passed quick bake, FINAL after the normal bake, PERF REGRESSION after performance fixes |

Each defect belongs to one gate. A reviewer that sees another gate's defect routes it there and
does not score it. Reviewers rerun the measured checks themselves and quote their own numbers.

Where each gate sits in the pipeline: [Review gates in the pipeline](../pipeline/gates.md).

## Before the normal bake

A quick bake is checked before the slow one runs. The builder returns its evidence, the
orchestrator opens every sheet, and then two reviewers judge that quick bake once: `final-reviewer`
in DRAFT mode and `material-reviewer` in its DRAFT round.

The normal bake is refused unless all of this holds for the current commit:

1. The quick bake's evidence is complete, with every kind of surface looked at.
2. The orchestrator's own look is written down.
3. Both DRAFT rounds returned DRAFT OK.
4. You asked for the final lighting.
5. Nothing changed since that quick bake except the quality preset.

A change to geometry, lights, materials or Light Volumes means a new quick bake.
More: [Lighting](../pipeline/lighting.md).

## Why the agent says "unreviewed"

A verdict covers one stage, one commit and the objects named in the report. Anything changed
afterwards is unreviewed again.

- Whatever has no SHIP IT on its current state is named as unreviewed in every report.
- "Saved" or "build-ready" never means reviewed. Build-ready means only that the SDK will build.
- Small and hurried work is not exempt: a quick placement, a tweak, a pickup, an effect.
- The agent does not stop, hand over or call a world ready while anything is unreviewed or has open findings.
- If you pause the work or upload it yourself, every report lists the open items by name.

## The review ledger

Each world keeps a review ledger in its notes: one row per area or pass, updated on every build
pass and every verdict. Ask the agent to show it at any time.

| Area | Last change | Models | Placement | Runtime | Surface (M1 / M2) | Final | Findings cases | State |
|---|---|---|---|---|---|---|---|---|
| Lounge | dressing pass 2 | 14 of 14 SHIP IT | NEEDS WORK 7/5 | unreviewed | unreviewed / unreviewed | unreviewed | F-003 fixed-unverified | open findings |

This example row comes from the kit's template for a world's notes. A cell is `unreviewed` whenever the
row's last change is newer than that review.

A row has one of three states:

| State | Meaning |
|---|---|
| `SHIP IT` | Every gate that applies has SHIP IT on the current state, and no findings case of the row is open |
| `open findings` | A review found problems that are not closed yet |
| `unreviewed` | The last change is newer than the last review |

An open row is the next task. The agent does not move to the next stage with open rows.
A defect you find on a SHIP IT row reopens it. The agent fixes the object, then traces which
review check missed it and fixes that check in the kit the same day.

## The findings ledger

<div class="grid" markdown>

![A square planter standing half over the edge of a pool in daylight](img/planter-case-before.jpg)
/// caption
The owner's screenshot: a planter over the pool edge. It became a findings case.
///

![The same pool at dusk with the planter on the deck beside it](img/planter-case-after.jpg)
/// caption
The reviewer's re-shot of that case after the fix. This one fix held. The area as a whole got NEEDS WORK.
///

</div>

Every defect you point out becomes a permanent case in the world's findings ledger.

- The agent adds the case the moment you report it, with your screenshot and words.
- Every review round shoots every case in its scope again, fixed ones included.
- A case that fails again is reopened and counts as a blocker.
- Only a reviewer can mark a case verified.

More: [Findings](../pipeline/findings.md) and the [findings tool](../tools/findings.md).

## Ready for upload

A world is ready for your upload only when all of this holds:

1. `final-reviewer` gives SHIP IT in its FINAL mode. This is the visual gate.
2. `playtest-reviewer` gives SHIP IT in its UPLOAD GATE mode, on the same commit. This is the runtime gate.
3. No findings case is open.
4. You have the Build and Test list: what play mode in the editor cannot show and you must try in VRChat.

A row you mark `fail` on that list blocks the upload until it passes again.

## What a fix needs as proof

- A visual fix is proven by a rendered before and after from the same camera.
- Numbers locate a defect. They never declare one fixed.
- A zero-defect result counts only beside a positive control: the same check run on a state known to fail.
- Done needs a looked-at close-up of that exact thing.
- Nothing is scaled, hidden, buried, disabled or re-shaded to satisfy a check.

The agent that relays a result opens its picture sheets first. A result whose images nobody opened
is reported as "not looked at".
