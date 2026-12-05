# asset-finder

The asset-finder looks for existing models, props, furniture, textures, materials and HDRIs, so nothing is rebuilt that already exists. It returns a short ranked shortlist with paths or links, and it never models or edits a Unity scene.

```mermaid
flowchart LR
    a[Local library<br/>and owned packs] --> b[Blendkit search]
    b --> c[Free online sources]
    c --> d{Clean match?}
    d -- yes --> e[Shortlist and pick]
    d -- no --> f[nothing clean found<br/>name the next route]
    e --> g[asset-reviewer]
```

## When it runs

On demand from a C.1 build-out pass. There is no separate asset stage. It also runs first for anything that needs sculpting: animals, figures, soft goods, rocks, food, plants, knots.

## What you give it

This agent has no numbered PASS list. The pass plan names:

- the area and the items,
- each item's target size,
- the area's picked concept image and the locked boards, for the kind of object and the style,
- the delivery folder for the recommended pick.

## Where it looks, in order

1. **The local library**, always first. The `asset-library` set in `local/config.md`, plus the owned packs listed there.
2. **Blendkit**, every time:

    ```
    python .omp/skills/worldbuilding-assets/scripts/blendkit.py search "<item>" --max-faces <budget> [--type model|material|hdr] [--free] [--limit 10]
    python .omp/skills/worldbuilding-assets/scripts/blendkit.py download <id>
    python .omp/skills/worldbuilding-assets/scripts/blendkit.py inspect <file.glb>
    ```

    `--max-faces` follows the item's budget: small prop about 3k, chair about 5k, big furniture about 15k faces. It looks at every candidate's thumbnail before shortlisting, because the search is noisy and listed sizes are sometimes wrong by 10×.

3. **Free online sources**, when the first two come up short: Poly Haven, ambientCG, Quaternius, Kenney, Poly Pizza, Sketchfab and others. The `worldbuilding-assets` skill holds the full list.

## Fit checks

- **Render pipeline.** VRChat is Built-in only. URP and HDRP packs import magenta.
- **Format.** FBX preferred. A GLB reaches Unity through Blender, as FBX with PNG textures, because GLB textures are WebP and Unity 2022.3 does not import WebP.
- **Poly budget.** It reports real triangles from `blendkit.py inspect`. Search results count faces, and real triangles are about twice that.
- **Scale and orientation.** For example, a Poly Haven FBX imports at 1/100 scale.
- **Licence.** Reported per candidate. Blendkit's `royalty_free` allows use in a published world and never resale or redistribution of the asset. `cc_zero` is unrestricted.

## What it returns

Per candidate: what it is, the source and licence, format and rough triangles, import notes, and one line on why it fits.

Then a clear recommendation. When nothing fits it says **"nothing clean found"** and names the next route:

- a hard-surface or turned object goes to [blender-modeler](blender-modeler.md),
- anything that needs sculpting goes to image-to-3D.

For a pick that is usable as it is, it copies the file to the delivery folder, measures it with `model_gate.py` and writes its sidecar `<stem>.model.json`. See [gates](../tools/gates.md).

For a pick that needs work first (a GLB, several models in one file, wrong size, over budget, no joint empties on something that attaches), it says what is needed and who does it: [blender-modeler](blender-modeler.md) for conversion, splits, rescales and joints, [blender-optimizer](blender-optimizer.md) for decimation. They write the sidecar.

Every delivered file is reported as "unreviewed: awaiting asset-reviewer". Textures, materials, HDRIs and audio do not pass the model gate.

## What it never does

- Never models. Never edits Unity scenes.
- Never offers a candidate that contradicts an owner decision.
- Never pads a weak result to look complete.
- Never treats a pick as an asset. Nothing is imported or placed before the [asset-reviewer](asset-reviewer.md) returns SHIP IT on the file.

Source: `agents/asset-finder.md`.
