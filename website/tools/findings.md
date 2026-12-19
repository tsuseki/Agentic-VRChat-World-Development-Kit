# Findings

![A sheet of four panels. Top: two in-game screenshots of a torn bale on a beach. Bottom: the bale model rendered from six sides, and bales on the beach now](img/findings-user-vs-now-pairs.jpg)
/// caption
A then-and-now sheet from a review of Crescent Lagoon. Top: the owner's in-game screenshots of holes in a bale. Bottom: the same things now. The holes are fixed. The same review found the net bales still float 4 to 8 cm and made that a blocker.
///

Everything you point out in a world becomes a permanent case. Every review round shoots every case again, fixed ones included, so a defect cannot quietly come back.

## How to report one

Tell the agent what is wrong, in your own words. A screenshot helps, and so does saying where you stood.

```text
The torch by the beach bar floats above the sand. Screenshot attached.
```

The agent opens a case at once. It keeps your words and your screenshot, and it tries to find the camera position that reproduces your view, so every later review can shoot the same picture.

## The states of a case

```mermaid
stateDiagram-v2
    [*] --> open: you report a defect
    open --> fixed_unverified: a builder reports the fix
    fixed_unverified --> verified: a reviewer shot it again and it is gone
    fixed_unverified --> reopened: a reviewer still sees it
    verified --> reopened: a later round sees it again
    reopened --> fixed_unverified: fixed again

    fixed_unverified: fixed-unverified
```

| State | Who sets it | Means |
|---|---|---|
| open | the orchestrator, the moment you report it | nobody has fixed it yet |
| fixed-unverified | the orchestrator, when a builder reports a fix | the builder says it is fixed. Nobody independent has looked |
| verified | only a reviewer, from its own new picture | it is gone |
| reopened | a reviewer | it came back, or the fix did not work. This is a blocker |

- Cases are never deleted.
- A world is not ready while any case is open, fixed-unverified or reopened.
- A defect that was hidden, shrunk, buried or switched off instead of fixed still counts.

## What happens in a review round

```mermaid
flowchart LR
    a[List the cases in scope] --> b[Shoot each one<br/>from the same camera]
    b --> c[Then-and-now sheet]
    c --> e{Reviewer opens every pair}
    e -- gone, cause fixed --> f[verified]
    e -- still there --> g[reopened: a blocker]
    e -- not judgeable at this stage --> h[names the reviewer who must judge it]
```

Every reviewer does this before its own checks, for every case in its scope, whatever its state.

A defect you find also shows a hole in a review. The orchestrator fixes the object, then finds which reviewer check should have caught it and fixes that check in the kit the same day.

## For the details

The findings log and its commands are documented for the agents in the kit repository: [scripts/README.md on GitHub](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit/blob/main/scripts/README.md), section on the findings ledger.
