---
name: image-to-3d-props
description: >-
  Make custom VRChat world props with image generation + image-to-3D (e.g. Tripo):
  grey-box at real dimensions, capture orthographic views, restyle the front with
  image-to-image, generate consistent multiview references, get human design approval,
  then generate, clean and convert in Blender, pass the model gate, import and place correctly.
  Use when no suitable existing asset is found and the object needs sculpting (animal, figure,
  statue, stuffed soft goods, rock, food, plant, knot) or is a hero prop made from references.
---

# Image-to-3D props for VRChat worlds

Single-view generation must infer hidden sides and loses detail. Consistent multiview
input with correct proportions gives much better results for furniture and hero props.
The blockout locks dimensions, image generation establishes style, and the 3D service
reconstructs.

**When to use it** (routing rule: `.omp/agents/blender-modeler.md` "What you model, and what you
never model"): anything that needs sculpting comes from here once `asset-finder` found nothing
clean ([worldbuilding-assets](../worldbuilding-assets/SKILL.md)); hard-surface and turned objects
go to `blender-modeler` instead.

For simple organic props (a rock, a plant, a cushion) skip straight to step 4 with a single
image or a text prompt; the full pipeline is for pieces where proportions and style matter.

A plush or fumo of a character or avatar has its own pipeline:
[fumo-plushie](../fumo-plushie/SKILL.md).

## 1. Blockout in Unity at reference-scale dimensions

Grey-box the prop at its **reference-scale dimensions**: real-world size ×k (k = 0.8,
fixed; props scale like everything else; check it beside a capsule at the WORLD.md reference, default 1.3 m eye) in a
scratch scene. Simple cubes/cylinders are enough — it only needs silhouette and
proportions. Remove primitive auto-colliders.

## 2. Capture four ortho-ish views

Screenshot the blockout from **front, left, back, right** with an orthographic or long-lens
camera, neutral plain background, no shadows, consistent camera scale. Save e.g.
`blockouts/<prop>_front.png`. Left/right are **subject-relative**.

## 3. Reference images (image-to-image)

1. **Front first:** image-to-image the front blockout into the target style. Prompt pattern:
   *"turn this grey blockout into a photorealistic <object>: <materials, details>. Keep the
   EXACT proportions and silhouette of the blockout. Straight-on front view, neutral
   light-grey studio background, soft even lighting."*
2. **Remaining views:** pass the **finished front image first** plus the blockout of the new
   angle: *"the same <object> as in the first image, now seen directly from the back,
   matching the second image's angle and proportions. Same materials, same lighting,
   neutral background."* Repeat for left/right so every view depicts the same object.
3. Lock pose, silhouette, scale, materials, colour blocks and asymmetry. One complete
   silhouette per file; no labels, contact sheets or cast shadows.
4. **Look at every image together before continuing** — if a view drifted (different object,
   wrong angle), regenerate it. Bad refs make bad meshes.

A reusable style block per world (one paragraph of materials/mood) keeps props consistent.

## 4. Human approval gate

A human approves the design (the reference set) **before** any paid 3D generation. Setup
or access checks do not authorize generation. Never purchase credits, upgrade a plan or
accept a charge without explicit authorization.

## 5. Generate the 3D model

- **Studio (web UI) and API billing are separate** on Tripo — subscription credits do not
  fund API calls and vice versa. Pick the route deliberately; check the current price of the
  operation in the official docs rather than hardcoding estimates.
- Multiview API input order is **[front, left, back, right]**; leave a missing side slot as an
  empty entry rather than shifting the others. Choose the model version explicitly for
  reproducibility.
- **Face limits:** world props ~2000–8000 faces; hero props up to ~20000 (with a low-poly
  topology mode where available). Set an overall triangle budget for all furniture in a room
  and stay within it.
- Submit once; on a timeout, find the existing task rather than resubmitting. Signed
  download URLs expire — re-query the task for a fresh URL instead of regenerating.
- Inspect the generated mesh from all sides; a preview image alone is not quality proof.
- Never print, paste or commit API keys, auth files, tokens or request headers. Keep any
  key in a gitignored local file read only by your wrapper script.
- **Clean UVs on every generated prop.** On Tripo, run Studio **Smart UV** on the chosen model before
  texturing it. The UVs that come with a Tripo texture are hundreds of tiny islands; Smart UV cuts a
  few large ones and leaves the mesh untouched. It removes the texture, so unwrap first, then
  texture. A model that is already textured or approved keeps its texture: unwrap the export,
  then bake the texture across with `.omp/skills/fumo-plushie/scripts/transfer_bake.py` (headless
  Studio run: `studio_smartuv_run.py`; steps and costs in the fumo-plushie skill, step 4).

Tripo also offers an official **DCC Bridge** that sends an already-generated Studio model to
an editor. It transfers; it is not a generation API. Send to **Blender only** (§6): a model sent
straight to Unity skips the model gate. It recognizes only the first launched instance, so
confirm the receiver. Keep **Generate Colliders = false**.

### Running it: the `image-to-3d` tool

Generate with `python .omp/scripts/tool.py image-to-3d` (`.omp/docs/tools.md`): `--image` for one
view, or `--front/--left/--back/--right` for multiview, `--faces` for the face limit, `--output
<prop>.glb`. The user's `.omp/local/tools.json` decides which service runs. Exit 4 means the
backend spends money: get the user's approval for this generation (the design approval of step 4
is not a spend approval unless they said so), then re-run with `--approve-spend`. Exit 3 hands the
step to you or the user. A printed task id lets `--resume` fetch a timed-out task without paying
again. Reference images come from the `image-gen` / `image-edit` tools. Face limits and low-poly
modes constrain geometry, not final rigging quality. Avatar clothing needs fitting and skinning on
a duplicate, not static lightmapping (`.omp/agents/blender-modeler.md` "Avatar work").

## 6. Clean in Blender, pass the model gate, then import

The generated GLB never goes into Unity. In headless Blender (`blender-modeler` for cleanup,
`blender-optimizer` for a heavy mesh):

1. **Clean:** weld, close holes, fix inside-out patches, delete loose shells, flatten the base.
   Messy topology: PyMeshLab cleanup, or AutoRemesher plus a texture re-bake (trial tools,
   `.omp/docs/mesh-tools.md`).
2. **Fix size, pivot and front in the file.** Generated models have centred pivots and an arbitrary
   forward axis. At identity rotation, scale per axis to the blockout's dimensions (scaling after
   rotation distorts the model), turn the front to Blender −Y, put the pivot at the base centre,
   apply transforms.
3. **UV2** for static lightmapped props: author it with xatlas in Blender (organic or multi-part
   props) and import with Generate Lightmap UVs off, or leave it to the Unity path in step 7.
4. **Joints:** add a `Joint_<name>` empty wherever the prop attaches to something.
5. **Export** one FBX plus PNG textures with the kit's export call (`blender-modeler` "Export for
   Unity"), write the sidecar `<stem>.model.json` and run `model_gate.py` on the export
   (`.omp/skills/asset-import/SKILL.md` "Model gate"). Bake textures at the sizes in
   `asset-import/references/texture-specs.md`, not the generator's 4096 default; drop the
   metallic/roughness maps on non-metal props; `texture_specs.py` must end `PASS`.
6. **Model gate:** the `asset-reviewer` judges the file; nothing is imported before its SHIP IT.
   Generated meshes fail most on melted or fused limbs and faces, holes, inside-out patches and
   blurry or light-baked textures. A failure cleanup cannot fix means regenerating from better
   references (a paid run needs the user's spend approval again), never a scene workaround.
7. **Import** after SHIP IT, through the editor bridge, by `asset-import` §1–§7:
   - Static lightmapped prop without UV2: duplicate the mesh, run
     `UnityEditor.Unwrapping.GenerateSecondaryUVSet(mesh)`, save it as a `.asset`, assign it to the
     MeshFilter. Verify a long unwrap actually completed before retrying.
   - Materials match the Built-in pipeline and the installed shaders; PBR maps may need manual
     setup; magenta = shader or pipeline mismatch. A prop that won't be lightmapped (moving, a
     pickup, or small with a UV2 that fails the audit) gets an LV-compatible material
     (`<name>_LV.mat`; `.omp/skills/lightmap-allocation/SKILL.md` §1).
   - Textures are compressed Unity texture assets
     ([vrchat-world-optimization](../vrchat-world-optimization/SKILL.md)).
   - No MeshCollider and no prop colliders; strip any imported seat stations.

## 7. Scale and place correctly

Size, pivot and front are fixed in the file (§6), so in the scene:

1. **Never scale per axis.** Apply only the world's uniform factor (furniture ×1, other props ×k).
2. **Rotate last**, to the desired facing.
3. **Position** by bounds: seat the object so `bounds.min.y` sits on the floor. Rounded bases may
   need a small sink after raycast seating.
4. **Confirm the forward axis with a screenshot** from a known camera angle.
5. Set appropriate static flags for unmoving props; after any lighting bake, bake
   reflection probes.

## 8. Review

A downloaded mesh is not yet a finished world prop. The file passes the `asset-reviewer` (§6);
the placed prop then passes the pipeline's stage reviewers (placement, then materials and
lighting in the scene). Report separately what was actually verified (references, approval,
generation, download, cleanup, model gate, import, UV2, placement).
