# BUILD_AND_TEST.md template

`playtest-reviewer` writes `<project>/Design/worlds/<World>/BUILD_AND_TEST.md` from this file; its
rules are in `.omp/agents/playtest-reviewer.md` "Build and Test list". The rows below are examples
of the form: replace every one with this world's named things, in walking order from spawn. A
group with no row keeps its heading and the line "none in this world".

```markdown
# Build and Test: <World>

Commit `<hash>` · scene `<scene>` · playtest r<N> · <date> · <n> rows · about <n> minutes

- **Start:** VRChat SDK → Show Control Panel → Builder → Number of Clients as the group says →
  Build & Test.
- **Result:** `pass`, `fail` or `skip`. On `fail` add a few words and a screenshot path; every
  fail becomes a tracked finding and is checked again in every later review.
- **Who:** `you` needs your eyes, hands or headset; `e2e` can be run by an agent with test clients.

## A. Looks different in the real client (1 client, desktop)

The editor keeps shader variants, helper objects and culling that a build removes or changes.

| # | Where | Do | Look for | Who | Result | Notes |
|---|---|---|---|---|---|---|
| A1 | <effect name>, <place, how to get there> | stand <n> m away, then walk through it | soft round particles, no squares, only over <the water / the fire> | you | | |
| A2 | <water body>, <place> | walk in until your head is under, look up, walk out | tint and fog under water, rippled surface from below, normal view the moment you surface | you | | |
| A3 | <viewpoint with the longest view> | turn a full circle slowly | nothing pops in or out, no hole in the distance | you | | |
| A4 | <pickup or moving thing>, <place> | look at it next to the furniture around it | lit like its surroundings, not black, not glowing | you | | |
| A5 | <mirror>, <room> | switch it on | it reflects you and the room; off again when you leave it off | you | | |

## B. Hands and headset (1 client, VR)

ClientSim has no hands, no headset and no real avatar.

| # | Where | Do | Look for | Who | Result | Notes |
|---|---|---|---|---|---|---|
| B1 | <pickup name> (<count>): <places> | grab one, turn it, put it back down, drop one from waist height | you must reach to within a hand of it; it sits right in the hand; it comes to rest where you put it | you | | |
| B2 | <teleport name>, <place>, and its way back | click it from where you naturally stand, then click the way back | you land clear of the door, facing into the room; the way back returns you | you | | |
| B3 | <menu or board>, <place> | point at each button and slider and use it | the laser reaches it, one click does one thing, the control shows its state | you | | |
| B4 | <stairs or ramp>, <place> | walk up and down without jumping | smooth, no bumps, no nausea | you | | |
| B5 | <bed or couch>, <room> | switch lie-down colliders on at <place>, lie down, switch off | you rest on the surface, not above or inside it | you | | |
| B6 | <worst view from the perf report> | stand and look around for 10 s | smooth in the headset | you | | |

## C. Video and sound (1 client)

Video does not play in the editor and loudness cannot be judged there.

| # | Where | Do | Look for | Who | Result | Notes |
|---|---|---|---|---|---|---|
| C1 | <screen>, <room> | join and wait 30 s without touching anything | the idle playlist starts by itself, music only, at a comfortable level | you | | |
| C2 | <screen>, <room> | queue a video of your own, pause, skip | it plays with sound; the controls do what they say | you | | |
| C2b | every area with a video player, and the main area | with all video players on, stand in each area in turn | only that area's player is heard, no trace of another one (one row per area) | you | | |
| C3 | world sound, everywhere | listen for 2 minutes while walking <route> | no click or gap where the loop wraps, no sudden jumps between areas | you | | |
| C4 | sound control at <spawn menu> | ambience: quieter, then off, then on; video player: off, then on | each step is heard at once; the video player switch does not change the ambience; the ambience control near the video player does the same as the one at spawn | you | | |

## D. Other players (2 clients)

The editor has one player; nothing is sent over the network.

| # | Where | Do | Look for | Who | Result | Notes |
|---|---|---|---|---|---|---|
| D1 | <pickup name>, <place> | client 1 carries it to <place> and drops it | client 2 sees it move and rest in the same spot | e2e | | |
| D2 | <shared toggle or door>, <place> | client 1 uses it | client 2 sees the same state | e2e | | |
| D3 | <personal toggle>, <place> | client 1 uses it | nothing changes for client 2 | e2e | | |
| D4 | <screen>, <room> | client 1 queues a video | both see the same video at the same time | you | | |

## E. Late joiners and return visits (2 clients, one rejoins)

| # | Where | Do | Look for | Who | Result | Notes |
|---|---|---|---|---|---|---|
| E1 | <shared things changed in D> | client 2 leaves and joins again | it sees the current state, not the starting one | e2e | | |
| E2 | <each option>: <spawn menu> | change every option, leave the world, join again | every option is as you left it, and its control shows it | you | | |
```
