# Gates

![Four renders of a macaw model: front view, beside a blue person figure, a close-up from above, and a grey silhouette on black](img/model-gate-four-views.jpg)
/// caption
Four of the views the model gate renders for one model: a fit view, the model beside a 1.4 m person, a close-up from 0.5 m, and a diagnostic view. In a diagnostic view every visible back face is painted magenta. This one shows none.
///

A gate is a review that work must pass before the next step. This page explains the model gate and the list of reviewed models, and what each later gate measures before it looks.

## The five gates around the build

| Gate | Reviewer | Judges | Measures first |
|---|---|---|---|
| Model | [asset-reviewer](../agents/asset-reviewer.md) | one model alone, from its file, before import | size, holes, faces, triangles and materials, from its own renders |
| Placement | [dressing-reviewer](../agents/dressing-reviewer.md) | what each build pass placed, and how | the seven placement checks, z-fighting, the rule audit, that every model was reviewed |
| Runtime | [playtest-reviewer](../agents/playtest-reviewer.md) | everything that runs, in play mode | the rule audit, particles, whether props still stand after physics settles |
| Surface | [material-reviewer](../agents/material-reviewer.md) | materials, shaders and textures in the scene's own light | props that ignore light or glow, the rule audit |
| Final | [final-reviewer](../agents/final-reviewer.md) | lighting, bake quality, final polish | z-fighting, the lightmap layout, what the bake rewrote, Light Volume coverage |

Before these five, the [layout-reviewer](../agents/layout-reviewer.md) is the gate for structure. Every gate also shoots again the [findings](findings.md) in its scope. The checks themselves are on [Unity checks](unity-checks.md).

## The model gate, step by step

```mermaid
flowchart TD
    a[A model is delivered<br/>one model per file] --> b[The deliverer notes its front,<br/>real size and joints]
    b --> c[asset-reviewer measures it<br/>and renders it from every side]
    c --> f{Verdict}
    f -- NEEDS WORK or MINOR FIXES --> a
    f -- SHIP IT --> g[The file goes on the list<br/>of reviewed models]
    g --> h[The builder checks the list<br/>before import]
    h -- on the list --> i[Import and place]
    h -- not on the list --> a
```

The reviewer never trusts the deliverer's pictures. It makes its own renders of the file:

| Views | Show |
|---|---|
| Fit views | front, back, both sides at eye height, from above and below |
| Scale view | the model beside a 1.4 m person |
| Close-ups | from 0.5 m, front, back, above and below |
| Joint views | each point where the model attaches to something, from 0.3 m |
| Diagnostic views | 14 directions, every visible back face in magenta. A hole or a flipped face shows up here |

## What a model declares

Whoever delivers a model writes down what the checks cannot guess:

- **Front:** which side faces the player. A ball or a rock has none.
- **Real size:** width, depth and height of the real object, in metres.
- **Joints:** every point where it attaches to something in the world, such as a strap end on a trunk.
- Optional: where its pivot sits, and the closest a player can get to it, with a reason when that is more than half a metre.

## The list of reviewed models

Each world keeps a list of every model file the reviewer judged, with its verdict, score and round. Failed models are on it too.

- A model enters the scene only when its file has SHIP IT on the list.
- The list knows each file by a fingerprint of its exact contents. Change the file, even by re-saving it, and it is unreviewed again.
- Two kinds of file need no verdict: a finished object that is one plain box, and a flat icon or label sheet. The reviewer measures them first and notes why they are exempt.
- Anything built from several boxes, or with thickness, is a model and is judged.

## For the details

The model gate's tools, settings and file formats are documented for the agents in the kit repository: [the asset-import skill on GitHub](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit/blob/main/skills/asset-import/SKILL.md).
