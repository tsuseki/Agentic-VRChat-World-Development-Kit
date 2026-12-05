# Mirror far clip (world-side workaround)

VRChat mirrors (the personal mirror and `VRC_MirrorReflection`) stop honouring the camera's far clip as
soon as the mirror is viewed a few degrees off its normal: they then draw objects and players at any
distance, also with "Show World" off. A world that hides rooms by distance leaks the players in them
into every visitor's personal mirror.

This kit puts the far clip back, for mirror cameras only: one invisible object, no script at runtime,
nothing visible added, see-through mirrors stay see-through.

## Why mirrors lose the far clip

A mirror camera uses an oblique near plane lying on the mirror surface (`Camera.CalculateObliqueMatrix`).
Near and far plane come from the same projection row; rewriting it for the near plane leaves a far plane
hinged on a line beside the camera. Turned sideways (far clip 50 m, mirror 2.5 m ahead) it cuts at 78 m
straight ahead at 1 degree and never from about 2 degrees; tilted up or down it moves out more slowly
(63 m at 1 degree, 127 m at 3). Culling uses the same matrix. The camera's far clip VALUE stays correct
(`_ProjectionParams.z`), which is what the shader uses. Udon has no access to mirror cameras, so a world
cannot fix the matrix itself.

What the client or SDK could do instead: one line ADDED after the oblique projection and the reflected
view matrix are assigned, before `Render()`: `mirrorCam.cullingMatrix = eyeProjection *
mirrorCam.worldToCameraMatrix;` with `eyeProjection` the projection before the oblique step. It culls
whole objects (one that straddles the far clip is still drawn in full); tested only on the SDK mirror in
the editor, single camera, not in the client or VR.

## Files

| Template | Copy to | What it is |
|---|---|---|
| `MirrorFarClip.shader.txt` | `<folder>/Shaders/MirrorFarClip.shader` | `AWDK/MirrorFarClip`: a depth-only sheet placed by the vertex shader at the mirror camera's far distance, drawn only when `_VRChatMirrorMode > 0` |
| `MirrorFarClipSetup.cs.txt` | `<folder>/Editor/MirrorFarClipSetup.cs` | editor menu `AWDK > Mirror Far Clip > Add To Scene`: builds the mesh, the four materials and the scene object |

## Install

1. Copy both files, let Unity compile, read the console for `error CS`.
2. Menu `AWDK > Mirror Far Clip > Add To Scene`. It creates one root object `MirrorFarClip` on the
   **Player** layer (layer 9, so players-only mirrors draw it too) with one quad mesh and four materials.
3. Leave it anywhere; its mesh bounds are huge, so it is never culled. No collider, no Udon.
4. Set the world's far clip (Reference Camera) to what the world needs; the sheet follows whatever far
   value the mirror camera ends up with, including a visitor's shorter setting.

## How the four materials work

| Material | Queue | Does |
|---|---|---|
| `_0_Mask` | 900 | writes depth at the far distance before anything else: opaque things beyond fail the depth test |
| `_1_Mark` | 2499 | where the sheet is still the front-most surface, sets stencil bit 64 |
| `_2_Open` | 2500 | on marked pixels pushes depth to the far end and clears the bit, so the skybox drawn next fills them |
| `_3_MaskAgain` | 2501 | the sheet again, so transparent things beyond stay hidden |

The Mark and Open stages are not optional. A plain depth-only quad hides what is behind it, but the
skybox is depth-tested too and is not redrawn there: the last frame's pixels stay and smear as the head
moves.

## Limits

- Stencil bit 64 is used in mirror cameras: a world or avatar shader using the same bit can show through
  or be cut in mirrors. An opaque material with render queue 2499 to 2500 in front of the sheet would be
  painted over by the sky; none is known on avatars.
- It makes the mirror match the direct view. It does not hide anything from the direct view.
- Checked: desktop client with Show World on and off (second player at 55 m hidden at far clip 50 m),
  and in VR in the personal mirror by a world owner. Not checked: Quest/Android, a far clip changed
  while a mirror is open.

## Sharing it outside the kit

For people without the kit, export a `.unitypackage` of the prefab, shader, mesh and four materials and
put a plain-text readme INSIDE the package next to the prefab: a readme that only sits beside the
package is lost as soon as the package is passed on.

## Verify in a world

Two Build & Test clients: observer with the personal mirror open and turned a few degrees, subject
beyond the far clip. With the `MirrorFarClip` object disabled the subject is in the mirror (this is the
positive control); enabled, it is gone and the sky behind is clean while turning the head. Repeat with
Settings > Mirrors > Show World off.
