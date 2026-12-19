---
title: Bakery reflection probes rendered during the bake post-stage break the lightmap binding
topic: lighting-baking
tags: [bakery, reflection probes, bakeInProgress, scripted bake, lightmap binding]
summary: Rendering reflection probes while Bakery still reports bakeInProgress leaves the scene grey and unbound; wait for the bake to finish, the world scene to be active again and the new lightmap file, then render probes.
sources: in-house
---
# Bakery: reflection probes called during the Render post-stage break the lightmap binding (2026-12-06, LagoonCave)
- Calling `ftRenderLightmap.RenderReflectionProbesButton` while `bakeInProgress` was still true (active scene empty / `_tempScene`)
  left the cave on a cold, unbound look (grey, ambient only) after the bake. Clean redo: wait for bakeInProgress false AND the
  active scene path back on the world scene AND a new `*_final.hdr` timestamp, then probes; the same pose then lit correctly
  (clean run is the evidence; the broken first run was not isolated by itself).
- The `delayCall` launch stays dormant in an unfocused editor; a direct `RenderButton` call from a short eval works and returns at once.
- Bakery probes in Custom mode: `bakedTexture` stays null, `customBakedTexture` is the one to check (fresh `ReflectionProbe-N.exr`).
- Cave QUICK (4 point-light volumes, ~8k tris/lights) took 1m24s to the lightmap file, peak total VRAM +2.6 GB over a 4.4 GB baseline.
