# Islands in their own project

A separate room can be built in its own Unity project while you keep working on the main world.
{ .lead }

A teleport island is a part of the world you reach only by teleport: a private room, a hidden room, a separate floor.
It shares nothing with the main area but that teleport, so it can be built in another project.

```mermaid
flowchart LR
  subgraph main["Main project"]
    direction TB
    you(["You work on<br/>the main area"]):::user
  end
  subgraph isl["One project per island"]
    direction TB
    a["Island A<br/>build and reviews"]
    b["Island B<br/>build and reviews"]
  end
  main --> merge
  isl --> ok(["You say<br/>it looks good"]):::user --> merge["Merge<br/>about 30 minutes"]
  merge --> bake["Bake the island<br/>in the main scene"] --> rev["Reviews<br/>on the merged world"]
  classDef user stroke:#1a7f37,stroke-width:2px
```

## Why

Building an island and getting it through every review can take ten hours or more.
One Unity project can be open in one editor only, and only one agent may change an editor at a time.
In the main project that work blocks your main world for the whole time. In its own project it runs beside it.

The merge at the end takes about 30 minutes plus one bake.

An island gets its own project when it is new or redone from the shell up and the main editor is needed for other work.
A small fix to an existing island is made in the main scene.

<div class="pic-grid cols-2" markdown>
<figure markdown="span">
  ![Cutaway blockout of a square hideout: a hall with a screen, a gallery on posts and rooms along two sides](img/pick-hideout-a2.jpg)
  <figcaption>The picked blockout of the Crescent Lagoon hideout. Its layout has SHIP IT 9/10.</figcaption>
</figure>
<figure markdown="span">
  ![Eye-height capture of a timber hall with a dark screen on the far wall and a stair to a gallery on the right](img/island-hideout-hall-shell.jpg)
  <figcaption>The same hall in its own project after the first build pass. Only the shell model is reviewed: SHIP IT 8/10 at the model gate.</figcaption>
</figure>
</div>

[A pick with changes](pick-with-changes.md) shows how this blockout was picked.

## How it is set up

| Rule | Why |
|---|---|
| One project per island | Two islands are built at the same time, each in its own editor |
| Same Unity and package versions as the main project | The island behaves the same after the merge |
| Shared files are copied with their IDs and never edited there | The merge cannot overwrite your work in the main project |
| All new work in one island folder, under one object at the origin | The merge is one folder and one object |
| Decisions, the brief, the Design Lock, both ledgers and the reviewer reports stay in the main project | Nothing you said is lost in a side project |

The island project gets stand-ins for what it lacks: a spawn point, the scene descriptor, the movement settings, an exit target, a sound source, the settings toggles.
They sit under one test object and let the agents walk and test the island on its own. They are never merged.

The island is designed at the origin. Its distance from the main area and its clip planes are checked from the position planned for it in the world. See [World size and hiding by distance](structure.md#world-size-and-hiding-by-distance).

## What happens where

| Step | Island project | Main project |
|---|---|---|
| Shell, models, furniture, dressing | yes | |
| Colliders, toggles, the exit teleport | yes, against stand-ins | re-connected at the merge |
| Model, placement and runtime reviews, surface round M1 | yes | |
| Test bakes | quick ones only, each with the full look check | |
| DRAFT rounds of the surface and final gates | on the quick bake that passed | again after the merge |
| Normal bake, reflection probes, Light Volumes | | after the merge |
| Occlusion | | after the merge |
| Surface round M2, final review and upload gate | | on the merged world |

## The merge

An island is ready to merge when all of this holds on one commit of its project:

- its rows in the review ledger are SHIP IT at the model, placement, runtime and M1 gates;
- its quick bake has DRAFT OK from both reviewers;
- no findings case is open;
- you have seen it and say it looks good.

One agent owns the main editor for the whole merge.

1. Both projects are committed, and the island is saved as one prefab without its stand-ins.
2. The island folder is copied into the main project with its IDs.
3. The island is placed at its position, and its old version is removed.
4. The links are connected: teleports both ways, world sound, settings toggles with their saved values, video toggles, view blockers, the respawn height.
5. The island gets its own lightmap group and is baked alone by the [bake loop](lighting.md). The loop proves that the main area's lightmaps did not change.
6. Reflection probes are baked, the Light Volumes are redone from the full scene, and occlusion is baked.
7. The seven placement checks run on the island.

After the merge the island's rows count as unreviewed for everything the merge changed.
The model and placement verdicts carry over while the geometry is unchanged.
`material-reviewer`, `final-reviewer` and `playtest-reviewer` judge the merged island, then the whole world before upload.

Islands merge one at a time. A late one does not hold back a finished one.

!!! note "One graphics card"
    Bakes share one graphics card, in every project. A gate lets one bake run at a time.

Next: [Findings](findings.md).
