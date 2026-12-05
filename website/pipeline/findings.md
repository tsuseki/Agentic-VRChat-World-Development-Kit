# Your findings never drop out

Everything you point out becomes a permanent case that every review round shoots again.
{ .lead }

<div class="pic-grid cols-2" markdown>
<figure markdown="span">
  ![Ledger sheet: two in-game screenshots of bales on top, the same bales now below](img/ledger-sheet-bales.jpg)
  <figcaption>Bales: the owner's screenshots on top, the same things now below</figcaption>
</figure>
<figure markdown="span">
  ![Ledger sheet: an in-game screenshot of a glowing cove on top left, three current captures of the same cove](img/ledger-sheet-glow-cove.jpg)
  <figcaption>Glow cove: the reported view, then the same place re-shot</figcaption>
</figure>
</div>

Two real ledger sheets from Crescent Lagoon, review round 1.

## One case

Each thing you report is one case in the world's findings ledger. A case holds:

<div class="chips" markdown>
- your exact words
- your screenshot
- the camera pose
- what it points at
</div>

The camera pose is recorded once someone reproduces your view. From then on every round shoots the same view again.

## The life of a case

```mermaid
flowchart LR
  open["<b>open</b><br/>you reported it"]:::bad --> fu["<b>fixed-unverified</b><br/>a builder reports the fix"]:::warn
  fu -- "a reviewer re-shoots it" --> ver["<b>verified</b><br/>only a reviewer can"]:::good
  fu -- "still there" --> re["<b>reopened</b><br/>a blocker"]:::bad
  ver -- "it is back" --> re
  re -. "fix it again" .-> fu
  classDef bad stroke:#cf222e,stroke-width:2px
  classDef warn stroke:#9a6700,stroke-width:2px
  classDef good stroke:#1a7f37,stroke-width:2px
```

The orchestrator moves a case to fixed-unverified when a builder reports the fix.
A defect that was hidden, scaled away or buried instead of fixed is reopened too.

## Three rules

<div class="chips" markdown>
- Every round re-shoots every case, fixed ones included
- Cases are never deleted
- No open case at upload
</div>

A world is not ready while a case is open, fixed-unverified or reopened.
Every report to you lists the cases by id and status.

A line you mark as failed on your Build and Test list becomes a case too.
Review pictures of older rounds are deleted when the project is committed. The pictures a case points to are kept.

## A finding is also a hole in a gate

When you find a defect on something a reviewer passed, the orchestrator reopens that row of work.
It also traces the defect to the review criterion that missed it and fixes that criterion in the kit the same day.

Next: [Done](done.md).
