# B: structure before furniture

Phase B zones the picked shell, then builds greybox variants of the picked plan. Its pictures are plan drawings and captures of the scene.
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

A new round of variants never reuses the letters of an earlier one, so two blockouts are never both called "B".
The agent confirms a pick by the name of its root object in the scene before it builds on it.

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
| Player-collision minimums: 2.3 m clear height, 2.1 m doors, 2.0 m paths, 0.91 m stairs | never scaled |

## World size and hiding by distance

The architect plans the world's extent with the shell and the greybox, and `layout-reviewer` checks it. The builder sets the clip planes and fog in C.2.

| Limit | Value |
|---|---|
| Any occupied space | under 512 m from the world origin on every axis |
| Cuddle zones | under 256 m |
| Teleport islands | at least 200 m from the main area and from each other |

A private room is a teleport island. Walls do not stop voices in VRChat, so only distance makes a room private.

The far clip is a flat plane, so the corner of a view draws further than its centre: 2.0 to 2.3 times the far clip on common headsets, 2.6 times on the Valve Steam Frame.
The factor 2.6 covers 95% of the headsets in the Steam survey, and the kit adds 10%.
An island that only the far clip hides is therefore placed 2.9 times the far clip from every spot a player's eye can reach.
In such a world the far clip is the largest distance an eye can be from the geometry of its own area, plus 10 m. Inside the 256 m limit that caps it near 85 m.

Mirrors ignore the far clip when seen at an angle, the personal mirror included.
A world that hides something by distance installs the kit's `templates/mirror-far-clip/` and tests it in two clients with a tilted personal mirror, never head-on.

<div class="pic-grid cols-2" markdown>
<figure markdown="span">
  ![A tilted mirror view in a test world: rows of numbered panes run from 10 to 300 although the far clip is 50 m](img/mirror-tilted-without-template.jpg){ .defect }
  <figcaption>Far clip 50 m, mirror seen at an angle. Each pane stands at the distance printed on it, and the mirror shows panes out to 300 m.</figcaption>
</figure>
<figure markdown="span">
  ![The same tilted mirror view with the template installed: only the panes numbered 10, 25 and 45 remain](img/mirror-tilted-with-template.jpg){ .after }
  <figcaption>The same view with the template installed. The last pane shown stands at 45 m.</figcaption>
</figure>
</div>

Editor captures from a mirror test world. The template is also checked in the desktop client and in VR. Android is untested.
The rule and its numbers are on the [World defaults](../rules/world-defaults.md) page.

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
