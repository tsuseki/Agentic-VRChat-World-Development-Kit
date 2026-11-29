# playtest-reviewer

![Four dusk frames of a beach with small green glowing dots: two wide views and two close views](img/play-mode-particle-frames.jpg)
/// caption
Play-mode frames of a firefly effect on Crescent Lagoon, wide and close. Running things are captured in play mode, never in edit mode. These frames come from a play check made before this reviewer existed.
///

The playtest-reviewer is the runtime gate. It enters play mode in the open Unity editor itself and checks what only a running world shows.

Play mode here means ClientSim, the VRChat SDK's in-editor test player.

## When it runs

| Mode | When |
|---|---|
| C.2 | after the interactions pass, and after any later pass that changes something that runs |
| UPLOAD GATE | whole world, on the commit to upload, after the final-reviewer's last SHIP IT |

## What you give it

The orchestrator passes:

1. the `WORLD.md` path and the world name,
2. the mode, the scene, and the target roots for an area re-review,
3. the commit hash of the saved state,
4. confirmation that this agent alone owns the editor for the run,
5. concerns,
6. the previous PLAYTEST report, on a re-review,
7. the world's `BUILD_AND_TEST.md`, if the owner filled in results.

## What it checks

Every instance of every class is checked. Each check reports `N of N`.

| # | Check | A blocker when |
|---|---|---|
| 1 | Console and Udon | an error, an exception or a halted behaviour |
| 2 | Every spawn | fall-through, or spawning inside geometry |
| 3 | Jump and movement | jump impulse 0 (the kit sets 3) |
| 4 | Respawn height | less than 2 m below the lowest standable surface |
| 5 | Edges | still falling after 10 s, or an invisible collider stops the fall |
| 7 | Routes, stairs, buildings | fall-through, a blocked route, a building not enterable from its path |
| 8 | Toggles and options | no effect, partial effect, no undo |
| 9 | Persistence | a saved option not restored on the second visit |
| 10 | Lie-down colliders | any miss |
| 12 | Stations | each one, unless `WORLD.md` records the request |
| 13 | Audio | a silent world |
| 14 | Video | no idle playlist |
| 16 | Teleports and click targets, both ways | any miss |
| 17 | Pickups | proximity not 0.1 or AutoHold not No; fallen or through the floor |
| 18 | Particle systems | no material, no texture, squares; live particles outside the declared volume over 2 % |
| 19 | Movers | under the ground or 5 cm off its surface; a moving platform players can stand on |
| 20 | Underwater | no effect on an enterable water body |
| 21 | Findings ledger | a runtime case that shows again |

The full table, with pass values and should-fix limits, is in the agent file.

## What it returns

- A report: `Design/reviews/<World>/PLAYTEST_r<N>.md`, with a coverage table per check.
- Its own play-mode captures, one contact sheet per check.
- The **Build and Test list**: `Design/worlds/<World>/BUILD_AND_TEST.md`.
- A state report measured after exit: play off, scene not dirty, no temporary objects.

## The Build and Test list

ClientSim cannot show everything: sync between players, late joiners, VR grab feel, real video playback. Each such thing becomes a row for you to check in a real VRChat test build.

- One row per thing, named as a player would, with where it is.
- Each row says what to do and what a pass looks like, checkable in a minute.
- A row you mark `fail` is a blocker until it has a ledger case and passes again.

## Verdict and score

- Its best verdict is **"runtime SHIP IT"**, with a score out of 10.
- It follows the shared rule: no blocker, no should-fix, score 8 or more.
- It also needs every check `N of N` on its own measurements, no ledger case reopened, and a clean state report.
- A check it could not run is an open item by name and caps the verdict at NEEDS WORK.
- A failed precondition returns `BLOCKED: <reason>` and no verdict.
- `runtime SHIP IT` and the final-reviewer's SHIP IT on the same commit clear the world for your Build and Test. It never clears the upload alone.

## What it never does

- Never accepts builder logs, walk-test tables or frames. Evidence is its own or it does not exist.
- Never samples.
- Never judges static placement, model quality, lighting or frame rate. It routes those with one capture.
- Never reports video playback as working or broken. Real playback is a Build and Test row.
- Never judges scale from the ClientSim camera.
- Never saves or reloads a scene that is dirty after exit. It leaves the editor out of play mode.

Whose work it judges: [world-builder](world-builder.md).

Source: `agents/playtest-reviewer.md`.
