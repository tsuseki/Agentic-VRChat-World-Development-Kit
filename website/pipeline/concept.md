# A: you pick the look

Concept art sets the style and blockouts set the shape. You approve both once, as the Design Lock.
{ .lead }

```mermaid
flowchart LR
  a1["A.1 Setup"] --> a2["A.2 Information gathering"] --> a3
  subgraph a3["A.3 Concept"]
    direction TB
    st["Style track<br/>text to image"]
    lt["Layout track<br/>blockouts in Unity"]
    sr["Style rounds<br/>palette, materials, lighting"]
    st --> sr
  end
  a3 --> a4(["A.4 Design Lock<br/>you approve once"]):::user
  classDef user stroke:#1a7f37,stroke-width:2px
```

In A.2 the agent reads what you gave it and asks only about the gaps.
A.3 then runs on two separate tracks.

## Style track

The style track is text to image only. It has no reviewer, so you pick.

<div class="pic-grid cols-2" markdown>
<figure markdown="span">
  ![Concept art: taped bales with a net and floats on a beach at sunset](img/concept-pick-bales.jpg)
  <figcaption>Bales on the tide line</figcaption>
</figure>
<figure markdown="span">
  ![Concept art: a lookout platform with a ladder in a large banyan tree](img/concept-pick-lookout.jpg)
  <figcaption>Lookout in a banyan</figcaption>
</figure>
<figure markdown="span">
  ![Concept art: a mossy stone head statue beside a jungle path](img/concept-pick-statue.jpg)
  <figcaption>Stone head with moss</figcaption>
</figure>
<figure markdown="span">
  ![Concept art: a castaway camp with a lean-to and a fire ring on a beach](img/concept-pick-castaway.jpg)
  <figcaption>Castaway camp</figcaption>
</figure>
</div>

Four picked concept images from Crescent Lagoon, all generated. Each one became the target for its part of the world.

The images show the furnished, lived-in world, never empty rooms.
Refining a look changes the prompt text. A picked image is never fed back in.

## Layout track

The layout track is blockouts in Unity, shown as plain captures. `layout-reviewer` ranks them, and your pick is the acceptance.

A blockout is a rough 3D model made of plain shapes. A shell is the building without anything in it.

<div class="pic-grid cols-3" markdown>
<figure markdown="span">
  ![Shell layout A from above: a long glass-vaulted street crossed by a square atrium](img/shell-layout-a.jpg){ .after }
  <figcaption>A, the pick</figcaption>
</figure>
<figure markdown="span">
  ![Shell layout B from above: a flat glass roof over a central hall](img/shell-layout-b.jpg)
  <figcaption>B</figcaption>
</figure>
<figure markdown="span">
  ![Shell layout C from above: an octagonal glass dome over one hall](img/shell-layout-c.jpg)
  <figcaption>C</figcaption>
</figure>
</div>

<div class="pic-grid cols-2" markdown>
<figure markdown="span">
  ![Shell layout A seen from eye height inside the atrium](img/shell-layout-a-eye-height.jpg)
  <figcaption>A, from eye height</figcaption>
</figure>
<figure markdown="span">
  ![Shell layout A with the roof cut away, showing the two levels](img/shell-layout-a-cutaway.jpg)
  <figcaption>A, cutaway</figcaption>
</figure>
</div>

Three shell layouts for the mall floor of Valley Citadel, all real captures of the Unity scene.

- 2 to 3 layouts that differ in how the site is organised, massing only.
- No paint-overs, and a text image never defines geometry.
- The picked shell is locked as a scene object and its data file, never taken from an image.
- You can pick a layout and change it in the same sentence. [A pick with changes](pick-with-changes.md) follows one such round.

## Style rounds

Palette, materials and lighting sheets come in rounds until you approve the set. A new round changes only what your feedback names.

<div class="pic-grid cols-3" markdown>
<figure markdown="span">
  ![Palette sheet: colour swatches above strips of concept art](img/style-sheet-palette.jpg)
  <figcaption>Palette sheet</figcaption>
</figure>
<figure markdown="span">
  ![Materials sheet: twelve material samples such as concrete, steel, moss and glass](img/style-sheet-materials.jpg)
  <figcaption>Materials sheet</figcaption>
</figure>
<figure markdown="span">
  ![Lighting sheet: four time-of-day studies of the same citadel](img/style-sheet-lighting.jpg)
  <figcaption>Lighting sheet</figcaption>
</figure>
</div>

Generated style sheets from Valley Citadel.

## A.4 Design Lock

You approve the lock once. Every builder and every reviewer works to it.

<figure markdown="span">
  ![Part of a lock sheet: the picked concept and style sheets above four captures of the picked shell](img/lock-sheet.jpg)
  <figcaption>Part of the Valley Citadel lock sheet: the lock images and the shell captures. The brief sits above them.</figcaption>
</figure>

The lock sheet shows the brief summary, the picked shell layout with its concept art, the style images and the involvement preset.
After your approval a lock item changes only when you reopen it.

!!! note "What a concept image binds"
    Concept art binds what is there: structures, signature pieces, mood, palette, materials, lighting character, density.
    It never sets exact positions, proportions or layout. Those come from the picked shell and the greybox.

## Concept art per area

Nothing is built until it has a picked concept image.
Before an area or a set piece is built, the architect blocks it out, captures it from several angles and has the captures repainted in the locked style, several variants per view.
You pick. `dressing-reviewer` picks the views you leave open, and you can overrule it later.

The pick is that area's target. The build must belong to the same picture: the same kinds of structures, signature pieces, materials and density.
Layout and proportions still follow the plan and the greybox.

## How much you decide

You choose the involvement preset at the end of A.2. You can change it at any time.

| Preset | You decide |
|---|---|
| **Design lock, then autopilot** (default) | the answers in A.2, the concept pick and each style round in A.3, the lock in A.4, the upload in D.3 |
| **Every step** | the default, plus a checkpoint after every stage |
| **Custom** | the default, plus the stops you name |

A.3 and D.3 stay yours in every preset.

Next: [Structure](structure.md).
