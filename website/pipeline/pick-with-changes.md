# A pick with changes

The agent suggests layouts, you pick one and say what to change, and the change is built as a new blockout.
{ .lead }

The example is the two hidden rooms of Crescent Lagoon, redone from the layout up.

```mermaid
flowchart LR
  req(["You ask<br/>for layouts"]):::user --> var["Variants<br/>built as blockouts"]
  var --> rank["layout-reviewer<br/>ranks them"]
  rank --> pick(["You pick,<br/>with changes"]):::user
  pick --> rec["Your words<br/>are recorded"]
  rec --> rework["New blockout<br/>of the pick"]
  rework --> check["layout-reviewer<br/>checks each change"]
  check --> ok(["You confirm<br/>or change again"]):::user
  classDef user stroke:#1a7f37,stroke-width:2px
```

## The request

> we're redoing both hidden areas, make 5 unique designs blockout 3d for both rooms, has to have one much bigger area,
> both rooms need to have a mezzanine and one big main hangout area along with some extra rooms.
> just make designs and stop I'll pick them later

The rooms are a smugglers' hideout and a hangout cave. Each is its own teleport island.
Decisions from earlier rounds still applied: the timber bunker style, the room list, the cave pool, tall ceilings.

## The suggestions

The agent built ten blockouts in a scratch scene and did not touch the live world.

The hideout is square, so it was built from boxes in Unity. A cave is not boxes, so it was modelled as faceted rock in Blender.
Each blockout got nine captures: a cutaway, a top-down render, a section and six views from eye height.

<div class="pic-grid cols-5" markdown>
<figure markdown="span">
  ![Hideout A, cutaway: one long hall with rooms off both long sides and a gallery along one side](img/pick-hideout-a.jpg){ .after }
  <figcaption>A: hall with side bays. 8/10. The pick</figcaption>
</figure>
<figure markdown="span">
  ![Hideout B, cutaway: a long aisle leading into a hall with a balcony at the end](img/pick-hideout-b.jpg)
  <figcaption>B: aisle, then hall. 6/10</figcaption>
</figure>
<figure markdown="span">
  ![Hideout C, cutaway: a hall with a sunken lounge in the middle and a bridge above it](img/pick-hideout-c.jpg)
  <figcaption>C: sunken lounge. 6/10</figcaption>
</figure>
<figure markdown="span">
  ![Hideout D, cutaway: an L-shaped hall around a block of rooms with a loft on top](img/pick-hideout-d.jpg)
  <figcaption>D: L-shaped hall. 7/10</figcaption>
</figure>
<figure markdown="span">
  ![Hideout E, cutaway: a two-storey hall with a gallery on three sides](img/pick-hideout-e.jpg)
  <figcaption>E: gallery on three sides. 8/10</figcaption>
</figure>
</div>

<div class="pic-grid cols-5" markdown>
<figure markdown="span">
  ![Cave A, cutaway: one long cavern with a ledge along a wall and a pool at the far end](img/pick-cave-a.jpg)
  <figcaption>A: long cavern. 7/10</figcaption>
</figure>
<figure markdown="span">
  ![Cave B, cutaway: an upper shelf at the arrival, a main cavern below and a pool beyond](img/pick-cave-b.jpg){ .after }
  <figcaption>B: the descent. 6/10. The pick</figcaption>
</figure>
<figure markdown="span">
  ![Cave C, cutaway: a hangout wrapped around a sunken pool in the middle](img/pick-cave-c.jpg)
  <figcaption>C: pool in the middle. 6/10</figcaption>
</figure>
<figure markdown="span">
  ![Cave D, cutaway: a central cavern with small caves on every side](img/pick-cave-d.jpg)
  <figcaption>D: hub. 6/10</figcaption>
</figure>
<figure markdown="span">
  ![Cave E, cutaway: two caverns side by side joined by a narrow gap](img/pick-cave-e.jpg)
  <figcaption>E: two caverns. 7/10</figcaption>
</figure>
</div>

The five hideouts and the five caves, with the layout reviewer's scores. Coloured floor patches mark what each zone is for. The red figures are 1.4 m people.

The reviewer ranked each set twice, with one fix round in between.
It also listed what was still weak in every design, so the pick came with its known problems:

| Design | Still open at the pick |
|---|---|
| Hideout A | People arriving walk between the screen and the seating |
| Hideout E | The screen hangs beside the arrival door |
| Cave A | The pool is hidden behind a 3.3 m gap |
| Cave B | Four floor levels; the pool is not seen from the seating |

At this stage the reviewer ranks, and your pick is the acceptance.

## The pick

For the cave the owner took the reviewer's third choice, B, and changed it.

> for hangout do A but bedroom kitchen and packing room are all F2 with no F1, then move the bar counter below the mezzanine
> also move the arrival bay on the mezzanine on the side of the barrels so move it to F2 only and,
> no barrels only stacked "bananas" and products, make a new blockout with this

> for cave make B but make the upper shelf bigger, also pool should not have a walkable edge all around it only in front
> have the back wall extend from top to bottom, also have it jaccuzi depth so its chill
> and make the opening to that area a bit wider, make blockouts for both

The orchestrator recorded both messages word for word before anything was built. See [Decisions](../tools/decisions.md).
Each record also holds the agent's reading of the words, marked as a reading, and every number the agent had to choose:

| His words | The agent's reading, recorded as a default |
|---|---|
| "all F2 with no F1" | The three rooms sit on the upper level only, on solid ground |
| "jaccuzi depth" | 0.7 m of water, with a seat 0.35 m under the surface |
| "upper shelf bigger" | From 96 m² to about 150 m² |
| "a bit wider" | At least 6 m, from 3.6 m |

Two of his changes went against older decisions: "lots of barrels" and a pool at least 1.4 m deep.
The newest record on a topic holds, so the new records say which older ones they replace.

## The reworked blockouts

Each room got one new blockout, built next to the old ones. They are named A2 and B2, so no two blockouts share a label.
The first ten stayed as they were.

<div class="pic-grid cols-2" markdown>
<figure markdown="span">
  ![Hideout A, cutaway, before the changes: rooms on both sides of the hall at ground level](img/pick-hideout-a.jpg)
  <figcaption>Hideout A, as suggested</figcaption>
</figure>
<figure markdown="span">
  ![Hideout A2, cutaway: three rooms raised to the gallery level, the arrival room upstairs at the far end](img/pick-hideout-a2.jpg){ .after }
  <figcaption>A2, with his changes</figcaption>
</figure>
</div>

<div class="pic-grid cols-2" markdown>
<figure markdown="span">
  ![Top-down render of the upper level of hideout A2: bedroom, kitchen and packing room in a row behind the gallery, arrival room at the right end](img/pick-hideout-a2-plan-upper.jpg)
  <figcaption>A2, upper level from above. The three rooms and the arrival open onto the gallery</figcaption>
</figure>
<figure markdown="span">
  ![Eye-height view from the arrival room of hideout A2, looking through a door along the gallery](img/pick-hideout-a2-arrival.jpg)
  <figcaption>A2, the first view after arriving upstairs</figcaption>
</figure>
</div>

<div class="pic-grid cols-2" markdown>
<figure markdown="span">
  ![Cave B, cutaway, before the changes: a pool with a walkable rim all around it](img/pick-cave-b.jpg)
  <figcaption>Cave B, as suggested</figcaption>
</figure>
<figure markdown="span">
  ![Cave B2, cutaway: a larger shelf, a wider opening and a pool that reaches the back wall](img/pick-cave-b2.jpg){ .after }
  <figcaption>B2, with his changes</figcaption>
</figure>
</div>

<div class="pic-grid cols-2" markdown>
<figure markdown="span">
  ![Eye-height view through the widened opening of cave B2 to the water](img/pick-cave-b2-opening.jpg)
  <figcaption>B2, the wider opening. The water now shows from the main cavern</figcaption>
</figure>
<figure markdown="span">
  ![Eye-height view of the pool in cave B2: the rock wall runs from the ceiling straight into the water](img/pick-cave-b2-pool-wall.jpg)
  <figcaption>B2, the back wall runs from the ceiling into the water</figcaption>
</figure>
</div>

## The check

`layout-reviewer` then judged the two new blockouts against his words, one row per change, measured in the scene.

| His change | Measured |
|---|---|
| Three rooms on the upper level only | At +3.0 m on a solid block, no opening below |
| Bar under the mezzanine | 2.70 m clear under the deck |
| Arrival upstairs, at the store end | Arrival, ladder and exit all at +3.0 m |
| No barrels | Store relabelled. One "fuel drums" label was left in the generator room |
| Bigger shelf | 150 m², from 96 m² |
| No walkable edge at the back and sides | 0 m² of dry floor there; wall within 0.11 m of the water at 82 points |
| Jacuzzi depth | 0.70 m, with an underwater seat at 0.35 m |
| Wider opening | 6.6 m, from 3.6 m |

His changes fixed two old findings and made two new ones.

| | What the reviewer found |
|---|---|
| Fixed | Arriving upstairs took the arrival door away from the screen. That was hideout A's open finding |
| Fixed | The wider opening shows 40 % of the water from the main seating, up from 0 % |
| New | The landing at the top of the hideout stair was 1.5 m square with three posts on it, and every visitor now passes it |
| New | The gallery lounge saw less than half of the screen |

The cave got SHIP IT at 8/10, up from 6. The hideout got MINOR FIXES at 8/10.

The architect made the landing 3 m square, moved its posts to the outer corners and put the gallery lounge at the screen end.
The reviewer measured again (2.55 m clear onto the gallery, 61 % of the screen seen from the gallery lounge) and gave SHIP IT at 9/10.
The pictures above show the hideout after that fix.

## The rules behind this round

- The orchestrator records your message in your exact words before any work starts. See [Decisions](../tools/decisions.md).
- A pick with changes changes only what your feedback names.
- A confirmed 3D blockout is changed in 3D and shown from eye height, never redrawn as a 2D plan. See [Structure](structure.md).
- Your recorded decisions bind the reviewer. A layout that contradicts one is a blocker.
- A new round of variants never reuses an earlier label, and the agent confirms a pick by the name of its root object before any work.

From here each room is built in its own Unity project and merged into the world once it passes. See [Islands in their own project](island-projects.md).

Next: [Structure](structure.md).
