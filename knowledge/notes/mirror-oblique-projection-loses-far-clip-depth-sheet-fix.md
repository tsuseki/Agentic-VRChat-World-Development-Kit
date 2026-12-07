---
title: Mirrors lose the far clip when viewed off-axis; a mirror-only depth sheet at the far distance restores it
topic: vrchat-sdk-upload-components
tags: [mirror, personal mirror, far clip, oblique projection, CalculateObliqueMatrix, Player layer, private rooms, teleport islands, stencil, hall of mirrors]
summary: A VRChat mirror camera's oblique near plane destroys its far plane a few degrees off the mirror normal, so mirrors show players at any distance; a depth-only sheet at _ProjectionParams.z drawn only in mirror cameras, with a stencil step that re-opens the sky, puts the far clip back without anything visible.
---

**Symptom.** A world with a 50 m far clip hides distant rooms in the direct view, yet visitors see
the players in them in their personal mirror, also with "Show World" off. A quick test "works":
looking straight at the mirror it stops at the far clip.

**Measured (far clip 50 m, labelled panes at 10 to 1200 m).**
- Editor, SDK mirror: 0 degrees off the mirror normal, last pane 45 m; 1 degree pitch, 55 m;
  3 degrees pitch, 150 m and more; 5 degrees yaw, 300 m and more.
- Desktop client, personal mirror: straight, 45 m; a slight mouse move, panes to 1200 m. A second
  player at 55 m, not drawn directly, is drawn in the mirror. Same with Show World off.
- A shader printing the rendering camera's values inside the personal mirror: `_ProjectionParams.z`
  = 50.000 (correct), projection m20 = 0.126 and m21 = 0.165 (both 0 for any ordinary perspective
  projection): an oblique near plane.

**Cause.** The mirror camera's projection comes from `Camera.CalculateObliqueMatrix`, which rewrites
the projection's depth row so the near plane lies on the mirror. The far plane is defined by the same
row and becomes a leftover plane through the line where the mirror plane meets the camera's z = 0
plane. Parallel mirror: it stays at far. Computed for far 50 m and a mirror 2.5 m ahead: turned
sideways 1 degree it cuts at 78 m straight ahead, from about 2 degrees never; tilted up or down it
moves out more slowly (63 m at 1 degree, 127 m at 3). Rendering and culling both use it. Layer cull
distances on the mirror camera do not help (tested). Udon cannot reach mirror cameras.

**Client-side fix (only VRChat can apply it).** One line added after the oblique projection and the
reflected view matrix are assigned, before `Render()`: `mirrorCam.cullingMatrix = eyeProjection *
mirrorCam.worldToCameraMatrix;` (`eyeProjection` = the projection before the oblique step). It culls
whole objects, so one that straddles the far clip is still drawn in full. Tested on the SDK mirror in
the editor with one camera (cut at 45 m in every pose); not tested in the client or in VR.

**Fix / rule.** Install `.omp/templates/mirror-far-clip/` (one object on the Player layer, four
materials of one shader): a depth-only sheet placed in the vertex shader at view depth
`_ProjectionParams.z`, drawn only when `_VRChatMirrorMode > 0`, queue 900; then stencil-mark the
pixels where the sheet is still front-most (queue 2499), push their depth to the far end and clear
the mark (queue 2500) so the skybox fills them, and draw the sheet once more at 2501 for transparent
objects.

**Verify.** Two clients, mirror turned a few degrees, subject beyond the far clip: present with the
object disabled (positive control), absent with it enabled, sky clean while the view moves, in both
Show World modes.

**Pitfalls.**
- A plain depth-only quad without the re-open step leaves a hall-of-mirrors smear: the skybox is
  depth-tested and is not redrawn behind the quad, so old pixels stay and trail as the head moves.
  A static screenshot hides it; turn the view.
- Testing a mirror head-on proves nothing; always test tilted.
- Clients can only shorten the clip planes a world sets (reported by a world owner, not measured);
  the sheet follows the value the mirror camera actually has.
- Checked on desktop and, by a world owner, in VR in the personal mirror. Android untested.
- Stencil bit 64 is taken inside mirror cameras; a shader using the same bit can show through or be
  cut in mirrors.

- VRChat closed the bug report on 2026-12-07 as a known downside of oblique projections that will not
  change by default ("would constitute a breaking change"). The world-side sheet is the lasting fix;
  do not wait for a client change.

**Related.** `personal-mirror-players-only-still-draws-player-layer.md` (the older sky-wall
workaround, which shows as a patch in players-only mirrors; this replaces it).
