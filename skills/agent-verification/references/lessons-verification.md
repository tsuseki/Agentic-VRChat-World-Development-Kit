# Verification lessons

Capture and image-checking lessons for builders and reviewers. Distilled from the knowledge notes for this topic (the older ones are compiled into `SKILL.md` itself); grep .omp/knowledge/notes/ for the evidence.

- **Settle the LOD cross-fade before every compared capture: duration 0.001, render each pose twice, restore** — the first render after a camera jump catches dithered or mixed LOD levels and shows up as false A/B diffs.
- **Check a "leaf halo" at 1:1, in nearest-neighbour crops and against a magenta sky before touching textures** — the image viewer's downscale painted a pale net that no texture or shader variant changed.
- **Find re-shoot cameras by rendering each stored camera with the changed asset's renderers on vs off** — eyeballing misses background appearances and re-rendering everything is slow; inspect masks for water and glitter.
- **Copy a regenerated image to a new name before reading it** — reading it at the same path can show the previous version.
- **Concept art binds what is in each area (structure and object types, signature pieces), not only its feel; build each area from its picked image, and have reviewers check content match and that areas don't read the same** — a feel-only image rule plus a one-kit, metric-driven generator made seven themed floors identical and still passed review.
- **Detect a player a few pixels tall from ~10-frame medians per state, mask every pixel that moves in either set, park the absent subject out of sight, and accept only hits at the geometrically predicted spot** — a two-frame noise map passed the observer's own idle sway off as a positive control twice.
- **Sweep and count temporary rigs with `Resources.FindObjectsOfTypeAll` (non-persistent, DontSave or scene-less), and run the hidden realtime-light count before the first capture of every round** — `FindObjectsOfType` skips `HideFlags.DontSave` objects, so a leaked 97-light preview rig passed every sweep and "0 realtime lights" audit while lighting every editor capture (54 % of pixels changed).
