# From brief to upload

A world goes through four phases and six review gates. You pick the look, and you press upload.
{ .lead }

<figure markdown="span">
  ![The pipeline: four phases A Concept, B Blueprint, C Build, D Finish, with the six review gates along them](../assets/pipeline-overview.svg){ .diagram }
  <figcaption>Phases on top, gates below. A gate is a review that work must pass before the next step.</figcaption>
</figure>

<div class="pic-grid cols-4" markdown>
<figure markdown="span">
  ![Concept art of taped bales washed up on a beach at sunset](img/concept-pick-bales.jpg)
  <figcaption>A: a concept pick</figcaption>
</figure>
<figure markdown="span">
  ![Grey blockout of a glass-roofed atrium seen from eye height](img/greybox-mall-atrium-eye.jpg)
  <figcaption>B: a greybox, at eye height</figcaption>
</figure>
<figure markdown="span">
  ![The bales from the concept art, built and placed on the beach in the Unity scene](img/built-bales-on-beach.jpg)
  <figcaption>C: built and placed</figcaption>
</figure>
<figure markdown="span">
  ![World thumbnail of Crescent Lagoon: a beach resort at dusk seen from above](img/crescent-lagoon-thumbnail.jpg)
  <figcaption>D: baked and lit</figcaption>
</figure>
</div>

Concept art and style sheets are generated images and are captioned as such.
Every other picture on these pages is a real capture from a world built with the kit.
The captures show work as it was at that moment, defects included.

## The four phases

| Phase | Stages | Who decides |
|---|---|---|
| **A: Concept** | A.1 Setup, A.2 Information gathering, A.3 Concept, A.4 Design Lock | you |
| **B: Blueprint** | B.1 Floor plan, B.2 Greybox | agents |
| **C: Build** | C.1 Build-out, C.2 Interactions and playability | agents |
| **D: Finish** | D.1 Lighting, D.2 Performance, D.3 Ship, D.4 Retro | agents, then you upload |

A change needed in phase D goes back to C, through the same gates.

## Who does what

Makers build and reviewers judge, so nobody grades their own work.
{ .lead }

An agent is an AI assistant that can read files and run tools.
The orchestrator is the one agent you talk to. It hands tasks to subagents: makers and reviewers.

```mermaid
flowchart TD
  you(["<b>You</b><br/>pick, approve, upload"]):::user
  orch["<b>Orchestrator</b><br/>plans, briefs, opens every sheet"]
  makers["<b>Makers</b><br/>build one pass at a time"]
  reviewers["<b>Reviewers</b><br/>judge, never fix"]:::review
  you -- your decisions --> orch
  orch -- pictures and scores --> you
  orch -- briefs --> makers
  makers -. work and measured checks .-> reviewers
  reviewers -- verdicts --> orch
  classDef user stroke:#1a7f37,stroke-width:2px
  classDef review stroke:#1f6feb,stroke-width:2px
```

### Makers

| Maker | Does | Stages |
|---|---|---|
| [`world-architect`](../agents/world-architect.md) | concept art, shell layouts, zoning plans, greybox | A.3, B.1, B.2 |
| [`world-builder`](../agents/world-builder.md) | builds, places, wires, lights | C.1, C.2, D.1 |
| [`asset-finder`](../agents/asset-finder.md) | finds models that already exist | C.1 |
| [`blender-modeler`](../agents/blender-modeler.md) | models custom props and architecture, drapes cloth by simulation | C.1 |
| [`blender-optimizer`](../agents/blender-optimizer.md) | makes an existing rigid model cheaper without a visible change | when a model is over budget |
| image-to-3D tool | generates shapes that need sculpting | C.1 |
| [`perf-optimizer`](../agents/perf-optimizer.md) | measures, then applies reversible fixes | D.2 |

### Reviewers

| Gate | Reviewer | When | Judges |
|---|---|---|---|
| <span class="gate structure">Structure</span> | [`layout-reviewer`](../agents/layout-reviewer.md) | A.3, B.1, B.2 | shell layouts, zoning plans, greybox variants, world size limits |
| <span class="gate model">Model</span> | [`asset-reviewer`](../agents/asset-reviewer.md) | before every import or placement | one model alone, from its file |
| <span class="gate placement">Placement</span> | [`dressing-reviewer`](../agents/dressing-reviewer.md) | C.1, C.2 | what each build pass placed |
| <span class="gate runtime">Runtime</span> | [`playtest-reviewer`](../agents/playtest-reviewer.md) | C.2, D.3 | everything that runs, in play mode |
| <span class="gate surface">Surface</span> | [`material-reviewer`](../agents/material-reviewer.md) | D.1: before the bake, on the quick bake, after the normal bake | materials, shaders and textures in the scene's light |
| <span class="gate final">Final</span> | [`final-reviewer`](../agents/final-reviewer.md) | D.1, D.2, D.3 | lighting, bake quality, final polish, world extent |

A defect seen by the wrong gate is routed to its owner. It is never scored twice.

## Every stage runs one loop

```mermaid
flowchart LR
  plan["<b>Plan</b><br/>pass plan, logged"] --> build["<b>Build</b><br/>the plan only"] --> review["<b>Review</b><br/>verdict and score"]
  review -- "NEEDS WORK or MINOR FIXES:<br/>findings become the next plan" --> plan
  review -- SHIP IT --> next(["Next area"]):::user
  classDef user stroke:#1a7f37,stroke-width:2px
```

| Verdict | When |
|---|---|
| **SHIP IT** | no blocker, no should-fix finding, and a score of 8 or more out of 10 |
| **MINOR FIXES** | should-fix findings only |
| **NEEDS WORK** | at least one blocker |

After three rounds without improvement on the same finding, the agent changes approach or reports the work as blocked, with the evidence.

<div class="chips" markdown>
- Reviewers never fix
- One agent in the Unity editor at a time
- File-only agents run in parallel
- Nobody waives a finding
</div>

## Read on

1. [Concept](concept.md): you pick the look.
2. [A pick with changes](pick-with-changes.md): one real round of suggestions, a pick and its rework.
3. [Structure](structure.md): zoning and greybox, before any furniture.
4. [Assets](assets.md): find, model, simulate or generate, then the model gate.
5. [Review gates](gates.md): measured checks, placement, runtime, surface.
6. [Lighting and performance](lighting.md): bakes, the final gate, performance.
7. [Islands in their own project](island-projects.md): a separate room built beside the main world, then merged.
8. [Findings](findings.md): what you point out never drops out.
9. [Done](done.md): what done means, and who uploads.
