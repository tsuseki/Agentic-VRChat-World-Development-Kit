---
title: Reflection probes sample black in edit mode after a scripted OpenScene until one Play round-trip
topic: probes-reflection-and-light
tags: [reflection probe, OpenScene, edit mode, play mode, lighting data asset, mirrors black, verification]
summary: Right after EditorSceneManager.OpenScene from a script, every baked reflection probe samples black in edit-mode renders although bakedTexture and the LightingDataAsset are intact; entering Play once fixes it, so judge reflections only after a Play round-trip.
---
**Symptom:** After a scripted save + `EditorSceneManager.OpenScene`, every mirror and glossy surface bound to a baked reflection probe renders black in edit-mode captures and glass loses its reflection veil. A metallic test sphere bound to each probe (`probeAnchor` = the probe, `ReflectionProbeUsage.Simple`) reads 0 on all 63 probes. A reviewer flagged it as a probe-registration blocker.
**Cause:** Editor state, not data. `bakedTexture == texture` on every probe, the active `Lightmapping.lightingDataAsset` lists all probe `.exr` files as dependencies, and the cubemaps decode correctly. Repaints and `QueuePlayerLoopUpdate` ticks across several separate editor calls do not help. In Play mode the same sphere test reads the correct values (61/63; the 2 zero probes are sealed, unlit rooms), and edit mode after exiting Play matches Play.
**Fix / rule:**
- Before judging or capturing reflections, mirrors or glass in a freshly opened scene, enter Play once (about 30 s), exit, then capture; or capture in Play. Repeat after every reopen.
- Do not re-render or re-register probes for this symptom. Re-renders only help in-session and the black returns on the next scripted open.
**Verify:** Sphere test per probe in Play: non-zero on every probe that sees light. Black in Play is a real fault (e.g. `bakedTexture` null on reload, see Related).
**Related:** [baked-reflection-probe-lost-on-reload-with-bakery.md](baked-reflection-probe-lost-on-reload-with-bakery.md) is a different fault: `bakedTexture` itself is null after reload and Play is black too.
