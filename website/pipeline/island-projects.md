# Islands in their own project

A separate room can be built in its own Unity project while you keep working on the main world.
{ .lead }

A teleport island is a part of the world you reach only by teleport: a private room, a hidden room, a separate floor.
It shares nothing with the main area but that teleport. So it does not have to be built in the same project.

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
In one project that time blocks your main world. In its own project it runs beside it.

The merge at the end is short: copy, place, connect, bake.

## How it is set up

| Rule | Why |
|---|---|
| One project per island | Two islands are built at the same time, each in its own editor |
| Same Unity and package versions as the main project | The island behaves the same after the merge |
| Shared files are copied with their IDs and never edited there | The merge cannot overwrite your work in the main project |
| All new work in one island folder, under one object at the origin | The merge is one folder and one object |
| Decisions stay in the main project's database | Nothing you said is lost in a side project |

The island project gets stand-ins for what it lacks: a spawn point, an exit target, a sound source, the settings toggles.
They let the agents walk and test the island on its own. They are not merged.

## What happens where

| Step | Island project | Main project |
|---|---|---|
| Shell, models, furniture, dressing | yes | |
| Colliders, toggles, the exit teleport | yes, against stand-ins | re-connected at the merge |
| Model, placement, runtime and surface reviews | yes | |
| Test bakes | quick ones only | |
| Final bake, reflection probes, Light Volumes | | after the merge |
| Occlusion | | after the merge |
| Final review and upload gate | | on the whole world |

## The merge

1. The island folder is copied into the main project.
2. The island is placed at its position, and its old version is removed.
3. Teleports, world sound, settings and video toggles are connected.
4. The island is baked on its own. The main area keeps its lightmaps.
5. The reviewers judge the baked island, then the whole world before upload.

An island merges when its rows in the review ledger are SHIP IT and you say it looks good.
Islands merge one at a time. A late one does not hold back a finished one.

!!! note "One graphics card"
    Bakes share one graphics card, in every project. A gate lets one bake run at a time.

See also: [What done means](done.md).
