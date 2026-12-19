# The gates around the build

Each gate judges one thing. Work moves on only with SHIP IT.
{ .lead }

```mermaid
flowchart TD
  subgraph c1["C.1 Build-out, one area per pass"]
    direction LR
    mg["Model gate<br/>asset-reviewer"]:::model --> pl["Import and place<br/>measured checks"] --> pg["Placement gate<br/>dressing-reviewer"]:::placement
  end
  subgraph c2["C.2 Interactions and playability"]
    direction LR
    ia["Interactions<br/>world-builder"] --> pg2["Placement gate<br/>the placed objects"]:::placement --> rg["Runtime gate<br/>playtest-reviewer"]:::runtime
  end
  subgraph dd["D: Finish"]
    direction LR
    m1["Surface gate<br/>M1"]:::surface --> quick["Quick bake +<br/>look check"] --> draft["DRAFT rounds<br/>surface + final"]:::surface --> bake["Normal bake +<br/>reflection probes"] --> m2["Surface gate<br/>M2"]:::surface --> fg["Final gate<br/>final-reviewer"]:::final --> perf["Performance +<br/>regression check"]:::final --> ug["Runtime gate<br/>upload gate"]:::runtime
  end
  c1 --> c2 --> dd --> you(["Your Build and Test list, then you upload"]):::user
  classDef model stroke:#0b8a82,stroke-width:2px
  classDef placement stroke:#d9730d,stroke-width:2px
  classDef runtime stroke:#7a4fd6,stroke-width:2px
  classDef surface stroke:#d02d7c,stroke-width:2px
  classDef final stroke:#1f6feb,stroke-width:2px
  classDef user stroke:#1a7f37,stroke-width:2px
```

The model gate is on the [Assets](assets.md) page. The final gate is on the [Lighting and performance](lighting.md) page.

## Seven measured checks: PropGate

The builder runs the checks and reviewers rerun them. Each picture below is a real defect.
{ .lead }

PropGate is one run of seven checks in the kit's Unity tools package. It measures what was placed and writes a table per check.

<div class="pic-grid cols-4" markdown>
<figure markdown="span">
  ![In-game close-up of a taped bale with holes in its mesh](img/check-mesh-bale-holes.jpg){ .defect }
  <figcaption><b>MeshScan</b><br/>Open, inside-out or flipped mesh.<br/>Here: holes in a bale.</figcaption>
</figure>
<figure markdown="span">
  ![A torch stake ending in the air above the sand](img/check-contact-torch-floating.jpg){ .defect }
  <figcaption><b>ContactSweep</b><br/>Floating, sunk, nothing below.<br/>Here: a torch stake in the air.</figcaption>
</figure>
<figure markdown="span">
  ![In-game screenshot of a white planter box hanging over the edge of a pool](img/check-overhang-planter-over-pool.jpg){ .defect }
  <figcaption><b>OverhangCheck</b><br/>Hangs past its support.<br/>Here: a planter over the pool.</figcaption>
</figure>
<figure markdown="span">
  ![Blue glowing patches on dry sand away from the water](img/check-particle-glow-on-sand.jpg){ .defect }
  <figcaption><b>ParticleAudit</b><br/>Square particles, effects outside their volume.<br/>Here: water glow on dry sand.</figcaption>
</figure>
<figure markdown="span">
  ![A photo print on a dark table that looks brighter than everything around it](img/check-unlit-photo-glows.jpg){ .defect }
  <figcaption><b>UnlitPropAudit</b><br/>Unlit or glowing things that are not lamps.<br/>Here: a photo that glows.</figcaption>
</figure>
<figure markdown="span">
  ![A crude faceted bowl with flat discs for fruit](img/check-census-script-built-bowl.jpg){ .defect }
  <figcaption><b>GeneratedMeshCensus</b><br/>Meshes with no model file.<br/>Here: a bowl built by a script.</figcaption>
</figure>
<figure markdown="span">
  ![A hammock strap ending beside a palm trunk instead of going round it](img/check-joint-hammock-strap.jpg){ .defect }
  <figcaption><b>JointCheck</b><br/>A declared joint that is open or buried.<br/>Here: a strap not round the trunk.</figcaption>
</figure>
</div>

<div class="chips" markdown>
- No output, no hand-back
- Fix the cause of every row
- Never scale, hide or bury to pass
- An open joint is a blocker
- Clean numbers never mean it looks right
</div>

Next to PropGate, a z-fighting scan runs after every placement batch. Z-fighting is the flicker where two surfaces share one plane.

## Placement gate

<span class="gate placement">Placement gate · dressing-reviewer</span>

This gate judges whether what a build pass placed stands right and is attached. It scores style and build apart.
{ .lead }

<div class="pic-grid cols-4" markdown>
<figure markdown="span">
  ![A torch whose stake ends above the sand](img/torch-before.jpg){ .defect }
  <figcaption>Before: the torch stake floated 12 to 16 cm</figcaption>
</figure>
<figure markdown="span">
  ![The same torch with its stake in the sand](img/torch-after.jpg){ .after }
  <figcaption>After the fix</figcaption>
</figure>
<figure markdown="span">
  ![In-game screenshot of a planter hanging over a pool edge in daylight](img/planter-in-game.jpg){ .defect }
  <figcaption>In game: the planter hung over the pool</figcaption>
</figure>
<figure markdown="span">
  ![The same pool corner at dusk with the planter standing on the deck](img/planter-after.jpg){ .after }
  <figcaption>After the fix</figcaption>
</figure>
</div>

### A real verdict

<div class="pic-grid cols-2" markdown>
<figure markdown="span">
  ![A square hole in a wooden lookout deck with a tree branch passing through open air](img/lookout-deck-hole.jpg){ .defect }
  <figcaption>A blocker: a hole in the lookout deck, with a collar round air</figcaption>
</figure>
<div markdown>
!!! failure "NEEDS WORK"
    **Style 6/10 · Build 5/10**

    Review of the main island of Crescent Lagoon, round 1.
    Its findings became the next task list.
</div>
</div>

`dressing-reviewer` gives two scores. Style is the match with the picked look. Build is geometry, placement and finish.
Both must reach 8 for SHIP IT.

### Declared joints

A model's data file lists what it attaches to. One check measures every such joint in the scene.

<div class="pic-grid cols-2" markdown>
<figure markdown="span">
  ![A hammock hung between two palm trunks on a beach at dusk](img/hammock-wide.jpg)
  <figcaption>A hammock has joints: strap to trunk, ring to rope</figcaption>
</figure>
<figure markdown="span">
  ![Diagram: the end of a strap carries a point named Joint_strap that must meet the trunk](img/declared-joint.svg){ .diagram }
  <figcaption>The joint point must meet the surface it attaches to, within the declared gap</figcaption>
</figure>
</div>

### Judged in 3D, from eye height

<div class="chips" markdown>
- contact
- facing
- joints
- scale in context
- spacing and door zones
- colliders
- match with the style boards
</div>

Never judged here: model quality, what runs, materials, lighting. Those belong to the other gates.

## Runtime gate

<span class="gate runtime">Runtime gate · playtest-reviewer</span>

`playtest-reviewer` walks the running world in play mode. What it cannot judge there goes on your Build and Test list.
{ .lead }

Play mode runs the world inside the Unity editor, with a test player.

<div class="pic-grid cols-3" markdown>
<figure markdown="span">
  ![Play-mode capture of a white test player standing at the foot of a lifeguard tower's stairs](img/play-mode-tower-stairs.jpg)
  <figcaption>The test player at the lifeguard tower stairs</figcaption>
</figure>
<figure markdown="span">
  ![Play-mode capture looking down at the test player's leg in shallow water at sunset](img/play-mode-glow-cove.jpg)
  <figcaption>Wading the glow cove</figcaption>
</figure>
<figure markdown="span">
  ![Play-mode capture of a green firefly glow between palms at dusk](img/play-mode-fireflies.jpg)
  <figcaption>Fireflies, sampled in play mode</figcaption>
</figure>
</div>

### Every one checked

<div class="chips" markdown>
- console
- spawn
- jump
- edges and respawn
- water
- routes and stairs
- teleports
- toggles
- saved options
- lie-down colliders
- supports under pickups
- no seats
- pickups
- particles
- movers
- sound
- video
- mirrors, clip planes, fog
- taps and showers
- underwater
</div>

The reviewer tests every teleport, toggle, pickup and effect and never samples. Builder logs are not evidence.

Every tap and shower has to run when its own handle is clicked from hand reach, and stop on the next click.
Its stream needs a real material and ends at the drip tray or the shower floor.

<div class="pic-grid cols-2" markdown>
<figure markdown="span">
  ![Play-mode capture of a bar tap tower with a thin magenta stream running from one tap to the drip tray](img/tap-stream-no-material.jpg){ .defect }
  <figcaption>Found at the upload gate of Riviera Penthouse: the beer stream had no material and showed magenta. The tap also had no click target.</figcaption>
</figure>
<figure markdown="span">
  ![Play-mode capture of the same tap tower from the other side of the bar, with two golden streams ending at the drip tray](img/tap-stream-after.jpg){ .after }
  <figcaption>After the builder's fix, from the other side of the bar: lit streams that end at the drip tray. The builder's own capture, not yet reviewed again.</figcaption>
</figure>
</div>

### What the editor cannot show

The editor has one player, no hands and no headset. Whatever the reviewer cannot judge becomes a line on your Build and Test list.

| Group on the list | Why you test it |
|---|---|
| A. Looks different in the real client | a build removes or changes things the editor keeps |
| B. Hands and headset | the test player has no hands, no headset and no real avatar |
| C. Video and sound | video does not play in the editor, loudness cannot be judged there |
| D. Other players | the editor has one player |
| E. Late joiners and return visits | needs a second client that rejoins |

Each line says what to do and what to look for. You mark it pass, fail or skip.
Lines that need several players can be run by an agent with several test clients, and are marked for that.

```mermaid
flowchart LR
  blind["Cannot judge<br/>in the editor"] --> list["Your Build and Test list"]:::runtime
  list -- pass --> ok(["Ready for your upload"]):::user
  list -- fail --> finding["A findings case<br/>blocks the upload"]:::bad
  finding -. fixed and passed again .-> list
  classDef runtime stroke:#7a4fd6,stroke-width:2px
  classDef user stroke:#1a7f37,stroke-width:2px
  classDef bad stroke:#cf222e,stroke-width:2px
```

The gate runs after the interactions pass and after any later pass that adds or changes something that runs.
It runs once more as the upload gate, on the exact state to upload.

## Surface gate

<span class="gate surface">Surface gate · material-reviewer</span>

This gate judges every surface in the scene's own light: before the bake, on the quick bake, and after the normal bake.
{ .lead }

```mermaid
flowchart LR
  p["Placement gate<br/>SHIP IT"]:::placement --> m1["<b>M1</b><br/>before the bake"]:::surface --> quick["Quick bake,<br/>checked end to end"] --> draft["<b>DRAFT</b><br/>on the quick bake"]:::surface --> bake["Normal bake +<br/>reflection probes"] --> m2["<b>M2</b><br/>after the bake"]:::surface --> f["Final gate"]:::final
  m2 -. "a late material fix:<br/>bake, probes and M2 again" .-> bake
  classDef placement stroke:#d9730d,stroke-width:2px
  classDef surface stroke:#d02d7c,stroke-width:2px
  classDef final stroke:#1f6feb,stroke-width:2px
```

| Round | Catches |
|---|---|
| **M1**, before the bake | wrong shader, glowing props, low texel density, mirrored images. Cheap to fix before a bake. |
| **DRAFT**, on the quick bake that passed its look check | props lit by Light Volumes that come out white, black or unlike their neighbours; pictures gone dark or blocky |
| **M2**, after the normal bake and the probes | rim highlights, glass, surfaces that read unlit, a mismatch between lightmapped and Light-Volume-lit objects |

A bake stores the lighting in textures. Reflection probes store what shiny surfaces reflect.

<div class="pic-grid cols-4" markdown>
<figure markdown="span">
  ![In-game screenshot of a lamp post with a blue-white rim and a flat bright band](img/bollard-in-game.jpg){ .defect }
  <figcaption>In game: a blue-white rim and a flat band</figcaption>
</figure>
<figure markdown="span">
  ![The lamp post after the fix, matte with a warm glow](img/bollard-after.jpg){ .after }
  <figcaption>After the fix: matte and warm</figcaption>
</figure>
<figure markdown="span">
  ![In-game screenshot of a photo print glowing on a dark table](img/check-unlit-photo-glows.jpg){ .defect }
  <figcaption>In game: a photo that reads unlit</figcaption>
</figure>
<figure markdown="span">
  ![A photo print beside two coffee cups, lit like the table it lies on](img/photo-after.jpg){ .after }
  <figcaption>After the fix: lit like its table</figcaption>
</figure>
</div>

<div class="pic-grid cols-2" markdown>
<figure markdown="span">
  ![The sea at sunset seen from eye height on the beach](img/water-eye-height.jpg)
  <figcaption>Water from eye height</figcaption>
</figure>
<figure markdown="span">
  ![The same shoreline seen from above, with foam lines on dark water](img/water-from-above.jpg)
  <figcaption>The same water from above. One view never passes the other.</figcaption>
</figure>
</div>

### Six things it judges

1. Light response
2. Material identity
3. Texture quality
4. Shader and settings
5. Consistency between lightmapped and Light-Volume-lit objects
6. Water and special surfaces

Never judged here: mood and bake quality, placement, a model alone.

Next: [Lighting and performance](lighting.md).
