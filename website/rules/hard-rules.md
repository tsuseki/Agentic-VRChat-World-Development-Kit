# Hard rules

The kit has 14 hard rules. They hold in every world, for the whole session, for every agent.
The numbers here match the kit's rule file, which the agents read: [RULES.md on GitHub](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit/blob/main/RULES.md).

You change a default for one world by telling the agent. A hard rule stays unless you change the
kit itself. Defaults are on [World defaults](world-defaults.md).

| No. | Rule in short |
|---|---|
| 1 | Read the project's own notes before editing that project |
| 2 | Colliders: none on small props, big furniture solid, trunks always, no barriers |
| 3 | No seat station unless you ask |
| 4 | The reviewers are the gate |
| 5 | Drive the open Unity Editor through the editor bridge, never the files |
| 6 | Bake reflection probes right after every lighting bake |
| 7 | Git repos are local backups, never pushed |
| 8 | People are 1.4 m tall, shells are ×0.8, furniture is real size |
| 9 | After a confirmed 3D blockout, no more 2D plan rounds |
| 10 | No complex objects modelled in Unity, shells come from Blender |
| 11 | Test bakes are quick, at most 10 minutes, one at a time |
| 12 | Your decisions and picked art are binding |
| 13 | Every world has world sounds, switchable at spawn |
| 14 | Taps and showers work |

## 1. Read the project's own notes first

**Rule.** Before an agent edits a world project, it reads that project's own notes: its
instructions, and its design and task notes when they exist.

**Why.** The agent starts in the folder that holds all your projects. A project's own notes do not
load from there on their own. Without this step the agent works without the project's own facts.

## 2. Colliders

A collider is the invisible shape that stops a player. The rule decides what is solid.

| Thing | Collider |
|---|---|
| Chairs, stools, couches, armchairs, coffee, side and bedside tables, decor, clutter | None. Players walk through them |
| Dining, kitchen and other big tables, counters, kitchen islands, bars, cabinets, sideboards, dressers, wardrobes, bookcases, appliance-sized pieces | One always-on box over the footprint, floor to top surface |
| Beds, couches, lie-on furniture | One lie-down box on the top surface, off by default |
| Stairs | One smooth rotated ramp box per flight, never one box per tread |
| Every tree trunk, prop and pillar roots included | One capsule fitted to the visible trunk |
| Walk surfaces, building walls, rocks | Solid |
| Fences, railings, low walls | None |
| World edge, shore, coast, sea | No invisible walls, gates or wading walls |

More parts of the same rule:

- A collider goes only where the player must not pass. One simple box is preferred.
- Nothing players walk on or brush past gets a collider shaped like the full model.
- A plain shape made inside Unity loses the collider Unity adds to it automatically.
- One toggle in the world switches all the lie-down boxes on.
- A pickup you asked for keeps its own tight collider.
- Every building players can see is enterable from the path that leads to it.
- Jumping is on in every world, with a jump strength of 3. VRChat's default is 0, no jumping.

**Why.** The kit gives a reason for each part:

- Big furniture is solid so players cannot walk through it and pickups rest on it.
- Lie-down colliders are for players without full-body tracking. Full-body players leave them off.
- Without barriers players may walk into water, step off edges and jump fences. The respawn height catches falls.
- A stair ramp is smooth to walk. Per-tread boxes are not.

## 3. No seat station unless you ask

**Rule.** A seat station is the VRChat part that seats a player when clicked.
The agent never adds one to a chair, sofa, bench, stool, bed, jacuzzi or prop. It strips stations
from imported models and never puts a removed one back.

**Why.** The kit records it as its owner's preference. Performance is not the reason. When you do
ask for seats, the agent records your request for that world.

## 4. The reviewers are the gate

![A square planter standing half over the edge of a pool, seen in game](img/planter-over-pool-in-game.jpg)
/// caption
A planter hanging over a pool edge, found by the world's owner in game. A review of that state
would have had to catch it.
///

**Rule.** Nothing modelled, built, generated, placed, textured, lit or made interactive is done
until the matching reviewer returns SHIP IT. SHIP IT means no blocker, no should-fix finding and a
score of 8 or higher. The builder's own screenshots and numbers do not count.

The rule in parts:

- Each gate has its reviewer: `asset-reviewer` for every model before import or placement,
  `layout-reviewer`, `dressing-reviewer` and `final-reviewer` for their stages, `material-reviewer`
  for surfaces before and after the bake, `playtest-reviewer` for what runs, after the
  interactions pass and before upload.
- Reviewers rerun the measured checks themselves. They never accept the builder's logs.
- The agent treats NEEDS WORK or MINOR FIXES as its next task list instead of relaying it to you.
- Early shell layouts, style images and style rounds are the exception. You accept them by picking,
  and `layout-reviewer` only ranks the layouts.
- Small and hurried work counts too: quick placements, tweaks, effects, pickups.
- A state without SHIP IT on its current saved version is called unreviewed in every report.
  "Saved" or "build-ready" never means reviewed.
- The agent does not stop or call a world ready while anything is unreviewed or failed.
  If you stop the work, it lists the open items by name.
- A world is ready for upload only with `final-reviewer` FINAL and `playtest-reviewer` UPLOAD GATE
  SHIP IT on the same commit.
- Every defect you find becomes a permanent case in the findings ledger. It is shot again in every
  review round, also after it was fixed.
- Done needs a looked-at close-up of that exact thing. Nothing is scaled, hidden, buried, disabled
  or re-shaded to satisfy a check.

**Why.** The rule quotes the kit's owner: "you stopped working before but half of the stuff
either wasn't reviewed or failed reviews". A builder's own screenshots and audits do not replace
an independent look.

How verdicts, scores and the ledger work: [Review gates](review-gates.md).

## 5. Drive the open editor through the bridge

**Rule.** The editor bridge is the tool that lets an agent act inside the running Unity Editor.
The agent uses it for every scene change and never edits an open scene's file directly.
It marks every scripted change as unsaved so the editor really saves it, and after any script
change it checks the editor for compile errors before it goes on.

**Why.** The Editor keeps the scene in memory and overwrites the file on save, so a direct edit is lost.
A change the editor does not know about may not be saved.
A compile error can silently stop play mode and block every other agent.

## 6. Reflection probes right after every bake

**Rule.** A lighting bake computes the light and stores it in textures called lightmaps.
A reflection probe is a stored picture of the surroundings that shiny surfaces reflect.
After every lighting bake the agent bakes the reflection probes at once.

**Why.** A lightmap bake makes the old probes wrong, and no brightness number catches it.
Probes only capture objects marked for reflections, which is a separate setting from being baked.

## 7. Git repos are local backups

**Rule.** The world projects' git repos are local backups. Agents never push them.
The agent saves a checkpoint after a significant chunk of work. Saving can take minutes, so it
runs in the background. Old history is cleaned out only when you ask.

Images, video and raw captures are not kept in the backup. The exceptions are your picked art,
the Design Lock images, the world's own pictures and a project's own product textures.

Before each checkpoint, the images of older review rounds are deleted, so only the latest round of
each review keeps its pictures, and files over 100 MB outside the Unity assets are refused.

The kit's own repo is public. Only its owner pushes it, or asks for the push explicitly.

## 8. Scale

![A blue figure 1.4 m tall beside a parrot model at real size](img/scale-figure-1p4m.jpg){ width="320" }
/// caption
Every model is checked beside a 1.4 m person. Here a parrot at real size.
///

**Rule.** People are 1.4 m tall, with the eye at 1.3 m, in all worlds.

| What | Size |
|---|---|
| Shells (walls, floors, ceilings), decor props and outdoor features | ×0.8 of real-world size |
| Furniture: seats, tables, beds, counters, cabinets, and the spacing between them | ×1.0, real-world size (seat about 0.45 m, table about 0.75 m) |
| Collision minimums | Never shrink: 2.3 m clear height, 2.1 m doors, 2.0 m paths, 0.91 m stairs |

Every scale figure, camera and brief uses the 1.4 m person.

**Why.** The groups the kit builds for play small avatars. A shell built for a full-size adult
felt empty to them. Scaled-down furniture felt off in two worlds and was scaled back up.
The collision minimums stay because VRChat's player collision does not shrink with the avatar.

## 9. No 2D plan rounds after a confirmed blockout

![An untextured blockout of a glass-roofed atrium seen from eye height](img/blockout-eye-height.jpg)
/// caption
A shell blockout shown from eye height. Changes after your confirmation happen here, in 3D.
///

**Rule.** A blockout is the rough 3D model of the world's shapes. Once you confirm one, the agent
never goes back to 2D plan rounds. Changes to a confirmed shell or greybox are made in 3D on the
scene, shown from eye height and reviewed there. Plan data is updated from the scene.

Furniture is never planned in 2D or as greybox placeholders. It is placed in 3D during build-out
and recorded afterwards.

**Why.** You confirmed the 3D scene, so the scene is the reference and the plan data follows it.

## 10. No complex objects modelled in Unity

<div class="grid" markdown>

![A crude grey bowl with flat orange shapes on a table, seen in game](img/script-built-bowl-in-game.jpg)
/// caption
A fruit bowl built by a script inside Unity, as the owner saw it in game.
///

![A carved wooden bowl with oranges, a coconut and bananas](img/fruit-bowl-replacement.jpg)
/// caption
Its replacement: a sourced model, imported as a prefab.
///

</div>

**Rule.** Geometry made inside Unity, from primitives or from script-generated meshes, is for boxes only:
plinths, quays, beams, square legs, stair treads and landings, small box trims, greybox massing.

- "Box" means the finished object is one plain box. A switch post, a sign, a lamp, furniture or a
  roofed post is assembled from several boxes, so it is a complex object.
- Building shells (walls, floors, ceilings, roofs, soffits, slabs, window reveals) are always modelled
  in Blender as merged, welded meshes with no overlapping blocks, then imported.
- Every other shape comes in as an imported prefab made to match the picked concept art.
- Each asset gets a route before work starts: find, model, cloth-sim or generate. The one test is
  "does it need sculpting?". `asset-finder` searches first on every route.
- A faceted lathe, tube or lattice built in Unity is a blocker in review.

**Why.** The rule quotes the kit's owner: "never model complex objects in unity using
primitives, NEVER". Overlapping boxes leave seams and blotchy baked shadows, and an object stacked
from primitives looks like the bowl above.

## 11. Test bakes are quick, one at a time

**Rule.** Every test, fix or review-round bake is a QUICK bake: lowest quality and half the
resolution, but the same number of light bounces as the final one. It is cancelled if it runs past
10 minutes. Then the agent shrinks what it bakes and starts again. Re-baking is fine.
The normal bake you ask for may take up to 30 minutes. The agent plans it to fit and cancels it
if it runs longer.

A quick bake is there to be checked. Everything that follows a bake runs on it, and the agent looks
at every kind of surface in every baked area and at every area that was not baked, next to the same
view before the bake: props lit by Light Volumes, pictures, lamps and reflections as well as the
lightmaps. It fixes and re-bakes quickly until everything looks all right. The normal bake comes
only after that.

Only one bake runs on the machine at a time. Before any bake the agent checks that the graphics
card is free. It is busy when another agent is baking, a Bakery bake is still running, the card
is at 60 % load or more over 10 seconds, half or more of its memory is in use, or VRChat is
running. The agent then does other work and tries again later. It frees the card the moment its
bake finishes, fails or is cancelled.

**Why.** Draft bakes of 37 to 76 minutes once ran five times in one overnight fix loop.
A quick bake answers the same question in minutes, and equal bounces keep its brightness trustworthy.
The full check exists because one quick bake was passed on "no black, no leaks". The normal bake
followed at once, and only then did the owner find props lit by Light Volumes rendering full-bright
white and picture canvases covered in blocky lightmap rectangles.
Several agents share one graphics card, so this check keeps two bakes from starting together.
It checks memory as well as load, because a transcription job once held 88 % of the graphics memory at 33 % load.

## 12. Your decisions and picked art are binding

<div class="grid" markdown>

![Concept art of wrapped bales and orange floats washed up on a beach at dusk](img/picked-concept-bales.jpg)
/// caption
A concept image the owner picked.
///

![Wrapped bales and orange floats on a beach in the Unity scene](img/built-bales.jpg)
/// caption
The build made to match it, after a fix round. Work in progress: this state is unreviewed.
///

</div>

**Rule.** The agent records your decisions and picked art, feeds them to every helper agent, and never
overrides them. Each project keeps a decision log and a readable summary of it.

- A recorded decision beats the kit's defaults and any instruction one agent gives another.
  A task that contradicts one stops and comes back to you.
- The orchestrator is the main agent you talk to. It records every new decision in your exact
  words before it acts.
- Art you liked is copied to the world's picked art. Art you disliked is kept apart as rejected.
- Only an explicit like is a pick. Only an explicit dislike is a rejection. Art you did not comment on is no signal.
- Every helper agent's brief carries the decisions its task depends on, under "User decisions (binding)".

**Why.** A decision that lives only in the chat is lost when the agent's memory is compacted.
The database keeps a picked image or an earlier decision from being forgotten or silently undone by a default.

More: [Decisions tools](../tools/decisions.md).

## 13. World sounds, switchable at spawn

**Rule.** Every world has world sounds.

- A world with a video player gets an idle playlist that plays when nobody queued anything.
  It runs 4 hours or longer, is checked to play, and holds music only: no music videos with
  talking, skits or other non-music sound.
- A world without one gets background sound all over the world that matches it: rain where it
  rains, wind and rustling leaves for forests and tree worlds, waves at the sea or coast.
- The settings menu at spawn controls these sounds. Background sound can be turned off or made
  quieter. A video player has its own on and off switch, and that switch never turns the
  background sound off.
- A world with both also has the background sound control next to each video player, so people
  watching can turn it down there.
- Every video player belongs to one area, with its own queue and switch. A player hears only the
  video player of the area he stands in.
- Small local sounds, such as a running tap or a fireplace, have no control.

**Why.** The switches are local, so one player's choice changes nothing for the others, and
saved, so they still hold on the next visit.

## 14. Taps and showers work

**Rule.** Every beer or drinks tap and every shower in a world runs when the player clicks its own
handle or valve, and stops on the next click. It starts switched off.

- The click target is the fixture's own handle, clickable only from 10 cm. The player has to put
  a hand on it. Nothing is added beside it: no extra switch, no button somewhere else.
- The liquid is a lit particle stream with a real material, never magenta and never glowing.
  It ends at the drip tray or the shower floor and does not pass through it.
- A fixture that cannot be made to work is reported to you. It is never left half-wired.

**Why.** The kit's owner made it a standing request for all worlds, so these fixtures need no
request per world. The 10 cm reach keeps a tap from highlighting or firing from across the
room or the far side of a counter.

Details: [World defaults](world-defaults.md#taps-and-showers).
