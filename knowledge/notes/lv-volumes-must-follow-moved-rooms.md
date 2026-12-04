---
title: Light Volumes stay behind when rooms are moved, and their props then take the wrong light
topic: probes-reflection-and-light
tags: [VRC Light Volumes, moved rooms, teleport islands, coverage, atlas, bake]
summary: A Light Volume is its own scene object and does not follow the walls it was fitted to; after rooms, walls or islands are moved, resized, cut or added, re-fit and re-bake the volumes with the geometry and check that every Light-Volume-lit renderer lies inside a volume of its own area before any bake.
sources: in-house
---
**Symptom.** After a bake of one building, Light-Volume-lit props (a sculpture, a bowl, books) rendered full-bright
white beside correctly lit lightmapped furniture. The Light Volume atlas file had grown from 20 MB to 43 MB across the
bake. The lightmaps had no black patch and no leak, so a look at the lightmaps passed the bake.

**Cause.** Rooms had been moved since the volumes were laid out, and the volumes were not moved with them. A volume is
a GameObject with its own box; nothing ties it to the walls it was cropped to. After a move a prop sits outside its
room's volume, or inside a volume that was fitted to another place, and the next bake renders every volume where it
stands, not where its room now is. How the misplaced volumes led to the white props and to the doubled atlas was not
measured.

**Fix / rule.** Whenever a room, wall, island or shell part is moved, resized, cut or added, in the same pass:
- re-fit the volumes that light it to the new geometry, each cropped to its own room's walls; a new room gets a volume,
  a removed room loses its volume and that volume's hidden Bakery helper;
- re-bake them with the new geometry by a full render (a selected-groups render bakes no volume correctly) and let the
  atlas re-pack once;
- before any bake, check coverage both ways: every Light-Volume-lit renderer lies inside a baked volume of its own
  area or island, and no volume sits where its room no longer is;
- compare the atlas file's size and dimensions before and after every bake; a change of more than about 10 % with no
  volume added, removed or resized is explained before the next step.

**Verify.** `python .omp/scripts/bake_fingerprint.py compare` raises `LV_ATLAS_SIZE` on such a jump. The coverage
classes of `LightVolumeAudit` (`.omp/docs/unity-tools.md`) read 0 `OUTSIDE`, `FOREIGN` and `NO_ROOM`, after a positive
control (one volume shifted by its own size must trip them). In play mode a grey sphere on a Light Volume shader beside
a lightmapped neighbour stays within 0.5–2.0 of its luminance.

**Related.** [lv-check-coverage-over-the-walk-zone](lv-check-coverage-over-the-walk-zone.md),
[lv-volume-overhang-and-shadows-lift-red-black-banding](lv-volume-overhang-and-shadows-lift-red-black-banding.md),
[bakery-scoped-group-bake-rewrites-volumes-dark](bakery-scoped-group-bake-rewrites-volumes-dark.md).
