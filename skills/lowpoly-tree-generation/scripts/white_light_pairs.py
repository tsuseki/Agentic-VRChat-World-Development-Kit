# White-light renders of foliage the way SoftCrown lights it, with a known-bad and a known-good control (asset gate).
#
#   B="python .omp/scripts/tool.py blender"
#   $B --script .omp/skills/lowpoly-tree-generation/scripts/white_light_pairs.py -- --out <dir> \
#       --bad <SPEC> --good <SPEC> [--atlas <png>] [--leaf-u-max U] [--leaf-material S] [--object NAME] <SPEC> [...]
#   SPEC = <model.fbx|model.blend>[,atlas=<png>][,leaf_u_max=<U|all>][,object=<NAME>]  (per-model overrides of the
#   global options, e.g. a control on another atlas or layout).
#
# Why a custom shader: SoftCrown (`_UseMeshNormalsBothSides`) lights BOTH faces of a card with the imported mesh normal,
# so a leaf whose normal points at the ground is black from every side. Cycles' lights cannot reproduce that: its BSDFs
# turn the shading normal toward the viewer and reject light arriving from behind the geometric normal, so a down-normal
# leaf renders lit and an up-normal leaf seen from below renders black (an up-normal plane seen from below is 0 under a
# Diffuse BSDF with a sun from above). Principled/Diffuse renders are no evidence for leaf lighting. Every leaf material
# is replaced by an emission shader: albedo x (0.15 ambient + 0.85 max(N.L, 0)), N = the mesh corner normal on both
# faces (Cycles' Geometry normal x (1 - 2 Backfacing)), one white sun at 50 deg elevation from the camera side, no cast
# shadows (normal response only), cutout 0.45 on the atlas alpha, grey ground.
#
# Inputs: the models (FBX as Unity imports them, or .blend evaluated with modifiers) and the RGBA atlas each uses (FBX
# files carry no texture: pass --atlas or atlas=; a .blend's own image texture is used when none is given).
#   --bad   a known-bad control: the previous file of the same model, or any file with down-facing leaf normals.
#   --good  a known-good plant: a shipped plant whose leaf normals all point up (leaf_normals.py PASS).
#   Both are required; the run is only evidence when the bad control FAILs and the good control PASSes.
#   --leaf-u-max / --leaf-material / leaf_u_max=: which faces are leaves (as leaf_normals.py; default every face).
#   Bark faces are drawn (they hide leaves behind them) but are not counted.
#   --res (640), --samples (16) for the colour renders.
#
# Views per model: 4 sides (az 000/090/180/270 around Unity +Z, eye 1.3 m, at least 1.5 m away) and straight above.
# Outputs in --out:
#   <name>/<view>.png   colour renders;  sheet.png  one row per model, top bad control, then subjects, bottom good control
#   stats.json          per model and view: leaf_px, down_px (share of visible leaf pixels whose mesh normal points down:
#                       N.L < 0 under a sun at the zenith), unlit_sun (share with N.L <= 0.05 under the view's own sun),
#                       mean_luma (linear) of the colour render's leaf pixels
#   stdout: `WL <name> <view> {json}` per view, `WL_VERDICT <role> <name> <PASS|FAIL> worst down_px=<x> (<view>)` per
#           model, last line `WL_DONE controls=<OK|INVALID> fail=<n>`.
# Thresholds: a model FAILs when down_px > 0.001 (0.1 % of its visible leaf pixels, the render noise floor) in any view:
#   that is the leaf_normals.py blocker (a leaf normal pointing down) seen from a player's position. unlit_sun is for the
#   reviewer's eye (leaves on the far side of the sun fall to ambient in ordinary shading), not a verdict.
# Exit: 2 when the controls do not separate (bad PASS or good FAIL: the render cannot see the defect, nothing it shows
#   is evidence), 1 when any subject FAILs, 0 otherwise.
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

CUT = 0.45
DOWN_LIMIT = 0.001


def parse(argv):
    g = {"out": None, "bad": None, "good": None, "atlas": None, "u": None, "mat": None, "obj": None,
         "res": 640, "samples": 16, "subjects": []}
    it = iter(argv)
    for a in it:
        if a in ("--out", "--bad", "--good", "--atlas", "--leaf-material", "--object"):
            g[{"--leaf-material": "mat", "--object": "obj"}.get(a, a[2:])] = next(it)
        elif a == "--leaf-u-max":
            g["u"] = float(next(it))
        elif a in ("--res", "--samples"):
            g[a[2:]] = int(next(it))
        elif a.startswith("--"):
            sys.exit(f"white_light_pairs: unknown option {a}")
        else:
            g["subjects"].append(a)
    if not (g["out"] and g["bad"] and g["good"] and g["subjects"]):
        sys.exit("white_light_pairs: needs --out, --bad, --good and at least one model")
    return g


def spec(s, g, role):
    path, *kv = s.split(",")
    m = {"path": os.path.abspath(path), "atlas": g["atlas"], "u": g["u"], "mat": g["mat"], "obj": g["obj"], "role": role}
    for x in kv:
        k, v = x.split("=", 1)
        if k == "atlas":
            m["atlas"] = v
        elif k == "leaf_u_max":
            m["u"] = None if v == "all" else float(v)
        elif k == "object":
            m["obj"] = v
        else:
            sys.exit(f"white_light_pairs: unknown spec key {k}")
    stem = os.path.splitext(os.path.basename(path))[0] + (f"_{m['obj']}" if m["obj"] else "")
    m["name"] = f"{role}_{stem}" if role != "subject" else stem
    return m


def load(m):
    if m["path"].lower().endswith(".blend"):
        bpy.ops.wm.open_mainfile(filepath=m["path"])
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.fbx(filepath=m["path"])
    sc = bpy.context.scene
    for o in list(sc.objects):
        if o.type != 'MESH' or (m["obj"] and o.name != m["obj"]) or o.hide_render:
            bpy.data.objects.remove(o, do_unlink=True)
    meshes = [o for o in sc.objects if o.type == 'MESH']
    if not meshes:
        sys.exit(f"white_light_pairs: no mesh in {m['path']}")
    return sc, meshes


def build_material(mat, img, m):
    """Emission graph with three outputs: colour, encoded N.L (0.5 + 0.5 dot) and the leaf mask."""
    mat.use_nodes = True
    mat.use_backface_culling = False
    nt = mat.node_tree
    if img is None:
        img = next((n.image for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image), None)
        if img is None:
            sys.exit(f"white_light_pairs: no atlas for material {mat.name} of {m['path']} (pass --atlas or atlas=)")
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    L, N = nt.links.new, nt.nodes.new
    out = N("ShaderNodeOutputMaterial")
    uvn = N("ShaderNodeUVMap")
    ti = N("ShaderNodeTexImage"); ti.image = img; ti.interpolation = 'Closest'
    L(uvn.outputs[0], ti.inputs[0])
    gt = N("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = CUT
    L(ti.outputs["Alpha"], gt.inputs[0])
    geo = N("ShaderNodeNewGeometry")
    sg = N("ShaderNodeMath"); sg.operation = 'MULTIPLY_ADD'; sg.inputs[1].default_value = -2; sg.inputs[2].default_value = 1
    L(geo.outputs["Backfacing"], sg.inputs[0])
    nm = N("ShaderNodeVectorMath"); nm.operation = 'SCALE'
    L(geo.outputs["Normal"], nm.inputs[0]); L(sg.outputs[0], nm.inputs["Scale"])  # mesh normal on both faces
    lv = N("ShaderNodeCombineXYZ")
    dot = N("ShaderNodeVectorMath"); dot.operation = 'DOT_PRODUCT'
    L(nm.outputs[0], dot.inputs[0]); L(lv.outputs[0], dot.inputs[1])
    cl = N("ShaderNodeMath"); cl.operation = 'MAXIMUM'; cl.inputs[1].default_value = 0
    L(dot.outputs["Value"], cl.inputs[0])
    sh = N("ShaderNodeMath"); sh.operation = 'MULTIPLY_ADD'; sh.inputs[1].default_value = 0.85; sh.inputs[2].default_value = 0.15
    L(cl.outputs[0], sh.inputs[0])
    mc = N("ShaderNodeMix"); mc.data_type = 'RGBA'; mc.blend_type = 'MULTIPLY'; mc.inputs["Factor"].default_value = 1
    L(ti.outputs["Color"], mc.inputs[6]); L(sh.outputs[0], mc.inputs[7])
    e_col = N("ShaderNodeEmission"); L(mc.outputs[2], e_col.inputs["Color"])
    enc = N("ShaderNodeMath"); enc.operation = 'MULTIPLY_ADD'; enc.inputs[1].default_value = 0.5; enc.inputs[2].default_value = 0.5
    L(dot.outputs["Value"], enc.inputs[0])
    e_nl = N("ShaderNodeEmission"); L(enc.outputs[0], e_nl.inputs["Color"])
    is_leaf = m["mat"] is None or m["mat"] in mat.name
    e_mask = N("ShaderNodeEmission")
    if is_leaf and m["u"] is not None:
        sep = N("ShaderNodeSeparateXYZ"); L(uvn.outputs[0], sep.inputs[0])
        lt = N("ShaderNodeMath"); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = m["u"]
        L(sep.outputs[0], lt.inputs[0]); L(lt.outputs[0], e_mask.inputs["Color"])
    else:
        e_mask.inputs["Color"].default_value = (1, 1, 1, 1) if is_leaf else (0, 0, 0, 1)
    tr = N("ShaderNodeBsdfTransparent")
    mx = N("ShaderNodeMixShader")
    L(gt.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(mx.outputs[0], out.inputs["Surface"])
    return {"nt": nt, "mx": mx, "lv": lv, "col": e_col, "nl": e_nl, "mask": e_mask}


def read_px(path, res):
    im = bpy.data.images.load(path)
    a = np.empty(res * res * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    os.remove(path)
    return a.reshape(res, res, 4)


def render_model(m, g):
    sc, meshes = load(m)
    img = bpy.data.images.load(os.path.abspath(m["atlas"]), check_existing=True) if m["atlas"] else None
    if img:
        img.colorspace_settings.name = 'sRGB'
    mats = {s.material for o in meshes for s in o.material_slots if s.material}
    G = [build_material(mat, img, m) for mat in mats]
    res = g["res"]
    sc.render.engine = 'CYCLES'
    sc.cycles.use_denoising = False
    sc.render.resolution_x = sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    wd = bpy.data.worlds.new("WL_World"); wd.use_nodes = True; sc.world = wd
    bg = wd.node_tree.nodes["Background"]
    bpy.ops.mesh.primitive_plane_add(size=200)
    ground = bpy.context.object
    gm = bpy.data.materials.new("WL_Ground"); gm.use_nodes = True
    gnt = gm.node_tree
    for n in list(gnt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            gnt.nodes.remove(n)
    ge = gnt.nodes.new("ShaderNodeEmission"); ge.inputs["Color"].default_value = (0.12, 0.12, 0.12, 1)
    gnt.links.new(ge.outputs[0], next(n for n in gnt.nodes if n.type == 'OUTPUT_MATERIAL').inputs["Surface"])
    ground.data.materials.append(gm)
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in meshes:
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        pts += [o.matrix_world @ v.co for v in me.vertices]
        ev.to_mesh_clear()
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ground.location.z = lo.z - 0.001
    c = (lo + hi) / 2
    size = max(hi - lo)
    cam = bpy.data.objects.new("WL_Cam", bpy.data.cameras.new("WL_Cam"))
    sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = 0.01; cam.data.clip_end = 1000

    def sun_dir(az, el):  # Blender vector towards the sun; az 0 = Unity +Z (Blender -Y), az 90 = Unity +X (Blender -X)
        a, e = math.radians(az), math.radians(el)
        return Vector((-math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))

    def output(kind):  # 'col' | 'nl' | 'mask'
        for d in G:
            d["nt"].links.new(d[kind].outputs[0], d["mx"].inputs[2])
        ground.hide_render = kind != "col"
        bg.inputs[0].default_value = (0.35, 0.40, 0.45, 1) if kind == "col" else (0, 0, 0, 1)
        if kind == "col":
            sc.cycles.samples = g["samples"]; sc.cycles.filter_width = 1.5
            sc.view_settings.view_transform = 'Standard'
            sc.render.image_settings.file_format = 'PNG'
        else:  # one centred sample per pixel: mask and N.L read the same surface point, no edge blending
            sc.cycles.samples = 1; sc.cycles.filter_width = 0.01
            sc.view_settings.view_transform = 'Raw'
            sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'

    def set_sun(v):
        for d in G:
            d["lv"].inputs[0].default_value, d["lv"].inputs[1].default_value, d["lv"].inputs[2].default_value = v

    def shoot(kind, path):
        output(kind)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)

    out = os.path.join(g["out"], m["name"]); os.makedirs(out, exist_ok=True)
    dist = max(1.5, 1.2 * size)
    views = [(f"side_az{az:03d}", az) for az in (0, 90, 180, 270)] + [("above", None)]
    stats = {}
    for name, az in views:
        if az is None:
            p = Vector((c.x + 0.001, c.y, hi.z + max(0.6, 0.8 * max(hi.x - lo.x, hi.y - lo.y))))
            t = Vector((c.x, c.y, lo.z)); s = sun_dir(30, 50); cam.data.angle = math.radians(70)
        else:
            r = math.radians(az)
            p = Vector((c.x - dist * math.sin(r), c.y - dist * math.cos(r), lo.z + 1.3))
            t = Vector((c.x, c.y, lo.z + 0.45 * (hi.z - lo.z))); s = sun_dir(az, 50); cam.data.angle = math.radians(55)
        cam.location = p
        d = t - p
        cam.rotation_euler = d.to_track_quat('-Z', 'X' if abs(d.normalized().z) > 0.999 else 'Y').to_euler()
        tmp = os.path.join(out, "_pass.exr")
        shoot("mask", tmp); mk = read_px(tmp, res)[:, :, 0] > 0.5
        set_sun(Vector((0, 0, 1))); shoot("nl", tmp); up = read_px(tmp, res)[:, :, 0] * 2 - 1
        set_sun(s); shoot("nl", tmp); nl = read_px(tmp, res)[:, :, 0] * 2 - 1
        col = os.path.join(out, name + ".png"); shoot("col", col)
        ci = bpy.data.images.load(col); ci.colorspace_settings.name = 'Non-Color'  # raw sRGB-encoded values
        px = np.empty(res * res * 4, dtype=np.float32); ci.pixels.foreach_get(px); bpy.data.images.remove(ci)
        px = px.reshape(res, res, 4)[:, :, :3]
        lin = np.where(px <= 0.04045, px / 12.92, ((px + 0.055) / 1.055) ** 2.4) @ np.array([0.2126, 0.7152, 0.0722])
        n = int(mk.sum())
        st = {"leaf_px": n,
              "down_px": round(float((up[mk] < 0).mean()), 4) if n else None,
              "unlit_sun": round(float((nl[mk] <= 0.05).mean()), 4) if n else None,
              "mean_luma": round(float(lin[mk].mean()), 4) if n else None}
        stats[name] = st
        print(f"WL {m['name']} {name} {json.dumps(st)}")
    worst = max(stats, key=lambda k: stats[k]["down_px"] or 0)
    wd_px = stats[worst]["down_px"] or 0
    verdict = "FAIL" if wd_px > DOWN_LIMIT else "PASS"
    print(f"WL_VERDICT {m['role']} {m['name']} {verdict} worst down_px={wd_px} ({worst})")
    return {"file": m["path"], "role": m["role"], "verdict": verdict, "views": stats}, [os.path.join(out, v + ".png") for v, _ in views]


def sheet(rows, path):
    """Top row first: bad control, subjects, good control; each image halved."""
    strips = []
    for files in rows:
        tiles = []
        for f in files:
            im = bpy.data.images.load(f); im.colorspace_settings.name = 'Non-Color'
            w, h = im.size
            a = np.empty(w * h * 4, dtype=np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im)
            a = a.reshape(h, w, 4)
            tiles.append(a[: h // 2 * 2, : w // 2 * 2].reshape(h // 2, 2, w // 2, 2, 4).mean(axis=(1, 3)))
        strips.append(np.concatenate(tiles, axis=1))
    full = np.concatenate(strips[::-1], axis=0)  # Blender images are stored bottom row first
    h, w = full.shape[:2]
    im = bpy.data.images.new("WL_Sheet", w, h, alpha=True)
    im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(full.ravel())
    im.filepath_raw = path; im.file_format = 'PNG'; im.save()


def main():
    g = parse(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    g["out"] = os.path.abspath(g["out"]); os.makedirs(g["out"], exist_ok=True)
    order = [spec(g["bad"], g, "bad")] + [spec(s, g, "subject") for s in g["subjects"]] + [spec(g["good"], g, "good")]
    results, rows = {}, []
    for m in order:
        r, files = render_model(m, g)
        results[m["name"]] = r
        rows.append(files)
    sheet(rows, os.path.join(g["out"], "sheet.png"))
    with open(os.path.join(g["out"], "stats.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=1)
    ok = results[order[0]["name"]]["verdict"] == "FAIL" and results[order[-1]["name"]]["verdict"] == "PASS"
    nfail = sum(r["verdict"] == "FAIL" for r in results.values() if r["role"] == "subject")
    print(f"WL_DONE controls={'OK' if ok else 'INVALID'} fail={nfail}")
    sys.stdout.flush()
    sys.exit(2 if not ok else 1 if nfail else 0)


main()
