# What done means

A world is done when every row of its review ledger is SHIP IT on its current state. Then you test and upload.
{ .lead }

## The review ledger

Each world keeps a review ledger: one row per area, and one per quick tweak.
A row lists the last verdict of every gate that applies to it.

A made-up example:

| Area | Model | Placement | Runtime | Surface | Final | Findings | State |
|---|---|---|---|---|---|---|---|
| Area one | SHIP IT | SHIP IT | SHIP IT | SHIP IT | SHIP IT | none open | **SHIP IT** |
| Area two | SHIP IT | NEEDS WORK | waits | waits | waits | 1 open | **open findings** |
| Pickups, a quick tweak | SHIP IT | changed since | changed since | changed since | changed since | none open | **unreviewed** |

- A row is SHIP IT only when every gate that applies has SHIP IT on its current state, with no findings case open.
- A row changed after its last review is unreviewed again.
- An open row is always the next task. Nobody waives a finding.

## From ledger to upload

```mermaid
flowchart TD
  rows["<b>Every row SHIP IT</b><br/>no findings case open"] --> both["<b>Final gate + upload gate</b><br/>both on the same commit"]:::final
  both --> list["<b>Your Build and Test list</b><br/>you walk it in VRChat"]:::runtime
  list --> up(["<b>You upload</b><br/>never an agent's decision"]):::user
  classDef final stroke:#1f6feb,stroke-width:2px
  classDef runtime stroke:#7a4fd6,stroke-width:2px
  classDef user stroke:#1a7f37,stroke-width:2px
```

A commit is a saved snapshot of the project. Both gates must pass on the same one.
The ready-to-upload report gives you both verdicts with their scores, your Build and Test list, the findings cases and the thumbnail.
It also lists the style choices that `dressing-reviewer` made provisionally where the Design Lock was silent.

## Done rules

| Rule | Meaning |
|---|---|
| **SHIP IT** | a score of 8 or more, no blocker, no should-fix finding |
| **A looked-at close-up** | of that exact thing, taken after the change, before it is called done |
| **Every sheet opened** | by the orchestrator, before it reports a result to you |
| **Small work counts** | tweaks, effects and pickups get a row like any area |
| **No tricks** | nothing is scaled, hidden or buried to pass a check |
| **Listed by name** | anything unreviewed is named in every report |

"Saved" or "build-ready" never means reviewed.

<figure markdown="span">
  ![World thumbnail of Crescent Lagoon: a beach resort at dusk seen from above, with the world's name](img/crescent-lagoon-thumbnail.jpg){ width="560" }
  <figcaption>The world thumbnail of Crescent Lagoon, made in D.3. The world's ledger still has open rows.</figcaption>
</figure>

Next: [Getting started](../start/index.md).
