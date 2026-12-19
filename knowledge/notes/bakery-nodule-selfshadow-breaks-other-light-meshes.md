---
title: Bakery selfShadow on one BakeryLightMesh can break every other area light in the same bake
topic: lighting-baking
tags: [bakery, BakeryLightMesh, selfShadow, light mesh, dark patches]
summary: Turning selfShadow on for some BakeryLightMesh emitters can leave the pools of unrelated light meshes in the same bake with random dark and hot texels; keep selfShadow off or bake those emitters separately.
sources: in-house
---
# Bakery: selfShadow on one BakeryLightMesh can break every other area light's pool in the same bake
Seen in BoothAssets/Tropical r14: turning `selfShadow` on for 8 cave nodule light meshes made the Terrain lightmap pools of unrelated tree-bulb light meshes come out with random 10 cm dark and hot texels (ring of "square chips"). Bisect: Terrain-only bake (selectedOnly, ~260 s) of the r13 scene smooth, r14 scene chips, r14 scene with only those selfShadow flags off smooth. Not caused by Denoise, GI samples, tree shadow casting or ContributeGI. Rule: keep selfShadow off on light meshes in a scene that is baked for other groups, or toggle it only for the group that needs it. Check a bake by rasterising the lightmap luminance top-down through the triangle UVs and counting texels < 0.05 next to the emitter.
