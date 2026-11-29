---
title: After a scoped Bakery bake, saving comes before any OpenScene; Reflections() resets reflection intensity
topic: lighting-baking
tags: [bakery, rows, openscene, reflection intensity, ftraceLightmaps, scoped bake]
summary: The rows written after a scoped bake live only in the open scene; opening another scene (LV copy) discards them and Bakery's storage maps come back wrong. TropicalWorldBake.Reflections() also sets RenderSettings.reflectionIntensity to 1.
---

**Symptoms (Crescent Lagoon, 2026-11-27).** (1) After the rows write and an unsaved `OpenScene(copy)` for the Light Volume redo, the reopened scene had `!ftraceLightmaps.maps` = 4 entries in the wrong order, bakedIDs pointing at other groups' maps, and `LightmapSettings.lightmaps` empty. (2) After `Reflections()` the whole jungle looked washed out and plants flat blue-grey.

**Cause.** (1) Bakery's end-of-bake state (remapped ids, merged maps, row offsets) exists only in memory; the on-disk scene was saved at bake start. (2) `Reflections()` assigns `RenderSettings.reflectionIntensity = 1f`; the world value is 0.5.

**Fix / rule.**
- Dump the captured rows (`ftRenderLightmap.penthouseNewRenderers/MapNames/ScaleOffsets`, still alive after the bake) to a TSV, write rows, then SAVE the scene before opening the LV copy.
- If it already happened: rebuild `st.maps` in the HEAD order (Props, Props2, Trees, Terrain, Cave, Hideout), set every `bakedIDs[i]`, `bakedScaleOffset[i]` and `renderer.lightmapIndex` from the TSV map names, `ftLightmaps.RefreshFull()`, save (`Design/world/Tropical/dusk1127/bake/fixmaps.py`).
- After `Reflections()` set `RenderSettings.reflectionIntensity` back to 0.5 and re-save.
- Run the LV redo and probes only when `verify_cs` says 6 lightmaps; probes baked while `LightmapSettings.lightmaps` is empty capture an unlit scene.
- A 9545-renderer lightmap-only swap makes the restore script exceed the 50k-character MCP limit: swap one root at a time, and after a failed restore reload the scene without saving.
