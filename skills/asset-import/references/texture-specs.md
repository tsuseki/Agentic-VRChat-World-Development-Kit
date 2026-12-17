# Texture specs at import

Every model that enters a world has its texture maps checked against what it is and how close
players get, **before** it is imported, whatever the source: packs, free sites (Poly Haven,
ambientCG, Sketchfab), image-to-3D, Blender exports, store packs. Out-of-spec maps are resized or
dropped before the model goes to the model gate; they are not left for a later performance pass.

One world's hidden rooms once came in with dozens of 4K normal maps and 4K metal/smoothness maps on
wood, cloth and rope. They took about 60 % of the world's download, and nothing had flagged them
because no gate looked at map sizes.

## Size per map kind

Closest view is `min_view_m` from the model's sidecar (0.5 m when omitted). "Largest side" is the
model's largest real dimension.

| Map | Small prop (largest side ≤ 1 m) | Furniture, medium prop (≤ 3 m) | Big surface seen up close (shell, floor, wall, terrain tile) | Only seen from ≥ 10 m |
|---|---|---|---|---|
| Albedo (base colour) | 512–1024 | 1024–2048 | 2048 (tiling) | 256–1024 |
| Normal | 512 | 1024 | 2048 at most | none, or 256 |
| Metallic / smoothness, mask | **none** unless the model has real metal (scalar values instead); ≤ 512 when it has | none / ≤ 1024 for mixed metal parts | none / ≤ 1024 | none |
| Ambient occlusion | baked into the albedo or dropped | same | same | dropped |
| Height / displacement, roughness-only, specular-only | dropped (Built-in Standard doesn't use them; roughness is converted into the smoothness alpha only when a metal map is kept) | same | same | same |
| Emission | only on lamps and screens; ≤ 512 | ≤ 1024 | — | — |

- **4096 is never imported** on a model. The exceptions are the world's skybox (its own rule), lightmaps and
  Light Volume atlases. A print or label that must stay readable may be 4096 only if the density
  check below proves it is needed at its closest view; declare that in the sidecar under
  `texture_exceptions` with the reason.
- **Metal maps belong to metal only.** For wood, cloth, rope, leather, stone, earth, plaster,
  paper, plastic and plants, use metallic 0 and one smoothness value matched to the map's average,
  and delete the map. Keep a map only where metal and non-metal mix on one texture. Then declare
  `"metal_parts": true` in the sidecar.
- **Density check** (decides between the low and high end of each cell): a texture needs about
  `940 / min_view_m` px per metre on screen at 1440p. A map whose density on the model is more than
  twice that is oversized; take it down a step.
- Free-site downloads: take the 1K or 2K variant at the source, never the 4K "to be safe".
- Image-to-3D and Blender bakes: bake at the size from the table, not at the tool's default 4096.

## Import settings that go with it

Importer Max Size is set to the size in the table, never left at the default 2048 or the source size.
Compression is on (DXT/BC, crunched where the look holds). Normal maps are imported as Normal map,
and masks with sRGB off.

## The check

`python .omp/skills/asset-import/scripts/texture_specs.py <model.fbx>...` reads the textures next to
each model (its folder and a `textures/` subfolder) and the sidecar. It prints each map's kind,
size, estimated VRAM and verdict, and exits 1 when any map is a blocker:
- any map above 2048 without a `texture_exceptions` entry;
- a normal map above 1024 on a model whose largest side is under 2 m;
- a metallic/smoothness or mask map without `"metal_parts": true`;
- a height, displacement, roughness-only or specular-only map shipped with the model.

It reports as should-fix:
- an albedo above twice the density the closest view needs;
- a separate AO map.

The deliverer runs it and fixes what it flags before handing the model to the asset-reviewer, and the asset-reviewer reruns it (criterion 7).
