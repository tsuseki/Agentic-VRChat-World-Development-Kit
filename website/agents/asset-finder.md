# asset-finder

The asset-finder looks for models, props, furniture, textures, materials and sky images that already exist, so nothing is rebuilt that could be found. It returns a short ranked shortlist. It never models and never edits the Unity scene.

```mermaid
flowchart LR
    a[Your own library<br/>and packs you own] --> b[Blendkit]
    b --> c[Free online sources]
    c --> d{Clean match?}
    d -- yes --> e[Shortlist and pick]
    d -- no --> f[nothing clean found<br/>name the next route]
    e --> g[asset-reviewer]
```

## When it runs

During build-out, whenever an area needs something. There is no separate asset stage. It searches first even for things that need sculpting: animals, figures, soft goods, rocks, food, plants, knots.

## Where it looks, in order

1. **Your own asset library and the packs you own**, always first. You tell the agent where they are during setup.
2. **Blendkit**, a large online library of models, materials and sky images, every time. It looks at every thumbnail before shortlisting, because search results are noisy and listed sizes are sometimes wrong by ten times.
3. **Free sources**, when the first two come up short: Poly Haven, ambientCG, Quaternius, Kenney, Poly Pizza, Sketchfab and others.

To point it at a pack you bought, tell the agent:

```text
I bought a furniture pack, it's in my Downloads folder. Use it before searching online.
```

## What it checks before suggesting something

- **It works in VRChat.** VRChat worlds use Unity's built-in renderer. Packs made for URP or HDRP show up bright pink.
- **It imports cleanly.** Some formats and texture types do not import into this Unity version and are converted first.
- **It fits the budget.** Real triangle counts, not the numbers a store lists.
- **Size and orientation.** Some sources import at the wrong scale or lying on their side.
- **The licence.** Reported for every candidate. Most Blendkit models may be used in a published world but never resold or shared as files.

## What you get from it

Per candidate: what it is, where it comes from, its licence, its rough size and cost, and one line on why it fits. Then a clear recommendation.

When nothing fits, it says **"nothing clean found"** and names the next route:

- a hard-surface or turned object goes to [blender-modeler](blender-modeler.md),
- anything that needs sculpting goes to image-to-3D generation.

A pick that needs work first (wrong format, several models in one file, wrong size, too heavy) goes to [blender-modeler](blender-modeler.md) or [blender-optimizer](blender-optimizer.md).

Every model it delivers is "unreviewed, awaiting asset-reviewer" until the model gate passes it.

## What it never does

- Never models. Never edits the Unity scene.
- Never offers something that goes against one of your decisions.
- Never pads a weak result to look complete.
- Never treats a pick as done. Nothing is imported before the [asset-reviewer](asset-reviewer.md) returns SHIP IT on the file.

Full instructions: [asset-finder on GitHub](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit/blob/main/agents/asset-finder.md).
