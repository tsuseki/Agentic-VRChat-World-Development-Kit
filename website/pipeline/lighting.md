# Light, bake, final

Quick test bakes, probes right after, then `final-reviewer` signs the look.
{ .lead }

<figure markdown="span">
  ![Lighting steps in order: M1, pre-bake audit, Light Volumes, quick draft bake, mood check, final bake, reflection probes, post-bake checks, M2, final review, performance and regression check](img/lighting-steps.svg){ .diagram }
  <figcaption>D.1 Lighting and D.2 Performance, in order. M1 and M2 are the two rounds of the surface gate.</figcaption>
</figure>

A bake computes the lighting once and stores it in textures called lightmaps.
Light Volumes light the things that move, such as players and pickups.

## Three bake rules

| Rule | Why |
|---|---|
| Every test bake is a QUICK bake of at most 10 minutes | a test must not cost an hour. Re-baking is fine. |
| Reflection probes are baked right after every lighting bake | a new bake makes the old reflections wrong |
| One bake on the machine at a time | several agents share one graphics card |

## What a bake fixes

<div class="pic-grid cols-2" markdown>
<figure markdown="span">
  ![In-game screenshot of a round fire pit with benches showing broken dark and bright lightmap patches](img/fire-pit-broken-lightmap.jpg){ .defect }
  <figcaption>In game: broken lightmap patches on the fire pit</figcaption>
</figure>
<figure markdown="span">
  ![The same fire pit after a re-bake, evenly lit with a warm glow](img/fire-pit-after-bake.jpg){ .after }
  <figcaption>After the quick re-bake</figcaption>
</figure>
</div>

## Baked at dusk

<div class="pic-grid cols-2" markdown>
<figure markdown="span">
  ![A pool deck with loungers at dusk seen from above, the pool glowing](img/dusk-pool-deck.jpg)
  <figcaption>Pool deck</figcaption>
</figure>
<figure markdown="span">
  ![A beach bar with a flat roof at dusk seen from above](img/dusk-beach-bar.jpg)
  <figcaption>Beach bar and cinema</figcaption>
</figure>
<figure markdown="span">
  ![A dining pergola with tables on a lit deck among palms at dusk](img/dusk-dining-pergola.jpg)
  <figcaption>Dining pergola</figcaption>
</figure>
<figure markdown="span">
  ![A lifeguard tower on the beach at dusk](img/dusk-lifeguard-tower.jpg)
  <figcaption>Lifeguard tower</figcaption>
</figure>
</div>

Crescent Lagoon after a bake. These are captures of a baked state, not sign-off pictures.

## The final gate

<span class="gate final">Final gate · final-reviewer</span>

`final-reviewer` works in three modes.

| Mode | When | Judges |
|---|---|---|
| **DRAFT MOOD** | on the draft bake | mood against the style boards |
| **FINAL** | after the final bake, the probes and M2 | lighting, bake quality, probes, final polish, world extent. The visual sign-off. |
| **PERF REGRESSION** | after performance work | what the performance changes did to the look |

<div class="chips" markdown>
- mood against the boards
- bake quality, object by object
- Light Volume coverage
- reflections
- final polish
- world extent and clip planes
- losses from performance work
</div>

Never judged here: composition, models, materials, runtime. The earlier gates own those.

## Performance

`perf-optimizer` measures in play mode, finds what each part of the world costs, and applies fixes that can be undone.
Any fix that changes the look goes to `final-reviewer` as a same-camera before and after pair.

## A change goes back to C

```mermaid
flowchart LR
  d["A review in phase D<br/>finds a build issue"] --> c["Fix as a C.1 or C.2 pass<br/>with its gates"]
  c --> redo["Redo the affected D steps:<br/>re-bake, probes, M2, final review"]:::final
  classDef final stroke:#1f6feb,stroke-width:2px
```

A replaced model passes the model gate first. A fix to anything that runs goes through the runtime gate again.

Next: [Findings](findings.md).
