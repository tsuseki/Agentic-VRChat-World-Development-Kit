---
title: Editor captures taken after a bake or a texture reimport read stale lighting state
topic: agent-workflow-verification
tags: [capture, reflection intensity, light volumes, UpdateVolumes, aspect, LockReloadAssemblies, bake, regression proof]
summary: After a bake with a scratch-scene copy the open editor keeps a stale environment-reflection binding (frames 3-10 grey levels too dark), and every texture reimport resets the Light Volume globals; re-bind both and reset the capture camera's aspect before any before/after frame, and release every reload lock a job took.
sources: in-house
---

**Symptom.** After a scoped room bake (lightmaps, probes, Light Volumes rendered in a copy of the
scene) a builder compared three views of the untouched outdoor area with older frames and measured
them about 3.6 grey levels darker; a reviewer's first re-shots were 3 to 10 levels darker (interior
−10, loungers −4.6, mostly lost blue). The lightmap files were byte-identical, so nothing explained
it. Separately, after raising texture import sizes, Light-Volume-lit surfaces rendered at the wrong
brightness, which looked like a compression side effect. Later a reviewer could not enter play mode:
the request waited 120 s.

**Cause.** Four pieces of editor-session state, none of them in the saved scene:

1. **Environment reflection binding.** After the bake and the copy-scene round trip the open scene
   kept a stale environment-reflection binding. A scene reload re-binds it, so the saved scene and a
   build are fine; only captures in that session are too dark.
2. **Light Volume globals.** Every texture reimport resets the Light Volume shader globals. LV-lit
   renderers then shade wrong until the manager pushes them again.
3. **Capture camera aspect.** A capture tool that renders to a non-16:9 target leaves the reused
   capture camera's `aspect` set (1.41 here); later frames are squeezed.
4. **Reload lock.** `EditorApplication.LockReloadAssemblies()` is counted. A job that locks more
   often than it unlocks (5 times here) leaves `isCompiling` true with a compile requested but never
   run; play mode waits on that compile forever.

**Fix / rule.** Before the first frame of any before/after or review capture, in this order:

- Re-set `RenderSettings.reflectionIntensity` to its own value (or reload the scene). The scene
  stays not dirty.
- Call the Light Volume manager's `UpdateVolumes()` after any texture reimport (or capture in play
  mode).
- `camera.ResetAspect()` on the capture camera before every render.
- A job that locks reloads unlocks in a `finally`, then loops `UnlockReloadAssemblies()` until
  `EditorApplication.CanReloadAssemblies()` is true, and reads the console for `error CS` once the
  queued compile has run.
- Take the "before" frames of every area a job must not change **before** the job starts, with the
  same rig. Older frames from another session or commit are not a baseline.

**Verify.** Re-shoot the same poses after the re-bind: 13 views matched the pre-bake frames within
±0.1 grey (water +0.7 and +1.1 from moving waves); pixels more than 8 levels apart sat only on
wind-moved crowns and water. Diagnose a stuck compile with `CanReloadAssemblies()` false while no
compilation task is running.

**Pitfalls.** Editor captures force anisotropic filtering on, so an anisotropic-level fix shows
only with the shipped quality setting or in a build. A texel-density figure taken as UV area over
world area is inflated by a few stretched triangles (13.97 px/cm reported, 1.68 real): use the
per-triangle median.

**Related.** `bakery-scene-reopen-loses-unsaved-rows-and-reflections-reset-intensity.md`,
`lightvolume-component-repushes-intensity.md`.
