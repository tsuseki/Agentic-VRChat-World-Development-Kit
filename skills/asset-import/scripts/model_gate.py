"""Model gate measurements and renders for one model file, in headless Blender.

  python .omp/scripts/tool.py blender --script .omp/skills/asset-import/scripts/model_gate.py -- \
      --model <file.fbx|.glb|.obj> --out <dir> [--json <stem>.model.json] \
      [--base-z 0.0] [--eye 1.3] [--focus=x,y,z ...] [--no-render]
  ... -- --selftest --out <dir>      known-bad control: must report open edges, inward faces, back faces,
                                     and 2 normal-flip triangles on an FBX round-tripped cube (0 on a clean one)

One model per file; the sidecar beside the file is read when --json is not given.
Writes <out>/measure.json and <out>/views/*.png, prints one `MODEL_GATE ...` line.
Coordinates in measure.json and --focus are in the Unity frame of the imported file
(metres, Y up, +Z forward): Unity (x, y, z) = Blender (-x, z, -y).
Look renders use back-face culling ON. `diag_*` renders paint every visible back face magenta.
"""
import argparse
import json
import math
import os
import sys
import time
from collections import defaultdict

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

FRONT_BL = {"+Z": Vector((0, -1, 0)), "-Z": Vector((0, 1, 0)),
            "+X": Vector((-1, 0, 0)), "-X": Vector((1, 0, 0))}
UP = Vector((0, 0, 1))


def to_unity(v):
    return [round(-v.x, 5), round(v.z, 5), round(-v.y, 5)]


def from_unity(x, y, z):
    return Vector((-x, -z, y))


def clear_scene():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)


def import_model(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)
    else:
        raise SystemExit(f"unsupported model file: {path}")


def selftest_model():
    """Open box (top missing) with one face flipped, plus a closed box turned inside out."""
    for name, x, drop_top, flip_all in (("OpenFlipped", 0.0, True, False), ("InsideOut", 0.6, False, True)):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=0.3)
        bmesh.ops.translate(bm, verts=bm.verts, vec=(x, 0, 0.15))
        if drop_top:
            top = max(bm.faces, key=lambda f: f.calc_center_median().z)
            bmesh.ops.delete(bm, geom=[top], context='FACES')
            bm.faces.ensure_lookup_table()
            bmesh.ops.reverse_faces(bm, faces=[bm.faces[0]])
        if flip_all:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(name, me))


def normal_flips(objs):
    """Triangles whose corner (split) normals point against their own geometric normal.

    Per loop triangle, in mesh space: sum of the 3 corner normals . triangle normal < 0.
    Returns (count, lowest normalised dot or None, Unity-frame centroid of that triangle or None).
    """
    count, worst, at = 0, None, None
    for o in objs:
        me = o.data
        me.calc_loop_triangles()
        n = len(me.loop_triangles)
        if not n:
            continue
        cn = np.empty(len(me.loops) * 3, dtype=np.float32)
        me.corner_normals.foreach_get("vector", cn)
        loops = np.empty(n * 3, dtype=np.int32)
        me.loop_triangles.foreach_get("loops", loops)
        tn = np.empty(n * 3, dtype=np.float32)
        me.loop_triangles.foreach_get("normal", tn)
        s = cn.reshape(-1, 3)[loops].reshape(n, 3, 3).sum(axis=1)
        dot = (s * tn.reshape(n, 3)).sum(axis=1) / np.maximum(np.linalg.norm(s, axis=1), 1e-9)
        count += int((dot < 0).sum())
        k = int(dot.argmin())
        if worst is None or dot[k] < worst:
            worst = float(dot[k])
            t = me.loop_triangles[k]
            at = to_unity(o.matrix_world @ (sum((me.vertices[i].co for i in t.vertices), Vector()) / 3))
    return count, worst, at


def normal_flip_control(out):
    """Cube through FBX export and import: one face's custom normals reversed, then untouched. Returns both counts."""
    counts = []
    for reverse in (True, False):
        clear_scene()
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=0.2)
        me = bpy.data.meshes.new("NormalFlipControl")
        bm.to_mesh(me)
        bm.free()
        normals = [None] * len(me.loops)
        for p in me.polygons:
            for li in p.loop_indices:
                normals[li] = -p.normal if reverse and p.index == 0 else p.normal.copy()
        me.normals_split_custom_set(normals)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(me.name, me))
        path = os.path.join(out, "selftest_normal_flip_%s.fbx" % ("reversed" if reverse else "clean"))
        bpy.ops.export_scene.fbx(filepath=path, mesh_smooth_type='FACE', axis_forward='-Z', axis_up='Y')
        clear_scene()
        import_model(path)
        counts.append(normal_flips([o for o in bpy.data.objects if o.type == 'MESH'])[0])
    clear_scene()
    return counts



def world_bmesh(objs):
    """All meshes joined in world space, welded at 0.1 mm."""
    bm = bmesh.new()
    for o in objs:
        tmp = o.data.copy()
        tmp.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0:
            tmp.flip_normals()
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.normal_update()
    bm.faces.ensure_lookup_table()
    return bm


def signed_volume(faces, sign):
    # volume of a closed part is translation invariant: take it about the part's own corner so a small part far from the
    # origin (an 8 mm bulb 4 m out) does not drown in float32 cancellation and read as inside-out
    vol = 0.0
    o = faces[0].verts[0].co.copy()
    for f in faces:
        vs = [v.co - o for v in f.verts]
        s = sign[f.index]
        for i in range(1, len(vs) - 1):
            vol += s * vs[0].dot(vs[i].cross(vs[i + 1])) / 6.0
    return vol


def topology(bm):
    """Open and non-manifold edges, and inward faces per connected part."""
    bm.faces.index_update()
    res = {
        "open_edges": sum(1 for e in bm.edges if len(e.link_faces) == 1),
        "non_manifold_edges": sum(1 for e in bm.edges if len(e.link_faces) > 2),
        "wire_edges": sum(1 for e in bm.edges if not e.link_faces),
        "zero_area_faces": sum(1 for f in bm.faces if f.calc_area() < 1e-10),
        "winding_flip_edges": sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous),
    }
    seen, parts = set(), []
    sign = {}
    for seed in bm.faces:
        if seed.index in seen:
            continue
        seen.add(seed.index)
        sign[seed.index] = 1
        part, stack, closed = [], [seed], True
        while stack:
            f = stack.pop()
            part.append(f)
            for e in f.edges:
                lf = e.link_faces
                if len(lf) != 2:
                    closed = False
                    continue
                g = lf[0] if lf[1] is f else lf[1]
                if g.index not in seen:
                    seen.add(g.index)
                    sign[g.index] = sign[f.index] if e.is_contiguous else -sign[f.index]
                    stack.append(g)
        if closed:
            outward = 1 if signed_volume(part, sign) >= 0 else -1
        else:  # open shell: most of its area should face away from the part's centre
            c = sum((f.calc_center_median() * f.calc_area() for f in part), Vector()) / max(
                sum(f.calc_area() for f in part), 1e-12)
            score = sum(sign[f.index] * f.calc_area() * f.normal.dot(f.calc_center_median() - c) for f in part)
            outward = 1 if score >= 0 else -1
        inward = [f for f in part if sign[f.index] != outward]
        parts.append({"faces": len(part), "closed": closed, "inward_faces": len(inward),
                      "at": to_unity(inward[0].calc_center_median()) if inward else None})
    res["parts"] = len(parts)
    res["closed_parts"] = sum(p["closed"] for p in parts)
    res["inward_faces"] = sum(p["inward_faces"] for p in parts if p["closed"])
    res["inward_faces_open_parts_estimate"] = sum(p["inward_faces"] for p in parts if not p["closed"])
    res["inward_parts"] = sorted((p for p in parts if p["inward_faces"]), key=lambda p: -p["inward_faces"])[:20]
    return res


def overlap2d(a, b, tol=1e-5):
    for poly in (a, b):
        for k in range(len(poly)):
            (x1, y1), (x2, y2) = poly[k], poly[(k + 1) % len(poly)]
            nx, ny = y1 - y2, x2 - x1
            ln = math.hypot(nx, ny)
            if ln < 1e-12:
                continue
            pa = [(nx * x + ny * y) / ln for x, y in a]
            pb = [(nx * x + ny * y) / ln for x, y in b]
            if min(max(pa), max(pb)) - max(min(pa), min(pb)) <= tol:
                return False
    return True


def coplanar_pairs(bm, eps=1e-4, budget_s=20.0):
    """Coplanar overlapping face pairs (z-fighting inside the model). Returns (count, complete)."""
    q, dq = 0.01, 0.001
    faces, buckets = [], defaultdict(list)
    for f in bm.faces:
        n = f.normal.copy()
        if n.length < 0.5:
            continue
        if n[max(range(3), key=lambda k: abs(n[k]))] < 0:
            n = -n
        c = f.calc_center_median()
        key = (round(n.x / q), round(n.y / q), round(n.z / q), round(n.dot(c) / dq))
        buckets[key].append(len(faces))
        faces.append((n, c, [v.co.copy() for v in f.verts], key))
    offs = [(a, b, c, d) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) for d in (-1, 0, 1)]
    hits, t0 = 0, time.time()
    for i, (n1, c1, v1, k) in enumerate(faces):
        if time.time() - t0 > budget_s:
            return hits, False
        u = n1.orthogonal().normalized()
        w = n1.cross(u)
        a = [(p.dot(u), p.dot(w)) for p in v1]
        for o in offs:
            for j in buckets.get((k[0] + o[0], k[1] + o[1], k[2] + o[2], k[3] + o[3]), ()):
                if j <= i:
                    continue
                n2, c2, v2, _ = faces[j]
                if abs(n1.dot(n2)) < 0.999 or abs(n1.dot(c2 - c1)) > eps:
                    continue
                if overlap2d(a, [(p.dot(u), p.dot(w)) for p in v2]):
                    hits += 1
    return hits, True


def base_image(mat):
    """Image feeding Base Color, else the first image node."""
    if not mat or not mat.use_nodes or not mat.node_tree:
        return None
    first = None
    for n in mat.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image:
            first = first or n.image
            for link in n.outputs[0].links:
                if link.to_socket.name == "Base Color":
                    return n.image
    return first


def materials_and_texels(objs):
    mats, dens = {}, defaultdict(list)
    for o in objs:
        me = o.data
        uv = me.uv_layers.active
        scale = abs(o.matrix_world.determinant()) ** (1.0 / 3.0)
        slots = [s.material for s in o.material_slots] or [None]
        for m in slots:
            name = m.name if m else "<none>"
            if name in mats:
                continue
            img = base_image(m)
            images = []
            if m and m.use_nodes and m.node_tree:
                for n in m.node_tree.nodes:
                    if n.type == 'TEX_IMAGE' and n.image:
                        im = n.image
                        images.append({"name": im.name, "file": os.path.basename(im.filepath),
                                       "size": list(im.size), "missing": im.size[0] == 0})
            mats[name] = {"base_texture": img.name if img else None,
                          "base_size": list(img.size) if img else None, "images": images}
        if not uv:
            continue
        for p in me.polygons:
            m = slots[min(p.material_index, len(slots) - 1)]
            img = base_image(m)
            if not img or img.size[0] == 0:
                continue
            pts = [uv.data[li].uv for li in p.loop_indices]
            ua = abs(sum(pts[i].x * pts[(i + 1) % len(pts)].y - pts[(i + 1) % len(pts)].x * pts[i].y
                         for i in range(len(pts)))) * 0.5
            wa = p.area * scale * scale
            if wa > 1e-10 and ua > 1e-12:
                dens[m.name].append((math.sqrt(ua * img.size[0] * img.size[1] / wa), wa))
    for name, vals in dens.items():
        vals.sort()
        total, acc, med, p10 = sum(w for _, w in vals), 0.0, None, None
        for d, w in vals:
            acc += w
            if p10 is None and acc >= 0.1 * total:
                p10 = d
            if med is None and acc >= 0.5 * total:
                med = d
        mats[name]["texel_px_per_m"] = {"p10": round(p10), "median": round(med)}
    return mats


# ---------- rendering ----------

def set_engine(scene):
    for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "BLENDER_WORKBENCH"):
        try:
            scene.render.engine = eng
            return eng
        except TypeError:
            continue
    return scene.render.engine


def emission_material(name, rgb, backface_rgb=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    front = nt.nodes.new("ShaderNodeEmission")
    front.inputs[0].default_value = (*rgb, 1)
    if backface_rgb is None:
        nt.links.new(front.outputs[0], out.inputs[0])
    else:
        back = nt.nodes.new("ShaderNodeEmission")
        back.inputs[0].default_value = (*backface_rgb, 1)
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(geo.outputs["Backfacing"], mix.inputs[0])
        nt.links.new(front.outputs[0], mix.inputs[1])
        nt.links.new(back.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
    m.use_backface_culling = False
    return m


def exit_distance(target, direction, lo, hi):
    """Distance from target along direction to where the ray leaves the bounds box."""
    t = float("inf")
    for i in range(3):
        if direction[i] > 1e-6:
            t = min(t, (hi[i] - target[i]) / direction[i])
        elif direction[i] < -1e-6:
            t = min(t, (lo[i] - target[i]) / direction[i])
    return max(t, 0.0) if t != float("inf") else 0.0


class Rig:
    def __init__(self, scene, views_dir):
        self.scene, self.dir = scene, views_dir
        cam = bpy.data.cameras.new("GateCam")
        cam.clip_start, cam.clip_end = 0.01, 1000.0
        self.cam = bpy.data.objects.new("GateCam", cam)
        scene.collection.objects.link(self.cam)
        scene.camera = self.cam
        self.shots = []

    def shoot(self, name, pos, target, fov_deg, size):
        d = target - pos
        if d.length < 1e-6:
            d = Vector((0, 1, 0))
        self.cam.location = pos
        self.cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        self.cam.data.angle = math.radians(fov_deg)
        r = self.scene.render
        r.resolution_x = r.resolution_y = size
        r.resolution_percentage = 100
        r.filepath = os.path.join(self.dir, name + ".png")
        bpy.ops.render.render(write_still=True)
        self.shots.append({"name": name, "pos": to_unity(pos), "target": to_unity(target), "fov": fov_deg})
        return r.filepath


def magenta_fraction(path):
    img = bpy.data.images.load(path)
    px = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    px = px.reshape(-1, 4)
    obj = px[:, 3] > 0.5
    mag = obj & (px[:, 0] > 0.6) & (px[:, 1] < 0.25) & (px[:, 2] > 0.6)
    n = int(obj.sum())
    return (float(mag.sum()) / n) if n else 0.0


def render_all(scene, meshes, joints, lo, hi, front, args, out):
    views_dir = os.path.join(out, "views")
    os.makedirs(views_dir, exist_ok=True)
    engine = set_engine(scene)
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.film_transparent = False
    scene.view_settings.view_transform = 'Standard'
    try:
        scene.view_settings.look = 'None'
    except TypeError:
        pass
    try:
        scene.eevee.taa_render_samples = 16
    except AttributeError:
        pass
    world = bpy.data.worlds.new("GateWorld")
    world.use_nodes = True
    nodes = world.node_tree.nodes
    bg = next((n for n in nodes if n.type == 'BACKGROUND'), None)
    if bg is None:
        bg = nodes.new("ShaderNodeBackground")
        world.node_tree.links.new(bg.outputs[0], nodes.new("ShaderNodeOutputWorld").inputs[0])
    bg.inputs[0].default_value = (0.55, 0.62, 0.70, 1)
    bg.inputs[1].default_value = 1.0
    scene.world = world
    sun = bpy.data.objects.new("GateSun", bpy.data.lights.new("GateSun", 'SUN'))
    sun.data.energy = 3.0
    scene.collection.objects.link(sun)
    for mat in bpy.data.materials:
        mat.use_backface_culling = True

    centre = (lo + hi) * 0.5
    size = hi - lo
    radius = max(size.length * 0.5, 0.02)
    right = front.cross(UP).normalized()
    floor_z = lo.z - args.base_z
    eye_z = floor_z + args.eye
    sun.rotation_euler = (front * 0.6 + right * 0.4 + UP * 0.7).normalized().to_track_quat('Z', 'Y').to_euler()
    rig = Rig(scene, views_dir)
    fit_fov, close_fov = 45.0, 60.0
    fit_d = max(radius / math.sin(math.radians(fit_fov) / 2) * 1.08, radius + 0.5)

    def eye_pos(direction):
        p = centre + direction * fit_d
        if abs(eye_z - centre.z) < fit_d * 0.9:  # stand at eye height when that still frames the model
            horiz = math.sqrt(fit_d ** 2 - (eye_z - centre.z) ** 2)
            p = Vector((centre.x + direction.x * horiz, centre.y + direction.y * horiz, eye_z))
        return p

    for name, d in (("fit_front", front), ("fit_back", -front), ("fit_right", right), ("fit_left", -right)):
        rig.shoot("a_" + name, eye_pos(d), centre, fit_fov, args.size)
    rig.shoot("a_fit_above45", centre + (front + UP).normalized() * fit_d, centre, fit_fov, args.size)
    rig.shoot("a_fit_below45", centre + (front - UP).normalized() * fit_d, centre, fit_fov, args.size)
    rig.shoot("a_fit_top", centre + (UP + front * 0.02).normalized() * fit_d, centre, fit_fov, args.size)

    # 1.4 m person beside the model
    pm = emission_material("GatePerson", (0.2, 0.35, 0.7))
    person = []
    px = centre + right * (abs(size.dot(right)) * 0.5 + 0.35)
    for prim, kw, z in (("cylinder", dict(radius=0.14, depth=1.18), 0.59), ("sphere", dict(radius=0.11), 1.29)):
        if prim == "cylinder":
            bpy.ops.mesh.primitive_cylinder_add(vertices=24, location=(px.x, px.y, floor_z + z), **kw)
        else:
            bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, location=(px.x, px.y, floor_z + z), **kw)
        o = bpy.context.active_object
        o.data.materials.append(pm)
        person.append(o)
    p_lo = Vector((min(lo.x, px.x - 0.14), min(lo.y, px.y - 0.14), min(lo.z, floor_z)))
    p_hi = Vector((max(hi.x, px.x + 0.14), max(hi.y, px.y + 0.14), max(hi.z, floor_z + 1.4)))
    p_c, p_r = (p_lo + p_hi) * 0.5, (p_hi - p_lo).length * 0.5
    p_d = p_r / math.sin(math.radians(fit_fov) / 2) * 1.08
    rig.shoot("b_scale_person_1p4m", p_c + (front + right * 0.35 + UP * 0.2).normalized() * p_d, p_c, fit_fov, args.size)
    for o in person:
        bpy.data.objects.remove(o, do_unlink=True)

    # close-ups: camera 0.5 m off the bounds surface; long models get one focus per 0.9 m of width
    foci = [centre]
    width = abs(size.dot(right))
    if width > 1.0:
        n = min(4, math.ceil(width / 0.9))
        foci = [centre + right * (width * ((i + 0.5) / n - 0.5)) for i in range(n)]
    foci += [from_unity(*f) for f in args.focus]
    for i, f in enumerate(foci):
        for name, d in (("front", front), ("back", -front), ("above45", (front + UP).normalized()),
                        ("behind_above45", (-front + UP).normalized()), ("below45", (front - UP).normalized())):
            rig.shoot(f"c_close{i}_{name}_0p5m", f + d * (exit_distance(f, d, lo, hi) + 0.5), f, close_fov, args.size)

    # joints: 0.3 m close-ups from two sides, the declared point marked red (3 mm)
    red = emission_material("GateJoint", (1, 0, 0))
    for jname, jp in joints:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=6, radius=0.003, location=jp)
        marker = bpy.context.active_object
        marker.data.materials.append(red)
        away = (jp - centre)
        away = away.normalized() if away.length > 1e-4 else front
        side = away.cross(UP)
        side = side.normalized() if side.length > 1e-4 else right
        for tag, d in (("a", (away + side + UP * 0.4).normalized()), ("b", (away - side - UP * 0.2).normalized())):
            rig.shoot(f"d_joint_{jname}_{tag}_0p3m", jp + d * 0.3, jp, 50.0, args.size)
        bpy.data.objects.remove(marker, do_unlink=True)

    # back-face diagnostic: 14 directions, back faces magenta, transparent background
    diag = emission_material("GateDiag", (0.5, 0.5, 0.5), (1, 0, 1))
    for o in meshes:
        if not o.material_slots:
            o.data.materials.append(diag)
        for s in o.material_slots:
            s.material = diag
    scene.render.film_transparent = True
    backface = {}
    dirs = [Vector(v) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    dirs += [Vector((x, y, z)).normalized() for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    for d in dirs:
        u = to_unity(d)
        name = "e_diag_" + "".join(("p" if c > 0.1 else "n" if c < -0.1 else "0") for c in u)
        path = rig.shoot(name, centre + (d + front * 0.001).normalized() * fit_d, centre, fit_fov, args.diag_size)
        backface[name] = {"dir_unity": u, "backface_fraction": round(magenta_fraction(path), 5)}
    return {"engine": engine, "shots": rig.shots, "backface": backface,
            "backface_max_side_or_above": max((v["backface_fraction"] for v in backface.values()
                                               if v["dir_unity"][1] >= -0.1), default=0.0),
            "backface_max_below": max((v["backface_fraction"] for v in backface.values()
                                       if v["dir_unity"][1] < -0.1), default=0.0)}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--model")
    ap.add_argument("--json")
    ap.add_argument("--out", required=True)
    ap.add_argument("--base-z", type=float, default=0.0, help="height of the model's lowest point above the floor as placed")
    ap.add_argument("--eye", type=float, default=1.3)
    ap.add_argument("--focus", action="append", default=[], help="extra close-up target x,y,z (Unity frame)")
    ap.add_argument("--size", type=int, default=768)
    ap.add_argument("--diag-size", type=int, default=320)
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    args.focus = [tuple(float(c) for c in f.split(",")) for f in args.focus]
    # Blender resolves a relative render path against the drive root, not the working directory
    args.out = os.path.abspath(args.out)
    os.makedirs(args.out, exist_ok=True)

    clear_scene()
    if args.selftest:
        flip_control = normal_flip_control(args.out)
        selftest_model()
    elif args.model:
        import_model(os.path.abspath(args.model))
    else:
        raise SystemExit("--model or --selftest required")
    bpy.context.view_layer.update()

    objs = list(bpy.data.objects)
    meshes = [o for o in objs if o.type == 'MESH']
    if not meshes:
        raise SystemExit("no mesh in file")
    if not args.json and args.model:
        beside = os.path.splitext(os.path.abspath(args.model))[0] + ".model.json"
        args.json = beside if os.path.isfile(beside) else None
    sidecar = {}
    if args.json:
        with open(args.json, encoding="utf-8") as fh:
            sidecar = json.load(fh)
    front = FRONT_BL.get(sidecar.get("front", ""), Vector((0, -1, 0)))

    bm = world_bmesh(meshes)
    lo = Vector((min(v.co.x for v in bm.verts), min(v.co.y for v in bm.verts), min(v.co.z for v in bm.verts)))
    hi = Vector((max(v.co.x for v in bm.verts), max(v.co.y for v in bm.verts), max(v.co.z for v in bm.verts)))
    size = hi - lo
    tris = 0
    for o in meshes:
        o.data.calc_loop_triangles()
        tris += len(o.data.loop_triangles)
    roots = [o for o in objs if o.parent is None or o.parent not in objs]
    pivot = roots[0].matrix_world.translation.copy() if len(roots) == 1 else Vector()
    base_centre = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))

    res = {
        "model": os.path.splitext(os.path.basename(args.model))[0] if args.model else "selftest",
        "sidecar": os.path.basename(args.json) if args.json else None,
        "blender": bpy.app.version_string,
        "objects": [{"name": o.name, "type": o.type, "parent": o.parent.name if o.parent else None,
                     "scale": [round(s, 5) for s in o.matrix_world.to_scale()]} for o in objs],
        "non_mesh_objects": sorted({o.type for o in objs} - {"MESH", "EMPTY"}),
        "animations": len(bpy.data.actions),
        "tris": tris,
        "material_slots": sorted({s.material.name if s.material else "<none>"
                                  for o in meshes for s in o.material_slots}),
        "uv_layers": {o.name: [uv.name for uv in o.data.uv_layers] for o in meshes},
        "bounds_unity": {"min": [round(-hi.x, 5), round(lo.z, 5), round(-hi.y, 5)],
                         "max": [round(-lo.x, 5), round(hi.z, 5), round(-lo.y, 5)]},
        "pivot_unity": to_unity(pivot),
        "pivot_to_base_centre_m": [round(c, 4) for c in to_unity(base_centre - pivot)],
        "pivot_to_bounds_centre_m": [round(c, 4) for c in to_unity((lo + hi) * 0.5 - pivot)],
    }
    if sidecar.get("front") in FRONT_BL:
        f = FRONT_BL[sidecar["front"]]
        r = f.cross(UP)
        measured = [abs(size.dot(r)), abs(size.dot(f)), size.z]
        res["size_wdh_measured_m"] = [round(v, 4) for v in measured]
    else:
        res["size_wdh_measured_m"] = [round(size.x, 4), round(size.y, 4), round(size.z, 4)]
    if isinstance(sidecar.get("real_size_m"), list) and len(sidecar["real_size_m"]) == 3:
        k = float(sidecar.get("size_factor", 1.0))
        want = [float(v) * k for v in sidecar["real_size_m"]]
        res["size_wdh_declared_x_factor_m"] = [round(v, 4) for v in want]
        res["size_error_pct"] = [round(100 * (m - w) / w, 1) for m, w in zip(res["size_wdh_measured_m"], want)]

    res.update(topology(bm))
    res["normal_flip"], res["normal_flip_min_dot"], res["normal_flip_at"] = normal_flips(meshes)
    if res["normal_flip_min_dot"] is not None:
        res["normal_flip_min_dot"] = round(res["normal_flip_min_dot"], 4)
    n, complete = coplanar_pairs(bm)
    res["coplanar_overlapping_pairs"] = n
    res["coplanar_complete"] = complete
    res["materials"] = materials_and_texels(meshes)

    # joints: Joint_<name> empties against the sidecar and against the model's own surface
    bvh = BVHTree.FromBMesh(bm)
    empties = {o.name: o.matrix_world.translation.copy() for o in objs if o.type == 'EMPTY'}
    declared = {j.get("name"): j for j in sidecar.get("joints", []) if isinstance(j, dict)}
    joints, joint_pts = [], []
    for name in sorted(set(declared) | {n[6:] for n in empties if n.startswith("Joint_")}):
        row = {"name": name, "declared": name in declared, "empty": ("Joint_" + name) in empties}
        if row["empty"]:
            p = empties["Joint_" + name]
            joint_pts.append((name, p))
            row["empty_point_unity"] = to_unity(p)
            near = bvh.find_nearest(p)
            row["to_own_surface_mm"] = round(near[3] * 1000, 2) if near and near[3] is not None else None
            if row["declared"] and isinstance(declared[name].get("point"), list):
                row["json_vs_empty_mm"] = round((from_unity(*declared[name]["point"]) - p).length * 1000, 2)
        joints.append(row)
    res["joints"] = joints
    res["other_empties"] = sorted(n for n in empties if not n.startswith("Joint_"))
    bm.free()

    if not args.no_render:
        res["render"] = render_all(bpy.context.scene, meshes, joint_pts, lo, hi, front, args, args.out)
    with open(os.path.join(args.out, "measure.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1)
    r = res.get("render", {})
    print(f"MODEL_GATE {res['model']} tris={res['tris']} mats={len(res['material_slots'])} "
          f"open={res['open_edges']} nonmanifold={res['non_manifold_edges']} inward={res['inward_faces']} "
          f"inward_open_est={res['inward_faces_open_parts_estimate']} "
          f"normal_flip={res['normal_flip']} normal_flip_min_dot={res['normal_flip_min_dot']} coplanar={n}{'' if complete else '+INCOMPLETE'} "
          f"backface_max={r.get('backface_max_side_or_above', 'n/a')} backface_below={r.get('backface_max_below', 'n/a')} "
          f"joints={len(joints)} size_wdh={res['size_wdh_measured_m']}")
    if args.selftest:
        print(f"MODEL_GATE SELFTEST normal_flip reversed_face={flip_control[0]} (want 2) clean={flip_control[1]} (want 0)")
        ok = res["open_edges"] > 0 and res["inward_faces"] > 0 and flip_control == [2, 0] and (
            args.no_render or r.get("backface_max_side_or_above", 0) > 0)
        print("MODEL_GATE SELFTEST " + ("PASS" if ok else "FAIL: the tool missed a known defect"))


main()
