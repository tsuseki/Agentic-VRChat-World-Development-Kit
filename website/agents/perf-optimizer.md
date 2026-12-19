# perf-optimizer

A real cost table from a Japanese garden world. One standing spot, play mode, one part of the world switched off at a time. With everything on: 148 frames per second, estimated for VRChat.

| Part switched off | Frames per second with it off | What it cost |
|---|---|---|
| everything drawn, and the terrain | 363 | +214 |
| both reflection probes | 183 | +35 |
| dwarf bamboo ground cover (758 objects) | 162 | +19 |
| understorey and shrubs | 158 | +16 |
| the north-west hill (1,155 objects) | 155 | +11 |
| bamboo (1,323 objects) | 153 | +9 ~ |
| physics | 152 | +4 ~ |

`~` marks a difference inside the measurement noise. The table showed that two reflection probes cost more than any planting.

The perf-optimizer measures where a world's frame time goes, then applies fixes that can be undone. The first thing it hands you on every run is a table like this one: what each part of the world costs.

## When it runs

After lighting, and whenever you say the world feels laggy.

For "it got slower since last week" it measures the old state against the current one at the worst spot, then narrows it down change by change until every lost frame is pinned on one change.

## Measure before fixing

Guesses about what is slow have been backwards. So before any fix:

- one standing spot, the worst one,
- one part switched off at a time, both what is drawn (trees, water, furniture, each room) and what runs (video players, animations, menus, scripts, physics, reflection probes),
- one line per part, sorted by cost,
- saved before anything else happens.

## Default budgets

Per player viewpoint, measured in play mode. You may change them for one world.

| Measure | Budget |
|---|---|
| Visible triangles | 3 million or fewer |
| CPU render time | 4 ms or less |
| Graphics card frame time | 8 ms or less |
| Draw calls | 1000 or fewer, 500 preferred |
| Texture memory | 400 MB or less |
| Upload size | 200 MB or less |

**The world still has to look nice.** That outranks the texture and upload budgets. A budget that needs a visible loss is reported to you as a tradeoff and left unapplied.

## What you get from it

- The cost table, broken down until one thing explains each cost.
- How the world will feel in VRChat on your machine: a green, amber or red grade. The editor's own frame rate overstates it, so every number is also given as estimated in-game frames per second.
- The fixes it applied, each with numbers and a before-and-after picture, then the fixes that need your approval.

## Fixes it may apply

| Without asking, because they can be undone | Only after asking you |
|---|---|
| texture size and compression | deleting objects |
| simpler versions of objects for distance | simplifying models |
| hiding objects beyond a distance | changing how a material looks |
| hiding what is behind walls | |
| merging objects that never move | |

Each fix is proven twice: the same spot measured again, and the same camera before and after with the pictures compared pixel by pixel. A structural fix is also confirmed in the real VRChat client.

## What it never does

- Never optimises what it has not measured.
- Never quotes editor frame rate as a verdict, and never invents an in-game number.
- Never shrinks or compresses a sky that can be seen.
- Never rebuilds or redresses an area itself. That goes back to the [world-builder](world-builder.md).

Who judges its work: any fix that changed pixels goes to the [final-reviewer](final-reviewer.md) as a before-and-after pair.

Full instructions: [perf-optimizer on GitHub](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit/blob/main/agents/perf-optimizer.md).
