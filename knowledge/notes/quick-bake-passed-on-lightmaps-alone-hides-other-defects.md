---
title: A quick test bake passed on "no black, no leaks" hides every defect that is not in the lightmaps
topic: lighting-baking
tags: [quick bake, test bake, look check, post-bake sequence, Light Volumes, partial bake, workflow]
summary: A quick bake checked only for black patches and light leaks let white Light-Volume-lit props and darkened picture canvases through to the slow bake; run the whole post-bake sequence on the quick bake and look at one of every surface kind per baked area plus every unbaked area, as same-camera pairs, before any slow bake.
sources: in-house
---
**Symptom.** A 10-minute quick bake of one building was checked on a hallway sheet and six wide room shots for black
patches and light leaks, called clean by the builder and by the agent directing it, and followed at once by the
full-quality bake. After that bake and its post-bake steps, in the editor:
- Light-Volume-lit props (a sculpture, a bowl, books) rendered full-bright white; the volume atlas file had grown from
  20 MB to 43 MB;
- one picture canvas was covered in blocky lightmap rectangles, then very dark;
- the other picture canvases of the building were darker than before.

None of the three is a black patch or a leak in a lightmap.

**Cause.** The quick bake was used as a lightmap check, not as a check of the result:
1. The look list held lightmap defects only. Light-Volume-lit props, pictures, lamps, reflections and the areas that
   were not baked were on no list, and wide room shots do not show them.
2. The post-bake steps (volume atlas, light-probe repair, reflection probes) ran only after the slow bake, so whatever
   they break could not show on the quick one.
3. The frames were judged alone. Without the same camera on the last accepted bake, "darker than before" cannot be seen.
4. The second looker opened the same sheets with the same list, so the second look added nothing.

**Fix / rule.**
- After every quick bake run the whole post-bake sequence, exactly as after a slow bake.
- Before the bake, shoot a fixed pose list on the last accepted bake: per baked area one pose per surface kind
  (lightmapped shell, lightmapped furniture, Light-Volume-lit static props, pickups and other dynamic objects, pictures
  and screens head-on, lamps with their pools, glass and glossy surfaces at a grazing angle, plants and soft goods,
  water, doorways to other areas), and per area outside the bake its entrance view, one Light-Volume-lit prop, one
  glossy surface and one picture.
- Re-shoot it after the quick bake and open every pair. Light-Volume-lit kinds also in play mode. A frame fails when it
  looks wrong for what it is, or differs from its baseline by anything but the change being baked. Grain, soft blotches
  and soft shadow edges are the only artefacts a quick bake excuses.
- A failure means fix and quick-bake again, 10 minutes at most each, until everything looks all right. Only then the
  slow bake, followed by the same sequence and the same look.
- A bake of one area also proves the rest unchanged: other groups' lightmap files, the volume textures and atlas, and
  the light-probe asset byte-identical; the outside poses opened as pairs.

**Verify.** The bake report carries the pose list, one pair sheet per area, the outside-scope sheet, the play-mode
sheet and a table of area × kind → frame and what was seen; a kind that is present and has no frame is "not looked
at". `python .omp/scripts/bake_fingerprint.py compare` lists what the bake rewrote and flags an atlas that changed
size, lightmaps outside the baked groups that changed, and reflection probes older than the lightmaps.

**Related.** [bake-post-bake-sequence-in-order](bake-post-bake-sequence-in-order.md),
[lv-volumes-must-follow-moved-rooms](lv-volumes-must-follow-moved-rooms.md),
[captures-after-a-bake-or-reimport-read-stale-editor-state](captures-after-a-bake-or-reimport-read-stale-editor-state.md).
