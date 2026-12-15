# Leaf-normal direction check for foliage and alpha-card models (asset gate, criterion 1).
#
#   B="python .omp/scripts/tool.py blender"
#   $B --script .omp/skills/lowpoly-tree-generation/scripts/leaf_normals.py -- [options] <model.fbx|model.blend> [...]
#
# Why: SoftCrown (`_UseMeshNormalsBothSides`) and every card shader that lights the imported mesh normal on BOTH faces
# draw a leaf whose corner normal points at the ground as its own underside: black under the sun from every side. The
# gate's `normal_flip` (normal vs its own face's winding) and `e_diag_*` views (winding vs camera) cannot see it: a blade
# wound face-down whose normals also point down is self-consistent. Only the normal's direction against world up shows it.
#
# Inputs: FBX files (imported as Unity would read them, normals as authored) or .blend files (each mesh evaluated with
# its modifiers, as the kit's FBX export writes it). Up = Blender +Z = Unity +Y.
#   --leaf-u-max U    leaf faces = triangles whose UV0 u stays below U (excludes the bark column of a one-material atlas:
#                     0.76 for the kit tree atlas, 0.90625 for the ground3d floor atlases). Default: every face is a leaf,
#                     the safe choice (bark left in can only add down normals, never hide one).
#   --leaf-material S leaf faces = faces whose material name contains S (two-material trees); combines with --leaf-u-max.
#   --object NAME     measure only this mesh object (e.g. one LOD level of a multi-object file); default every mesh.
#   --json PATH       also write all rows to PATH.
#
# Output: one `LEAFN {json}` row per mesh object, then `LEAFN_VERDICT <file> <object> <PASS|SHOULD-FIX|FAIL> <reason>`
# and a last line `LEAFN_DONE files=<n> objects=<n> fail=<n> shouldfix=<n>`. Exit 1 when any object FAILs.
#   down_area       share of leaf area (each triangle's area split 1/3 per corner) whose corner normal has up < 0
#   low_area_lt0p3  share with up < 0.3;  min_up / p05_up: lowest and 5th-percentile (area-weighted) corner-normal up
#   wind_flip_*     leaf triangles wound against the mean of their corner normals (count, area share): harmless under a
#                   both-faces shader, reported for the gate's `normal_flip` cross-check
#   face_down_area  leaf area whose winding normal points down (blade wound face-down)
#   worst_cards     connected leaf islands with the largest down share: [down share, mean normal (Unity x, y, z), area m2]
#
# Thresholds (for a material that lights the mesh normal on both faces; asset-reviewer criterion 1):
#   FAIL (blocker)   any leaf corner normal pointing down (min_up < 0, down_area > 0) on a reachable leaf.
#   SHOULD-FIX       more than 5 % of leaf area with up < 0.3 (low_area_lt0p3 > 0.05).
#   PASS             otherwise. Never waive a FAIL as "expected on cards": SoftCrown renders that leaf black.
import json
import os
import sys

import bpy
from mathutils import Vector


def parse(argv):
    opt = {"u": None, "mat": None, "obj": None, "json": None, "files": []}
    it = iter(argv)
    for a in it:
        if a == "--leaf-u-max":
            opt["u"] = float(next(it))
        elif a == "--leaf-material":
            opt["mat"] = next(it)
        elif a == "--object":
            opt["obj"] = next(it)
        elif a == "--json":
            opt["json"] = next(it)
        elif a.startswith("--"):
            sys.exit(f"leaf_normals: unknown option {a}")
        else:
            opt["files"].append(os.path.abspath(a))
    if not opt["files"]:
        sys.exit("leaf_normals: no model files given")
    return opt


def load(path):
    if path.lower().endswith(".blend"):
        bpy.ops.wm.open_mainfile(filepath=path)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.fbx(filepath=path)
    return [o for o in bpy.context.scene.objects if o.type == 'MESH']


def measure(o, opt):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    M = o.matrix_world
    R = M.to_3x3().inverted().transposed()
    uv = me.uv_layers[0].data if me.uv_layers else None
    if opt["u"] is not None and uv is None:
        sys.exit(f"leaf_normals: {o.name} has no UV0 for --leaf-u-max")
    mats = [s.material.name if s.material else "" for s in o.material_slots]
    cn = me.corner_normals
    A = dn = lo = fl_a = fd_a = 0.0
    nfl = ntri = 0
    ups = []
    tri_of_poly = {}
    for t in me.loop_triangles:
        if opt["u"] is not None and max(uv[l].uv.x for l in t.loops) >= opt["u"]:
            continue
        if opt["mat"] is not None and (t.material_index >= len(mats) or opt["mat"] not in mats[t.material_index]):
            continue
        P = [M @ me.vertices[v].co for v in t.vertices]
        fn = (P[1] - P[0]).cross(P[2] - P[0])
        area = fn.length / 2
        if area <= 0:
            continue
        fn.normalize()
        N = [(R @ cn[l].vector).normalized() for l in t.loops]
        mean = (N[0] + N[1] + N[2]).normalized()
        ntri += 1
        A += area
        for n in N:
            ups.append((n.z, area / 3))
            if n.z < 0:
                dn += area / 3
            if n.z < 0.3:
                lo += area / 3
        if fn.dot(mean) < 0:
            nfl += 1
            fl_a += area
        if fn.z < 0:
            fd_a += area
        tri_of_poly.setdefault(t.polygon_index, []).append((area, N))
    if not ntri:
        ev.to_mesh_clear()
        return None
    # cards = leaf polygons connected through shared vertices
    vp = {}
    for p in tri_of_poly:
        for v in me.polygons[p].vertices:
            vp.setdefault(v, []).append(p)
    seen, cards = set(), []
    for p in tri_of_poly:
        if p in seen:
            continue
        st, comp = [p], []
        seen.add(p)
        while st:
            q = st.pop()
            comp.append(q)
            for v in me.polygons[q].vertices:
                for r in vp[v]:
                    if r not in seen:
                        seen.add(r)
                        st.append(r)
        ca = sum(a for q in comp for a, _ in tri_of_poly[q])
        cd = sum(a / 3 for q in comp for a, N in tri_of_poly[q] for n in N if n.z < 0)
        mn = sum((n * (a / 3) for q in comp for a, N in tri_of_poly[q] for n in N), Vector())
        mn.normalize()
        cards.append((round(cd / ca, 3), [round(-mn.x, 2), round(mn.z, 2), round(-mn.y, 2)], round(ca, 4)))
    ev.to_mesh_clear()
    ups.sort()
    acc, p05 = 0.0, ups[0][0]
    for y, w in ups:
        acc += w
        if acc >= 0.05 * A:
            p05 = y
            break
    cards.sort(reverse=True)
    return {"obj": o.name, "leaf_tris": ntri, "leaf_area_m2": round(A, 4), "down_area": round(dn / A, 4),
            "low_area_lt0p3": round(lo / A, 4), "min_up": round(ups[0][0], 3), "p05_up": round(p05, 3),
            "wind_flip_tris": nfl, "wind_flip_area": round(fl_a / A, 4), "face_down_area": round(fd_a / A, 4),
            "cards": len(cards), "worst_cards": cards[:3]}


def verdict(r):
    if r["min_up"] < 0:
        return "FAIL", f"leaf normals point down: {r['down_area'] * 100:.1f} % of leaf area, min up {r['min_up']}"
    if r["low_area_lt0p3"] > 0.05:
        return "SHOULD-FIX", f"{r['low_area_lt0p3'] * 100:.1f} % of leaf area with up < 0.3 (limit 5 %)"
    return "PASS", f"min up {r['min_up']}, up < 0.3 on {r['low_area_lt0p3'] * 100:.1f} % of leaf area"


def main():
    opt = parse(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    rows, nobj, nfail, nsf = [], 0, 0, 0
    for path in opt["files"]:
        for o in load(path):
            if opt["obj"] and o.name != opt["obj"]:
                continue
            r = measure(o, opt)
            if r is None:
                print(f"LEAFN_VERDICT {os.path.basename(path)} {o.name} SKIP no leaf faces")
                continue
            r = {"file": os.path.basename(path), **r}
            v, why = verdict(r)
            r["verdict"] = v
            rows.append(r)
            nobj += 1
            nfail += v == "FAIL"
            nsf += v == "SHOULD-FIX"
            print("LEAFN " + json.dumps(r))
            print(f"LEAFN_VERDICT {r['file']} {o.name} {v} {why}")
    if opt["json"]:
        with open(opt["json"], "w", encoding="utf-8") as f:
            json.dump(rows, f, indent=1)
    print(f"LEAFN_DONE files={len(opt['files'])} objects={nobj} fail={nfail} shouldfix={nsf}")
    sys.stdout.flush()
    if nfail:
        sys.exit(1)


main()
