---
title: After a world bake, run the post-bake steps in one fixed order
topic: lighting-baking
tags: [post-bake, reflection probes, bindings, verification, ftGlobalStorage]
summary: Wait for Bakery's finished line, settle Light Volumes and light probes, re-bake reflection probes, restore the shared global storage, run the world's bake-dependent rebuilds, verify counts and bindings, then do a guarded save; skipping or reordering steps ships stale probes or broken bindings.
---
**Symptom:** the separate post-bake rules existed, but bakes were saved with stale reflection probes, a modified
project-wide Bakery storage file, or derived data (probe-SH tables, probes-off lever) from the previous bake.

**Fix / rule (in this order):**
1. Wait for the bake to really finish ("Finished rendering" in the log / `bakeInProgress` false and the active scene
   back from `_tempScene`), lightmap files newer than the launch.
2. Light Volumes and light probes, whatever the bake wrote or invalidated: the volume atlas packed once from this
   render's volumes, or after a selected-groups render the volume textures and atlas restored from the last full
   render and hash-verified; the light-probe pass or repair the world uses, verified at differently lit spots.
3. Reflection probes (cube and box), rendered last of the baked data, probe file mtimes newer than the lightmaps.
4. Restore the project-wide Bakery storage if version control tracks it (`git restore -- Assets/Bakery/ftGlobalStorage.asset`)
   unless the change was intended.
5. World-specific re-samples that copy baked data: merged-cell SH tables, the lightmapped-renderers-probes-Off lever,
   any baked depth or AO lookups.
6. Verify: expected lightmap count; every lightmapped renderer has an index; 0 negative or non-finite scale-offsets;
   Light Volume count as planned, textures non-null and the atlas size against the last accepted bake; 0 non-Baked
   lights; renderers of re-imported prefabs bound.
7. Guarded save: active scene path is the world scene, play mode off, `MarkSceneDirty` then save; then commit.

The sequence is the same after a quick test bake and after a full-quality bake, and it ends with looking at the
result ([quick-bake-passed-on-lightmaps-alone-hides-other-defects](quick-bake-passed-on-lightmaps-alone-hides-other-defects.md)).

**Verify:** keep the verify step's numbers in the bake report next to the lightmap and probe timestamps.
