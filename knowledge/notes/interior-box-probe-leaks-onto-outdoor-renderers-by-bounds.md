---
title: An interior box reflection probe leaks onto outdoor renderers whose bounds touch it
topic: probes-reflection-and-light
tags: [reflection probes, probe anchor, box projection, vegetation, ground cells, recurring]
summary: Unity blends reflection probes by renderer BOUNDS, so a warm interior box probe tints a big outdoor bush or lawn cell that merely touches its box; anchor outdoor renderers to a point outside every probe box (sky only, like their neighbours) and re-apply the anchor on every scene save, because rebuilt planting comes back unanchored.
---
**Symptom:** a 10 m bush and the lawn beside a lit bar pavilion rendered flat orange from every LOD, at dusk, in the
editor and in game. Re-baking and fixing lightmap bindings never cured it for long; it came back after rebuilds.

**Cause:** the bar's box reflection probe (interior, warm pendants) has a box that reaches a few metres past the
pavilion. Unity picks a renderer's reflection probes from its bounds (`GetClosestReflectionProbes`), so every outdoor
renderer whose bounds touch that box got the orange interior cube, with box projection, over its whole surface. The
leaf/grass shaders show the specular cube strongly. Tree, ground-cover and ground-cell rebuilds create renderers with
`BlendProbes` and no `probeAnchor`, which is why every manual fix was lost. Lightmap data was innocent.

**Fix / rule:** decisive A/B first: swap all `LightmapSettings.lightmaps` to black for one render (orange stays → not
the lightmap) and set the renderer's `reflectionProbeUsage = Off` for one render (orange gone → probe). Then anchor
every renderer that touches an interior probe box but does not belong to it (bounds centre outside the box, or any
planting) to an empty anchor transform outside every probe box (`Anchor_SkyOnly`), so they get the same default sky reflection as their neighbours. Not to another box probe: anchoring to the outdoor area probe made those lawn cells grey beside the green unanchored ones. Make it a scene-save hook (`EditorSceneManager.sceneSaving`)
so rebuilds can't bring it back; the ground-cell builder groups clumps by their blended probes, so anchoring the source
clumps also keeps future cells off the interior probe.

**Verify:** the check reports N leaking renderers before (positive control) and 0 after; same-camera before/after at
the user's pose; the check still reads 0 after saving and reopening the scene.
