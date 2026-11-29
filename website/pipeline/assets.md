# Find, model, simulate or generate

One question routes every object: does it need sculpting?
{ .lead }

```mermaid
flowchart TD
  need(["An object the area needs"]) --> q1{"Does an existing<br/>asset fit?"}
  q1 -- yes --> find["<b>find</b><br/>asset-finder"]
  q1 -- no --> q2{"Does it need<br/>sculpting?"}
  q2 -- "no: hard-surface" --> model["<b>model</b><br/>blender-modeler"]
  q2 -- "draped cloth" --> cloth["<b>cloth-sim</b><br/>blender-modeler"]
  q2 -- "yes: organic" --> gen["<b>generate</b><br/>image-to-3D"]
  find --> gate
  model --> gate
  cloth --> gate
  gen --> gate
  gate(["Model gate: every delivered model, before import"]):::model
  classDef model stroke:#0b8a82,stroke-width:2px
```

There is no separate asset stage. Each build pass sources what its area needs.
The orchestrator writes the route of every asset into the pass plan before it dispatches.

## The four routes

<div class="pic-grid cols-4" markdown>
<figure markdown="span">
  ![A sourced fruit bowl with oranges and bananas](img/route-find-fruit-bowl.jpg)
  <figcaption><b>find</b>: a sourced fruit bowl. Owned packs, the local library, free sources.</figcaption>
</figure>
<figure markdown="span">
  ![A modelled cocktail glass with a rim, a wall and liquid inside](img/route-model-cocktail-glass.jpg)
  <figcaption><b>model</b>: a cocktail glass with a rim, a wall and an inside.</figcaption>
</figure>
<figure markdown="span">
  ![A checked throw draped over the corner of a sofa](img/route-cloth-sim-throw.jpg)
  <figcaption><b>cloth-sim</b>: a throw draped by simulation on the real sofa.</figcaption>
</figure>
<figure markdown="span">
  ![A generated stone head statue next to a wooden scale figure](img/route-generate-result.jpg)
  <figcaption><b>generate</b>: a statue generated from the picked concept art.</figcaption>
</figure>
</div>

| Route | For | Examples |
|---|---|---|
| `find` | anything an existing asset fits | furniture, tanks, rails, plants |
| `model` | no sculpting needed: hard-surface and turned objects, structures | glasses, bottles, lamps, signs |
| `cloth-sim` | draped cloth | throws, towels, curtains, nets |
| `generate` | needs sculpting and nothing was found | animals, statues, pillows, rocks, knots |

`asset-finder` searches first for every asset, whatever its fallback route.
Generation costs money, so you approve the spend per batch.

!!! warning "Unity code builds boxes only"
    A tank, a pipe, a dome or a statue built in Unity from primitives is a blocker in every review.

## The model gate

<span class="gate model">Model gate · asset-reviewer</span>

Every model, alone. `asset-reviewer` renders the file itself. No SHIP IT, no import.
{ .lead }

<div class="pic-grid cols-5" markdown>
<figure markdown="span">
  ![Gate render of a macaw model from its declared front](img/model-gate-front.jpg)
  <figcaption>Declared front</figcaption>
</figure>
<figure markdown="span">
  ![Gate render of the macaw above a blue 1.4 m scale figure](img/model-gate-scale.jpg)
  <figcaption>Real size, next to the 1.4 m person</figcaption>
</figure>
<figure markdown="span">
  ![Gate close-up of the macaw from half a metre](img/model-gate-close-up.jpg)
  <figcaption>Close-up from 0.5 m</figcaption>
</figure>
<figure markdown="span">
  ![Diagnostic render: a plain grey macaw silhouette on black, with no magenta](img/model-gate-back-faces.jpg)
  <figcaption>Back-face check: any visible back face would show magenta</figcaption>
</figure>
<figure markdown="span">
  ![Gate close-up of a hammock ring joined to a strap loop](img/model-gate-joint-loop.jpg)
  <figcaption>Joints: a real loop</figcaption>
</figure>
</div>

The gate's own renders of two real model files. The deliverer's pictures are not evidence.

### What it is there to catch

<div class="pic-grid cols-4" markdown>
<figure markdown="span">
  ![A sourced macaw model with torn, missing faces seen from below](img/macaw-sourced.jpg){ .defect }
  <figcaption>Sourced macaw: 57 open edges</figcaption>
</figure>
<figure markdown="span">
  ![The same macaw after cleaning, closed and whole](img/macaw-cleaned.jpg){ .after }
  <figcaption>Cleaned: 0 open edges</figcaption>
</figure>
<figure markdown="span">
  ![In-game screenshot of three faceted brown prisms standing in for drinking glasses](img/glasses-in-game.jpg){ .defect }
  <figcaption>In game: faceted prisms as glasses</figcaption>
</figure>
<figure markdown="span">
  ![Remodelled glasses with rims, walls and liquid on a tray](img/glasses-remodelled.jpg){ .after }
  <figcaption>Remodelled: real glasses</figcaption>
</figure>
</div>

### What it judges

| Criterion | In short |
|---|---|
| Closed mesh and normals | no holes, no inside-out faces, real insides behind every opening |
| Real object, not a stand-in | round is round, the parts of the real thing exist as form |
| Real-world size | checked against the declared size and the 1.4 m person |
| Declared front and up | the front view shows the face a player should see |
| Pivot and file hygiene | the pivot is where the file says, nothing extra in the file |
| Joints | everything it attaches to in the world has a declared joint |
| Textures and UVs | no missing textures, enough texel density, no stretching |
| Budget | triangles and materials within the class budget |
| Concept match | the same kind of object as the picked concept image |

It never judges placement or the scene. That is the next gate.

### How a model gets in

```mermaid
flowchart LR
  file["Model file + JSON<br/>front, real size, joints"] --> rev["asset-reviewer<br/>own renders, own numbers"]:::model
  rev -- SHIP IT --> row["Registry row<br/>verdict + file hash"]:::model
  row --> place["Import and place<br/>world-builder"]
  rev -. "NEEDS WORK:<br/>back to whoever delivered it" .-> file
  place -. "file re-exported:<br/>new hash, through the gate again" .-> rev
  classDef model stroke:#0b8a82,stroke-width:2px
```

The gate works on files only, so it runs while the builder keeps working in the editor.

Next: [Review gates](gates.md).
