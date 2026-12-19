# World defaults

Every world starts from the same settings. Some are hard rules. The rest are defaults that you can
change for one world.

Hard rules hold in every world and are listed on [Hard rules](hard-rules.md). A default holds
until you tell the agent what you want instead. It records your words in that world's decision
log, and every agent follows them from then on, because a recorded decision beats the kit's
defaults (hard rule 12).

| Topic | Kind |
|---|---|
| [Scale](#scale) | Hard rule 8 |
| [Collision](#collision-and-seats) | Hard rule 2 |
| [Seats](#collision-and-seats) | Hard rule 3 |
| [Jumping](#jumping) | Hard rule 2 |
| [World sounds](#world-sounds) | Hard rule 13 |
| [Taps and showers](#taps-and-showers) | Hard rule 14 |
| [Water you can enter](#water-you-can-enter) | Default |
| [Pickups](#pickups) | Default |
| [Saved player options](#saved-player-options) | Default |
| [Lighting standard](#lighting-standard) | Default, with hard rules 6 and 11 inside |
| [Performance budgets](#performance-budgets) | Default |
| [Clip planes and world size](#clip-planes-and-world-size) | Default |

To change a default for one world, tell the agent, for example:

```text
Let the cosy rooms in this world be brighter than your default.
```

## Scale

![A blue figure 1.4 m tall beside a parrot model at real size](img/scale-figure-1p4m.jpg){ width="320" }
/// caption
The 1.4 m scale figure used in every check, here beside a parrot model.
///

Hard rule 8. People are 1.4 m tall, with the eye at 1.3 m.

| Scaled ×0.8 | Real size, ×1.0 | Never below |
|---|---|---|
| Room plans, ceilings, storey heights, corridors, doors, stairs, outdoor paths | Seats (about 0.45 m), tables (about 0.75 m), beds, sofas, counters, wardrobes, appliances | Clear height 2.3 m |
| Decor props and pickups | Built-in benches and window seats | Door height 2.1 m |
| Trees, shrubs, rocks, landmarks, hills, bridges, outbuildings | The spacing between furniture: stool pitch, diner clearance, seat to coffee table | Primary path 2.0 m, stair width 0.91 m |

- The agent fixes an imported model to real size first, then applies the factor.
- A scaled value never goes below its collision minimum. A room may read slightly large rather than block a player.
- Views are tested at eye height 1.3 m, at 0.9 m for very small or seated avatars, and at 1.6 m for full-size ones.
- The spatial-design guide confirms the reference eye height with you at intake. Groups with full-size avatars use 1.6 m.
- An existing world is not rescaled unless you ask.

**Why.** The kit builds for groups that play small avatars. A full-size shell felt empty to them.
VRChat's player collision does not shrink with the avatar, so the minimums stay.

## Collision and seats

Hard rule 2. The full table is on [Hard rules](hard-rules.md#2-colliders).

| Solid | Walked through | Switched by the player |
|---|---|---|
| Floors, terrain, decks, bridges, stair ramps | Chairs, stools, couches, armchairs | Lie-down colliders on beds, couches and cuddle platforms |
| Building walls, rocks, large solid masses | Coffee, side and bedside tables | Off by default, one toggle for the whole world |
| Big furniture: big tables, counters, bars, cabinets, wardrobes, bookcases | Decoration and ground clutter | |
| Every tree trunk | Shrubs and ground cover | |
| | Fences, railings, balustrades, low walls | |

- **Tree trunks:** one capsule per tree, fitted to the visible trunk at 0.5 to 1.5 m, radius within
  about 5 cm, tilted with leaning trunks. Multi-stem trees get one capsule per stem.
- **No barriers:** no invisible walls at edges, shores or water. The respawn height catches falls.
  A hazard that must stay closed becomes a visible wall, and only when you ask.
- **Buildings:** a path that leads to a building ends at a door at least 1.0 m wide and 2.1 m tall.
  A deck from the path to the door is at least 1.2 m wide.
- **Lie-down colliders:** for players without full-body tracking. Full-body players leave them off.
- **Seats:** hard rule 3. No seat station goes on any furniture or prop unless you ask for it.
  When you ask, the agent records your request for that world.

## Jumping

Part of hard rule 2. Jumping is on in every world, because VRChat's default jump strength is 0.
One small script in the world sets it for each player:

| Setting | Value |
|---|---|
| Jump strength | 3 |
| Walk speed | 2 |
| Run speed | 4 |
| Strafe speed | 2 |
| Gravity | 1 |

A world without it has a blocker at the interactions stage.

## World sounds

Hard rule 13. Every world has sound, and the spawn menu switches it.

| World | Sound |
|---|---|
| With a video player | An idle playlist that plays when nobody queued anything. Pure music only |
| Without one | Looping background sound all over the world that matches it: rain, wind and leaves, waves |

- The spawn settings menu has a background-sound control: off, plus quieter. A video player has its own on and off switch. Both are local and saved.
- With both in one world, the background-sound control also sits next to each video player.
- Each video player belongs to one area. You hear only the one of the area you stand in.
- Loops are CC0 or licensed, compressed and credited.
- A loop must wrap without a click, gap or level step. The agent proves it by joining the last and first seconds.

## Taps and showers

Hard rule 14. Every beer or drinks tap and every shower runs when the player clicks its own handle
or valve, and stops on the next click. You do not have to ask for it per world.

| Part | Standard |
|---|---|
| Click target | The fixture's own handle or valve, no more than 2 cm larger than it. Clickable only from 10 cm, like pickups |
| Liquid | One shared effect per kind: tap stream, shower spray. Lit like beer or water in the room's light, never glowing |
| Where it runs | From the spout or nozzle face to the drip tray or shower floor, never through a counter, floor, glass or wall |
| Off state | Off by default, fully stopped |
| Shared | On and off are shared, so other players and late joiners see the same |
| Sound | Optional: a short-range 3D loop per running fixture. It follows the world-sound setting |

- A fixture inside a room that resets when empty switches off with the room.
- The agent proves it in play mode. Each fixture is clicked on and off as a player and captured in
  both states, and the playtest-reviewer checks every one.

## Water you can enter

Default. Every body of water players can enter gets the kit's underwater effect. While a player's
head is below the surface, that player gets:

- a full-screen overlay: tint, slight desaturation, murk at the screen edges, a gentle wobble,
- underwater fog, made by swapping the scene fog's colour and density while its mode is kept,
- the water surface seen from below, rippled, with splash rings where players enter the water,
- the world's own sound sources muffled by a low-pass filter and turned down 2 dB. Player voices are never touched.

| Setting | Value |
|---|---|
| Who sees it | The local player only. Nothing is synced |
| Presets | Subtle (default) and Strong. The tint is matched to the world's water colour |
| Needs | Scene fog switched on. PC only, because of how the overlay is drawn |
| Cost while submerged | 2 extra draws |

- VRChat has no swimming. Players walk on the bed, so a pond under about 1.3 m deep is entered
  only by crouching, going prone or with a shorter avatar.
- The effect has not been checked in a headset yet.

## Pickups

Default. A pickup is an object players can grab.

| Setting | Value |
|---|---|
| Which objects | Only those you asked for |
| Grab distance | 10 cm. Never the SDK default of 2 m |
| Stays in hand | No. Let go and it drops |
| Collider | One tight primitive around the grabbable prop |
| Gravity and networking | Kept as they are |

A recorded decision for one world can change these. The kit's own example is a skill that says
pickups get gravity and a project's decision that its plushies have none. The decision wins.

## Saved player options

Default. Every option a player picks is saved and applied again on later visits.
That covers toggles such as the lie-down colliders, language, sliders, quality and comfort choices.

- Saved by VRChat for each player. Nothing is shared with other players.
- The agent proves it in the editor: change the option, stop, play again, read it back.

## Lighting standard

![A resort pool deck at dusk with warm lamps and a lit pool](img/baked-dusk-pool-deck.jpg)
/// caption
Fully baked dusk lighting, no realtime lights. This is a quick test bake and has not been reviewed.
///

Default for every world, whichever lightmapper bakes it. You may change it for one world.
The agent records your words for that world, and then they win.

| Standard | What it means |
|---|---|
| No realtime or Mixed lights | Lighting is fully baked, outdoors too. The sun stays in the scene as a Baked light |
| Lightmapper | Bakery if licensed, else GLIM (free), else Unity Progressive GPU |
| VRC Light Volumes in every world | Volumes cover every playable area. They light everything that is not lightmapped: pickups, moving parts, plushies |
| Light Volumes follow the geometry | When a room, wall or island is moved, resized or added, its volumes are re-fitted and re-baked with it |
| Light probes are a fallback only | For legacy avatars and for pixels outside every volume |
| Nothing that does not move goes unlightmapped | Every static opaque object is lightmapped, however small |
| Every interior space has its own light source | Sky and bounce alone leave enclosed spaces black. Corridor fixtures sit about 6 to 8 m apart |
| Cozy and night interiors go darker than instinct | Deep shadow with small warm pools. A level you approved is never raised |
| Reflection probes right after every bake | Hard rule 6 |
| Test bakes are quick, at most 10 minutes, one at a time, and checked completely before the normal bake | Hard rule 11 |

Exceptions to "everything static is lightmapped": transparent surfaces, runtime screens, objects that
carry a Bakery light mesh, and small props whose lightmap layout fails the audit, such as fruit,
figurines and pillows. Light Volumes light those instead.

## Performance budgets

Default for PC, checked per player viewpoint in play mode. You may override them for one world.

| Budget | Limit |
|---|---|
| Visible triangles | 3 M or fewer from any player viewpoint |
| CPU render time | 4 ms or less |
| Graphics card frame time | 8 ms or less |
| Draw calls | 1000 or fewer, 500 or fewer preferred |
| Texture memory estimate | 400 MB or less |
| Upload size | 200 MB or less |

- Textures are compressed. Mirrors start off.
- The agent finds what costs the time before it optimizes anything.
- The world still has to look nice. That outranks the texture memory and upload budgets.
  If a budget can only be met with a visible loss, the agent reports the tradeoff to you instead of applying it.
- Budgets are pass or fail. The agent also reports a benchmark grade that predicts how the world feels in a headset.
- A planned Android or iOS build has its own, tighter budgets.

More: [perf-optimizer](../agents/perf-optimizer.md).

## Clip planes and world size

Default. Clip planes are the nearest and farthest distances the camera draws.
They are set up during the interactions stage.

| Setting | Value |
|---|---|
| Near clip | 0.01 m |
| VRChat's default far clip | 1000 m |
| Near clip in intimate interiors | 0.001 to 0.003 m, set while the world runs |
| Near-clip rule | At most half the distance to the closest surface that must stay intact |
| Cuddle zones | Less than 256 m from the world origin on every axis |
| Any space players occupy | Less than 512 m from the world origin |
| Spawn and main social area | At the origin |
| Teleport islands | At least 200 m from the main area and from each other |
| Surfaces that meet | Never coplanar. Joints overlap 1 to 3 cm, decals stand off at least 1 mm |

**Why.** Position precision drops with distance from the world origin. A face 2 cm from the camera
shimmers by 1 pixel at 250 m from the origin and by 2 pixels at 500 m. A small near clip lets
people get closer, so it makes that worse. Fog or a matching sky colour hides the far cut.

### Hiding things by distance

The far clip is a flat plane in front of each eye. It cuts by depth along the view direction, so
a point toward the corner of the view is drawn farther out than the far clip value: 1.55 times on
a 16:9 desktop screen, 2.0 to 2.3 times on common headsets, 2.6 times on the Valve Steam Frame.
VRChat has no spherical far clip.

| Straight-line distance from the eye | What happens | Use |
|---|---|---|
| Nearer than the far clip | Always drawn | Show things here |
| Between the far clip and 2.6 times the far clip | Drawn or not, depending on where the player looks and which headset they wear | Put nothing here that matters either way |
| Beyond 2.9 times the far clip | Never drawn on 95 % of headsets | Hide things here |

- Whatever must never show, such as a teleport island or the cut end of a tower, sits 2.9 times
  the far clip from every eye position, falling players included. It is never placed under 2.6 times.
  The 200 m island spacing in the table is too close once the far clip passes 70 m.
- In a world that hides islands this way, the far clip is the largest distance a player's eye can
  be from the geometry of the area it stands in, plus 10 m.
- A distance that does not fit is fixed by lowering the far clip first, because the factor multiplies it.
- With cuddle rooms kept inside 256 m, this caps the far clip near 85 m.

### Mirrors and the far clip

A VRChat mirror stops following the far clip once it is viewed a few degrees off its normal. That
holds for the personal mirror too, also with Show World off. The mirror then draws players and
objects at any distance, so a world that hides rooms by distance shows the players in them in
every visitor's personal mirror.

Every world that hides something by distance gets the kit's mirror far-clip fix: one invisible
object that puts the far clip back for mirrors. It runs no script in the world, and see-through
mirrors stay see-through. The agent proves it with two test clients and a tilted personal mirror,
never head-on.

<div class="grid" markdown>

![A mirror view of three rows of numbered panes that run from 10 to 300 and past the frame edge](img/mirror-far-clip-without-template.jpg)
/// caption
A world mirror seen at an angle in the MirrorLab test scene, far clip 50 m. Each pane carries its
distance in metres. The mirror draws panes at 300 m and beyond.
///

![The same mirror view with only the panes numbered 10, 25 and 45 left](img/mirror-far-clip-with-template.jpg)
/// caption
The same view with the mirror far clip sheet switched on. The farthest pane left is at 45 m.
Editor captures of a test scene, not of a reviewed world.
///

</div>

What was checked: the desktop client with Show World on and off, and VR in the personal mirror by
a world owner. Quest and Android are not checked, nor is a far clip changed while a mirror is open.
