# playtest-reviewer

![Four dusk frames of a beach with small green glowing dots: two wide views and two close views](img/play-mode-particle-frames.jpg)
/// caption
Play-mode frames of a firefly effect on Crescent Lagoon, wide and close. Running things are captured in play mode, never in edit mode. These frames come from a play check made before this reviewer existed.
///

The playtest-reviewer is the runtime gate. It starts the world in play mode inside the Unity editor, with the VRChat test player, and checks everything that only a running world shows.

## When it runs

| Mode | When |
|---|---|
| C.2 | after the interactions pass, and after any later pass that changes something that runs |
| Upload gate | the whole world, on the exact state to upload, after the final review |

## What it checks

Every single one, never a sample. Each check reports how many it tested out of how many there are.

| Check | A blocker when |
|---|---|
| Errors | any script error or a script that stopped |
| Every spawn point | falling through, or spawning inside something |
| Jumping | jumping is off |
| Respawn height | less than 2 m below the lowest place you can stand |
| Edges | still falling after 10 s, or an invisible wall stops the fall |
| Routes, stairs, buildings | falling through, a blocked route, a building you cannot enter from its path |
| Toggles and options | no effect, half an effect, or no way back |
| Saved options | an option not restored on the next visit |
| Lie-down colliders | any that miss |
| Under pickups | a pickup resting on something that a toggle switches off |
| Seats | any seat nobody asked for |
| Sound | a silent world |
| Video | no idle playlist |
| Mirrors, view distance, fog | a mirror on when you join; no fog with water you can enter |
| Taps and showers | no click target on its own handle, clickable from a distance, a pink or missing material, or a stream that never stops |
| Teleports, both ways | any that miss |
| Pickups | grabbable from too far, sticking to the hand, or fallen through the floor |
| Particles | no material, square particles, effects outside their area |
| Moving things | under the ground or floating; a moving platform players can stand on |
| Underwater | no effect in water you can enter |
| Your findings | a reported problem that shows again |

At the upload gate it runs everything again on the whole world, and also checks what performance work and the bake may have changed: toggles that no longer reach their objects, defaults reset by the bake, leftover test objects.

## The Build and Test list

The editor test player cannot hold keys, jump, grab, aim or play real video. Every such thing becomes a line on your Build and Test list, for you to try in a real VRChat test build.

- One line per thing, named as a player would say it, with where it is.
- Each line says what to do and what a pass looks like. Each takes about a minute.
- A line you mark failed is a blocker until it is fixed and passes again.

When you have tried the list, tell the agent the results:

```text
Build and Test: all pass except the lounge video, it plays no sound.
```

## Verdict and score

- Its best verdict is "runtime SHIP IT", with a score out of 10: no blocker, no should-fix, a score of 8 or more.
- Every check must be complete on its own measurements, with none of your findings reopened, and every untestable thing on your list.
- A check it could not run is named, and caps the verdict at NEEDS WORK.
- Its SHIP IT together with the final-reviewer's, on the same state, clears the world for your Build and Test. It never clears the upload alone.

## What it never does

- Never accepts the builder's logs or pictures. Its evidence is its own.
- Never samples.
- Never judges placement, model quality, lighting or frame rate. It sends those to their reviewers.
- Never claims video works or is broken. Real playback is on your list.
- Never judges sizes from the test player's camera.
- Never leaves the editor in play mode or with unsaved test changes.

Whose work it judges: [world-builder](world-builder.md).

Full instructions: [playtest-reviewer on GitHub](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit/blob/main/agents/playtest-reviewer.md).
