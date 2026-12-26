---
title: Check far-LOD attachment against LOD0 in both directions
topic: geometry-meshes-uvs
tags: [LOD, trees, attachment, bark simplification, model gate, normals]
summary: Compare every far level with LOD0 for foliage without wood, wood ends without foliage, reversed corner normals and trunk light steps; triangle counts, silhouettes and a one-way gap check pass all four faults.
---

**Symptom.** Far levels of a plant pack passed the model gate, then a side-by-side LOD picture
showed leaf strips floating beside straight bare stems. A sweep of the whole pack found the same
class of fault in more families: leaf heads above bare stubs, crown pads with no branch, bare
limb spikes against the sky.

**Cause.** Leaves keep their LOD0 position while the wood under them is simplified:

- Far stem rings placed between LOD0's bends cut the curve: 64-72 % of leaf strips sat more than
  2 cm off the stem, 17 cm at worst.
- Ring thinning flattens or drops the last ring: branches ended up to 34 cm short of their heads.
- Dropped side limbs leave their pads behind: 1.6 m to the nearest wood against 0.27 m in LOD0.
- A ring 1-4 cm from its neighbour folds the tube, so corner normals point backwards (-1.00) and
  the limb lights from the wrong side.
- A limb base that sticks out of a coarser trunk shows as a hard light/dark step.

**Fix / rule.**

- Put far rings on LOD0 rings, chosen at the strongest bends, and keep the tip ring on LOD0's tip.
- Keep a minimum ring distance (0.75 x the radius).
- Restore only the limb that leads to a loose pad, as a 3-sided tube on LOD0's course.

**Verify.** On the packed far file, per level, relative to LOD0:

1. Foliage to nearest wood: median, 90 %, max. Dropped twigs make this large on dense crowns, so
   look at the outliers and don't fail on the number alone.
2. Wood ends to nearest foliage. A pads-only check passed limbs that ended as bare spikes.
3. Triangles whose corner normals point against their own face.
4. Bark shading from eight sides and three sun directions, for steps LOD0 doesn't have.

Render the outliers at the switch distance at 1x and 2x from the worst direction, then repeat
those views in Unity with the shipped material: it showed two spikes the software renders missed.
Run each check on the faulty file too; it has to find the known fault.
