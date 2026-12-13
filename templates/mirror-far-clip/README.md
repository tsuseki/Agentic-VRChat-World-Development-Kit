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
| `_1_Scrub` | 2498 | whole screen: a stencil byte that already equals 173 (an avatar's own value) becomes 172, so only Mark's pixels hold 173 |
| `_2_Mark` | 2499 | where the sheet is still the front-most surface, writes the whole stencil byte as the sentinel 173 |
| `_3_Open` | 2500 | where the stencil byte equals 173 on all 8 bits, pushes depth to the far end and zeroes the stencil, so the skybox drawn next fills them |
| `_4_MaskAgain` | 2501 | the sheet again, so transparent things beyond stay hidden |

The Scrub, Mark and Open stages are not optional. A plain depth-only quad hides what is behind it, but the
skybox is depth-tested too and is not redrawn there: the last frame's pixels stay and smear as the head
moves.

## Limits

- Up to v1 the stages used one stencil bit (64) and four materials. Avatars whose stencil ref has that
  bit set (lilToon face/hair stencils, e.g. the Salt avatar's face at ref 86) had those pixels opened to
  the sky: the face vanished in mirrors. Now the sentinel is a full byte (173) matched on all 8 bits and
  Scrub first moves any 173 already on screen to 172, so no avatar stencil value can get pixels cut. The
  one side effect, in mirrors only: an avatar whose own stencil value is exactly 173 reads 172 in
  queues after 2498 (its stencil trick may misdraw there; nothing is erased). Running Add To Scene on a
  v1 install renames the old materials in place and adds Scrub.
- An opaque material with render queue 2498 to 2500 in front of the sheet would be painted over by the
  sky; none is known on avatars. A material in front of open sky (nothing within the far clip behind
  it) that draws before queue 2500 without writing depth is painted over by the sky, as in any Unity
  camera without this kit.
- It makes the mirror match the direct view. It does not hide anything from the direct view.
- Checked: desktop client with Show World on and off (second player at 55 m hidden at far clip 50 m),
  and in VR in the personal mirror by a world owner. Not checked: Quest/Android, a far clip changed
  while a mirror is open.

## Verify in a world

Two Build & Test clients: observer with the personal mirror open and turned a few degrees, subject
beyond the far clip. With the `MirrorFarClip` object disabled the subject is in the mirror (this is the
positive control); enabled, it is gone and the sky behind is clean while turning the head. Repeat with
Settings > Mirrors > Show World off.
