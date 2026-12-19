# Unity checks

![Four frames of wooden stakes ending above the ground, each with a visible gap](img/contact-floating-torch-stakes.jpg)
/// caption
What a contact check is for: torch stakes on Crescent Lagoon that float 12 to 16 cm above the ground. A reviewer measured them and marked them as a blocker.
///

The kit adds a small set of check tools to your Unity project. The agents use them to measure the open scene, so a claim like "nothing flickers" rests on a number, not on a guess. You never run them yourself. You see their results in the agents' reports.

The tools only look. They change nothing in your world, except the upload tool, which runs only when you ask for an upload.

## What gets measured

| Check | What it looks for | What you would see in game without it |
|---|---|---|
| Z-fighting | two surfaces lying on the same plane | a surface that flickers between two textures |
| Screenshots | nothing: it takes the pictures the reviewers judge | |
| Performance samples | how long each frame takes, and what each part of the world costs | stutter, a low frame rate |
| Rule audit | seat stations, pickups set up wrong, realtime lights, colliders on small props, missing jumping | the rule breaks listed on [Hard rules](../rules/hard-rules.md) |
| Lightmap layout | objects that would bake blotchy, torn or wasteful | dark patches, stripes, blocky shadows |
| Bake fingerprint | which baked files a lighting bake rewrote | an area that changed although nobody re-lit it |
| Light Volume coverage | props outside the light that matches their room | a pickup or plushie lit white or nearly black |

## The seven placement checks

After every build pass the builder runs seven checks on what it placed, and each reviewer runs them again itself. The pictures on [Review gates](../pipeline/gates.md) show a real defect for each.

| Check | Catches |
|---|---|
| Mesh | holes, inside-out parts and faces lit from the wrong side, where a player can see them |
| Contact | a prop floating more than 1 cm above its support, sunk more than 2 cm, or with nothing under it |
| Overhang | a prop hanging past the edge it stands on |
| Particles | effects with no material or texture, square particles, effects outside the area they belong to |
| Unlit props | things that ignore the scene's light, or glow without being a lamp |
| Generated meshes | anything more than a plain box that was built by code inside Unity |
| Joints | a strap, rope or ring that does not touch what it should hang on |

A joint is a point where one model must touch another, such as a hammock strap on its trunk. Whoever makes the model marks those points, and the check measures the gap.

## What the numbers do and do not say

- A number finds a defect. It never proves something looks right. Only a picture of the fix does.
- A clean result counts only next to a known bad case that the same check did catch.
- A check that did not finish counts as not run.
- Nothing is hidden, shrunk or switched off to make a check pass.

## For the details

Every check, its settings and its output are documented for the agents in the kit repository: [docs/unity-tools.md on GitHub](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit/blob/main/docs/unity-tools.md).
