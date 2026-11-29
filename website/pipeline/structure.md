# B: structure before furniture

Zoning, then greybox variants. Always real renders of the scene.
{ .lead }

```mermaid
flowchart LR
  b1["B.1 Floor plan<br/>zoning, 2 to 3 variants"] --> b2["B.2 Greybox<br/>3 to 4 variants"]
  b2 --> rank["Ranked in 3D<br/>from eye height"]:::review
  rank --> pick["Pick refined"]:::review
  pick --> ship(["layout-reviewer SHIP IT<br/>then C starts"]):::user
  classDef review stroke:#64748b,stroke-width:2px
  classDef user stroke:#1a7f37,stroke-width:2px
```

Zoning means deciding what each part of the shell is for: rooms, doors, routes.
A greybox is the picked plan as a plain 3D blockout you can look around in.

## The greybox

<figure markdown="span">
  ![Top-down render of a greybox: a round deck with brown labelled floor patches, blue figures and stairs at the edges](img/greybox-top-c.jpg){ width="640" }
  <figcaption>Top-down render of a picked greybox. Brown patches are furniture zones with labels. Blue figures are the 1.4 m person. Stairs sit at the rim.</figcaption>
</figure>

A furniture zone is a flat, labelled floor patch such as "seating for 5". It is never a furniture piece.

## Variants, ranked

<div class="pic-grid cols-3" markdown>
<figure markdown="span">
  ![Greybox variant A from above](img/greybox-top-a.jpg)
  <figcaption>A: 7/10</figcaption>
</figure>
<figure markdown="span">
  ![Greybox variant B from above](img/greybox-top-b.jpg)
  <figcaption>B: 6/10</figcaption>
</figure>
<figure markdown="span">
  ![Greybox variant C from above](img/greybox-top-c.jpg){ .after }
  <figcaption>C: 8/10, the pick</figcaption>
</figure>
</div>

Three variants of one hall, scored by `layout-reviewer`. The top score is the pick.
The pick is then refined, and the reviewer signs off the refined greybox.

## Judged from eye height

<div class="pic-grid cols-2" markdown>
<figure markdown="span">
  ![Greybox hall seen from eye height, with a block labelled log bench and two blue figures](img/greybox-eye-hall.jpg)
  <figcaption>Eye height, 1.3 m</figcaption>
</figure>
<figure markdown="span">
  ![Greybox fire circle seen from eye height, with a labelled bench block](img/greybox-eye-fire-circle.jpg)
  <figcaption>Zones read as labels</figcaption>
</figure>
<figure markdown="span">
  ![Greybox of a mall atrium seen from eye height under a glass roof](img/greybox-mall-atrium-eye.jpg)
  <figcaption>Another world: the mall floor of Valley Citadel</figcaption>
</figure>
<figure markdown="span">
  ![Cutaway render of the mall greybox with the roof removed](img/greybox-mall-cutaway.jpg)
  <figcaption>Cutaway render</figcaption>
</figure>
</div>

`layout-reviewer` judges structure, massing, circulation, scale against the reference person, and world size limits.
It never judges furniture pieces, materials or lighting.

## Scale

| What | Size |
|---|---|
| The reference person | 1.4 m tall, eye at 1.3 m |
| Shell, stairs, decor props, outdoor features | 0.8 of real size |
| Furniture and the spacing between furniture | real size |
| Player-collision minimums, such as door and path sizes | never scaled |

## Not yet in a greybox

<div class="chips" markdown>
- furniture pieces
- colliders
- spawn
- stair ramps
- teleport doors
- clip planes
</div>

A greybox is not playable. Furniture is placed later, in 3D, in the build phase.

!!! note "Confirmed 3D is never redrawn in 2D"
    Once you confirm a 3D blockout, every later change is made on the scene and shown from eye height.

Next: [Assets](assets.md).
