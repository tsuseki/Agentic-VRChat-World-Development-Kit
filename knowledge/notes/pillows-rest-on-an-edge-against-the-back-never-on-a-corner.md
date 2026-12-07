---
title: Pillows rest on an edge against the back, never on a corner, and need a measured check
topic: placement-layout-design
tags: [pillow, cushion, bolster, soft goods, sofa, bed, dressing, rotation, corner rest, hover, review]
summary: Scripted or random rotations stood square pillows on one corner, upright mid-seat or hovering, and room-wide review shots passed them; seat each on one edge leaning on the backrest, measure the rest pose, and review close-ups.
---
**Symptom:** In one world, across several rounds of in-game and editor findings: a zig-zag pillow
standing mid-seat; pillows hovering above seats; stiff upright bed pillows and sausage bolsters
dropped on beds; square pillows balanced upright on one corner like diamonds, tilted off the seat
and away from the sofa back. The last case had passed the dressing review with SHIP IT.

**Cause:** Two together.
1. **Poses came from code, not from how a pillow rests.** Rotations were scripted (a fixed Euler
   tilt) or randomised per axis, then the pillow was seated by its lowest vertex. A random roll
   about the face normal turns a square pillow into a diamond whose lowest point is one corner;
   seating by the lowest vertex then makes that corner touch the seat, so every "on its surface"
   number reads fine.
2. **Nothing measured the rest pose, and the review looked from too far.** ContactSweep reports
   the gap under the lowest points: a corner touching the seat is in contact. The reviewer judged
   room-wide shots, where a 45 cm pillow is a few pixels.

**Fix / rule:** A square, lumbar or throw pillow rests on one flat edge with its back face leaning
on the backrest at 15–25° from vertical, in the arm-back corners, or lies flat on a seat, arm,
mattress or floor; on beds it lies on the mattress or leans on the headboard; a bolster lies along
a back or arm. It touches its support and its back (gap ≤ 1 cm, no penetration), never on a corner,
upright in the open or hovering; yaw and roll vary by a few degrees and no two are identical copies.
Owning rules: `.omp/agents/world-builder.md` "Build-out (C.1)" and the `dressing-reviewer` checklist.
Tools: `PillowSnap` seats one pillow on its sofa, `PillowRestCheck` measures every soft good
(`.omp/docs/unity-tools.md`; staged in `.omp/staging/pillow-rest-check/` until compiled into the
package).

**Verify:**
- `PillowRestCheck` on the area: no `CORNER_REST` (the points within 1 cm of the lowest vertex span
  under 15 % of the pillow's width across its face), `HOVER`, `PENETRATION` or `NO_BACK` (upright with
  nothing within 2 cm behind it). Its positive controls: a cube pillow balanced on a corner is
  flagged, the same cube leaning on one edge passes.
- Per pillow, a close-up from eye height about 1.5 m in front of the seat and a side view level with
  the seat along the backrest, opened and looked at: an edge on the seat, the back face on the back.

**Pitfalls:** Lowest-vertex seating can never fail, so it hides corner rests; a perfectly vertical
pillow against the back passes contact but reads stiff (lean it 15–25°); a group transform named
`Cushions` is not one cushion (name each pillow).

**Related:** `drape-cloth-by-simulation-on-the-real-support.md` (throws and blankets are draped, not
posed), `assert-placed-props-stay-on-their-surface.md`.
