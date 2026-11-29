# Your first world

From one sentence to an upload. You decide at the start and at the end; agents build in between.

```mermaid
flowchart LR
    A["A. Concept<br>you pick and<br>approve once"] --> B["B. Blueprint<br>agents plan<br>the structure"]
    B --> C["C. Build<br>agents furnish it,<br>make it work"]
    C --> D["D. Finish<br>agents light<br>and tune it"]
    D --> E["You test<br>and upload"]
    D -. "fix" .-> C
```

| Phase | Stages | Who decides |
|---|---|---|
| A. Concept | setup, information gathering, concept, Design Lock | you |
| B. Blueprint | floor plan, greybox | agents |
| C. Build | build-out, interactions and playability | agents |
| D. Finish | lighting, performance, ship, retro | agents, then you upload |

## 1. Say what you want

```text
Make me a world: <your description>
```

Give it whatever you have: a design document, reference pictures, a list of rooms. More input
means fewer questions.

The agent first prepares the Unity project. It also creates `WORLD.md` in the project folder, the
brief and single record of the world. A later session picks the world up again from that file.

## 2. It asks only about gaps

There is no fixed interview. The agent reads what you supplied and asks only what is missing or
unclear. Questions come in small batches, each with options and a recommended default.

It always confirms these, unless your material already says:

| Question | Why it matters |
|---|---|
| A living space, or a world for one event? | Decides how the whole world is designed |
| Will people cuddle or lie close? | Sets how near things can come to the camera, and adds lie-down colliders |
| Typical avatar eye height? Default 1.3 m | Sets the scale of the whole world |
| PC only, or an Android version too? | PC is built first. Android is an optional port afterwards |
| How involved do you want to be? | Sets where the agent stops for you. See the table at the end |

Other facts it looks for: purpose, how many people, setting, mood, darkness, realism, palette,
materials, must-have rooms and features, interactions, dislikes, owned asset packs.

- **Reference pictures are welcome at any time.** For each one the agent says what it takes from
  it, and you correct it. "I like the light in this, not the building" is a normal correction.
- **It suggests too.** Expect 2 to 3 short twists that could make the world more memorable.
- **Say "you decide"** and it takes the kit's defaults.

It ends with a one-paragraph pitch and a table of every fact, with guesses marked. You say OK.

## 3. You pick the look and the layout

The concept runs on two separate tracks. You pick on each.

![Concept painting of a wooden lookout platform with ladders built into a large banyan tree on a beach at dusk](img/concept-art-lookout-crescent-lagoon.jpg)
/// caption
Style track: generated concept art. One of the images the owner picked for Crescent Lagoon.
///

![Three grey block models of a mall building seen from above, each with a different glass roof: barrel vaults, a flat grid and a dome](img/shell-layouts-mall-valley-citadel.jpg)
/// caption
Layout track: three shell layouts for the mall floor of Valley Citadel, blocked out in 3D. Building volumes only.
///

![Eye-height view inside a grey block model of a mall atrium under a vaulted glass roof, with orange capsules as people](img/shell-layout-eye-height-mall.jpg)
/// caption
The same layout A from eye height. The orange capsules are people for scale.
///

- A reviewer agent ranks and scores the layouts. You see the scores, the reasons and a
  recommendation.
- You pick one look and one layout. "Pick with changes" starts another round.
- An image never defines the geometry. If you want a layout like a picture, the agent builds a
  matching blockout and shows it.

Then come the **style rounds**: a few sheets that fix palette, materials, and lighting with time
of day. No reviewer here. You pick each round.

![Palette sheet titled Valley Citadel with eleven named colour swatches, a view of the world in each colour and colour balance bars](img/style-palette-sheet-valley-citadel.jpg)
/// caption
A palette sheet from the Valley Citadel style rounds.
///

Tell the agent which images you like, what exactly you like in each, and what should change.

## 4. You approve the Design Lock, once

The agent shows one sheet: the brief, the locked style images, captures of the picked layout and
your involvement setting. You approve it once.

After that the agents build to the end. Every reviewer judges against the lock. A locked item
changes only when you reopen it.

## 5. Agents plan the structure

Agents draw a zoning plan inside the locked shells and build greybox variants: grey 3D massing
with rough, labelled furniture zones. A reviewer ranks them and the top score is taken.

![Top-down render of a round grey treehouse deck with labelled furniture zones such as pelt bed, fire bowl and log bench](img/greybox-top-down-treehouse.jpg)
/// caption
Greybox of the treehouse hub, rendered from above. Labels mark furniture zones; no real furniture yet.
///

![Eye-height view of the grey treehouse deck with a labelled log bench, a fire bowl and two blue capsules as people](img/greybox-eye-height-treehouse.jpg)
/// caption
The same greybox from eye height. This is how the reviewer judges it.
///

By default you are not asked here. The "Every step" setting adds a review of the plan and greybox.

## 6. Agents build it

Area by area: plan a pass, build it, review it. Real furniture is found, modelled or generated,
then placed in 3D. Then come doors, teleports, toggles, colliders and sounds.

![Editor capture of a striped hammock tied between two palm trunks on a beach at dusk](img/build-out-hammock-crescent-lagoon.jpg)
/// caption
A placed hammock in Crescent Lagoon, captured in the editor after a fix to its straps.
///

- Every model is checked alone before it enters the scene.
- Every pass is checked as placed. Everything that runs is walked in play mode by a reviewer.
- A review that finds problems becomes the next task list. Nobody waives a finding.

You can look at the scene in Unity at any time and say what you see.

## 7. Agents light and tune it

The world gets its baked lighting and a performance pass against measured budgets. A visual
change from performance work is reviewed again.

![View over a lit pool deck with loungers and a parasol, a beach bar behind it and a lagoon under a pink dusk sky](img/lighting-pool-deck-crescent-lagoon.jpg)
/// caption
The pool deck of Crescent Lagoon after a lighting bake at dusk.
///

## 8. Your part: Build & Test, then upload

The agent hands you a ready-to-upload report: the review verdicts with scores, the open and
closed findings, the thumbnail, and your **Build and Test list**.

The editor cannot show everything. The list names what only the real VRChat client shows, in
walking order from spawn.

| Group on the list | Why the editor cannot show it |
|---|---|
| Looks different in the real client | A build removes or changes shader variants and helper objects |
| Hands and headset | The editor test has no hands, no headset and no real avatar |
| Video and sound | Video does not play in the editor |
| Other players | The editor has one player |
| Late joiners and return visits | Needs a client that leaves and joins again |

How to run it:

1. In Unity: *VRChat SDK > Show Control Panel > Builder*. Set *Number of Clients* as the group
   says, then press **Build & Test**.
2. Walk the rows. Each row says where to go, what to do and what to look for.
3. Mark each row `pass`, `fail` or `skip`. On `fail` add a few words and a screenshot.

Rows marked `you` need your eyes, hands or headset. Rows marked `e2e` can be run by an agent with
test clients.

![In-game screenshot of a pool deck where a concrete plant pot hangs over the edge of the pool](img/finding-pot-over-pool-crescent-lagoon.jpg)
/// caption
A finding from the real client in Crescent Lagoon: a plant pot standing over the pool edge. This is what a `fail` screenshot looks like.
///

Every `fail` becomes a tracked finding and blocks the upload until it passes again.

**Then you upload.** The upload needs your own VRChat login and is never the agent's decision.
Use *Build and Upload* in the same VRChat SDK control panel.

## How involved you are

You choose this at the end of the questions. You can change it at any time in plain words.

| Setting | You decide |
|---|---|
| **Design lock, then autopilot** (default) | the answers to the gaps, the concept pick, each style round, the lock, the upload |
| **Every step** | the default, plus a checkpoint after every stage |
| **Custom** | the default, plus the stops you name |

The concept and the upload stay yours in every setting.

## After the upload

Walk the live world. Tell the agent what looks wrong, with a screenshot.
[Talking to the agent](talking-to-the-agent.md) explains what happens to each finding.

Want the full detail of every stage? See [How the pipeline works](../pipeline/index.md).
