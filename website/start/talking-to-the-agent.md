# Talking to the agent

Say things in plain words. The agent writes down what you said before it builds on it.

```mermaid
flowchart LR
    U["You say something"] --> K{"What is it?"}
    K -- "a decision or a like" --> S["Decision database<br>your exact words"]
    K -- "something looks wrong" --> F["Findings ledger<br>one case per thing"]
    S --> B["Every agent brief carries<br>the decisions it depends on"]
    F --> R["Every review round<br>photographs the case again"]
```

## Decisions

A **decision** is anything you settle: a size, a style, a behaviour, a way of working. The agent
records it on the spot, before acting. A decision that lives only in the chat is lost when the
agent shortens its memory of the conversation.

Each world project keeps one **decision database**. It holds every decision, pick and rejection in
your exact words, a copy of every image you liked, and the images you rejected. To read it, ask
"what have I decided so far?" or "show me my picks".

What you can rely on:

- A recorded decision outranks the kit's defaults and any task brief.
- The newest decision on a topic holds. Change your mind by saying so.
- A task that contradicts a decision stops, and the agent asks you.
- The agent checks the decisions before it asks, so a question you already answered is not asked
  again.
- Subagents, the builders and reviewers the main agent starts, get your decisions too. Each brief
  carries the ones its task depends on.

World defaults such as lighting, eye height or performance budgets can be changed per world by
saying so. The 14 hard rules apply to every world. See
[Rules](../rules/index.md).

## Picks

Only an explicit like counts as a pick.

| You say | The agent records |
|---|---|
| You name or point at an image and say you like it | a pick. The image is copied to `Design/picks/` |
| Nothing about an image | nothing. An uncommented image is no signal |
| You say you dislike that image | a rejection. Nothing is built like it |
| "Needs more machinery" | a decision asking for a change, not a rejection |

A good pick names the image, says what you like in it, and says what does not bind. Positions,
proportions and layout in a concept image are free unless you say otherwise.

Layout and greybox variants keep one label each across all rounds. Before it builds on a pick, the
agent confirms it by the name of the variant's root object in the scene.

## Findings

A **finding** is anything you point out as wrong in a world. Say what you see, in your own words,
with a screenshot if you have one.

![In-game screenshot of a pool deck where a concrete plant pot hangs over the edge of the pool](img/finding-pot-over-pool-crescent-lagoon.jpg)
/// caption
A finding from Crescent Lagoon as the owner reported it. A plant pot stands over the pool edge.
///

Each finding becomes a permanent case in the world's **findings ledger**. It holds your words,
your screenshot and the camera view.

```mermaid
stateDiagram-v2
    direction LR
    state "fixed-unverified" as fu
    [*] --> open: you report
    open --> fu: fix reported
    fu --> verified: reviewer confirms
    fu --> reopened: seen again
    verified --> reopened: fails later
    reopened --> fu: fixed again
```

- Only a reviewer can set `verified`. A builder saying "fixed" is not enough.
- Every review round photographs every case again, fixed and verified ones too.
- A case that fails again is reopened and blocks the upload.
- Cases are never deleted. Every report lists them by id and status.

![Four captures of a sandy cove at dusk: the owner's in-game screenshot with glowing blue patches on the sand, and three later captures of the same shore](img/finding-user-vs-now-cove.jpg)
/// caption
A review sheet for one case in Crescent Lagoon, with the owner's screenshot (top left) next to new captures of the same place.
///

## Reading a report

Every review ends in a verdict and a score.

| Word in a report | Means |
|---|---|
| **SHIP IT** | the reviewer passed it: no blocker, no should-fix finding, score 8 or higher |
| **MINOR FIXES**, **NEEDS WORK** | not passed. The findings are the agent's next task list |
| **DRAFT OK** | a reviewer passed a QUICK test bake, so the slow normal bake may run. The verdict on the finished lighting comes after that bake |
| **FINAL**, **UPLOAD GATE** | the last two reviews. `final-reviewer` signs off the look after the normal bake, `playtest-reviewer` the running world on the state to upload |
| **unreviewed** | no reviewer has passed its current state. A change after the last review makes it unreviewed again |
| **open findings** | a case from the ledger is not yet verified |
| "saved", "build-ready" | only that. Never read these as reviewed |
| "not looked at" | the agent has not opened the images of that result itself |

Small and hurried work counts too. A quick placement or tweak is unreviewed until its reviewer
passes it.

A world is ready for your upload when four things hold:

- `final-reviewer` returns FINAL SHIP IT and `playtest-reviewer` returns UPLOAD GATE SHIP IT on
  the same commit, one saved state of the project,
- every row of the review ledger in `WORLD.md` reads SHIP IT,
- every case in the findings ledger is `verified`,
- you have the Build and Test list.

More: [Review gates](../pipeline/gates.md).

## Stopping, pausing, steering

The agent keeps working while anything is unreviewed or has open findings. You can stop it at
any point.

| You want | Say |
|---|---|
| Pause or stop | that you are pausing. The agent's last report then lists every open item by name |
| Fewer stops | "from now on just go" |
| More stops | "stop and ask me before" the stage you care about |
| To change a locked style item | that you reopen it. Locked items change only this way |
| To continue another day | that it should continue the world. It picks up from the world's notes |

The agent makes a backup after each stage, so a pause loses little. Backups stay on your
machine unless you choose otherwise. Images, video and raw captures are left out of the backup,
except your picks, the locked design and pictures made for you.

Review pictures, validation logs and working review notes are throwaway: agents keep them in a
disposable `_tmp/` folder and delete them once a check passes (and commits sweep anything older
than a day). Your picks, locked design, findings screenshots, permanent ledgers and pictures made
for you always stay.

If a paid tool is set to ask first, the agent stops and asks you to approve that one generation.

## Looking for yourself

Ask the agent:

| You want to see | Say |
|---|---|
| The decisions in force | "What have I decided so far?" |
| One decision | "What did I decide about the pool?" |
| What is still open | "Which findings are not verified yet?" |

More: [Decisions](../tools/decisions.md) and [Findings](../tools/findings.md).
