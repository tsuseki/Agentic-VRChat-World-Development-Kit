"""Crown-proxy normal transfer for leaf cards (used by tree_family_build.py and tree_finish.py).

The leaf cards (material index 1) receive the normals of a smooth proxy volume fitted to the crown,
so the canopy shades as one soft mass instead of hundreds of flat cards. Bark keeps its own normals.
Proxy kinds:
  'ellipsoid' : UV sphere scaled to the leaf-vertex bounding box (spherical / flattened crowns)
  'capsule'   : tall ellipsoid for columnar crowns (same fit, kept separate for clarity in reports)
  'cone'      : analytic cone, apex at the top of the leaf bounding box, base radius = its half-width
                (conifers: spruce, fir, sugi, hinoki)
  'hull'      : icosphere shrink-wrapped onto the convex hull of the leaf vertices, then smoothed
                (clumpy, irregular crowns)
  'slab'      : opt-in, clipped hedge sections that butt into a run: the ellipsoid normal whose component along
                the section's long axis fades out toward the long faces and the top (SLAB), so every long face and
                the top shade alike along the whole length and two butted sections show no step at the joint
The Data Transfer modifier is applied, so the custom split normals live in the mesh and are written
by the FBX exporter; Unity must import them with ModelImporter normals = Import.
"""
import bpy, bmesh
from mathutils import Vector
DOME_C, DOME_UP = 0.35, 0.35  # proxy "dome": ellipsoid centre height share of the leaf bounds, up bias of the normals
SLAB = (0.25, 0.55)  # proxy "slab": the long-axis normal component fades from 1 to 0 over this |offset| / half-extent


def _leaf_points(ob):
    me = ob.data
    vids = {v for p in me.polygons if p.material_index == 1 for v in p.vertices}
    return vids, [me.vertices[i].co.copy() for i in vids]


def _new_obj(name, me):
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return o


def make_proxy(ob, kind, inflate=1.05, ref=None):
    vids, pts = _leaf_points(ref or ob)
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c, half = (lo + hi) / 2, (hi - lo) / 2
    me = bpy.data.meshes.new(ob.name + "_proxy")
    bm = bmesh.new()
    if kind in ("ellipsoid", "capsule"):
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1.0)
        for v in bm.verts:
            v.co = c + Vector((v.co.x * half.x, v.co.y * half.y, v.co.z * half.z)) * inflate
        bm.to_mesh(me); bm.free()
        return _new_obj(ob.name + "_proxy", me)
    # hull: convex hull of the leaf points, then an icosphere shrink-wrapped onto it and smoothed
    hb = bmesh.new()
    for p in pts:
        hb.verts.new(p)
    bmesh.ops.convex_hull(hb, input=hb.verts[:])
    hme = bpy.data.meshes.new(ob.name + "_hull"); hb.to_mesh(hme); hb.free()
    hull = _new_obj(ob.name + "_hull", hme)
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=max(half) * 2.0)
    for v in bm.verts:
        v.co += c
    bm.to_mesh(me); bm.free()
    px = _new_obj(ob.name + "_proxy", me)
    sw = px.modifiers.new("sw", 'SHRINKWRAP'); sw.target = hull; sw.wrap_method = 'NEAREST_SURFACEPOINT'
    sm = px.modifiers.new("sm", 'SMOOTH'); sm.factor = 1.0; sm.iterations = 8
    _apply_all(px)
    bpy.data.objects.remove(hull, do_unlink=True)
    for v in px.data.vertices:  # gentle inflation so smoothing does not pull it inside the cards
        v.co = c + (v.co - c) * inflate
    return px


def _apply_all(o):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    for m in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)
    o.select_set(False)


def align_card_winding(ob, proxy, nfun=None, skip=()):
    """Flip every leaf card whose front face points into the crown, so its geometric front agrees with
    the transferred (outward) normal. Otherwise renderers that flip the shading normal on back faces
    (Cycles; a VFACE-flipping two-sided foliage shader) turn half the cards' volume normals inward
    and the crown renders near-black. Cards are the connected islands of leaf faces (1-2 quads).
    nfun(point) -> outward normal replaces the proxy mesh lookup (analytic proxies such as the cone). skip: face indices left alone."""
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromObject(proxy, bpy.context.evaluated_depsgraph_get()) if nfun is None else None
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table()
    seen, flip = set(), []
    for f in bm.faces:
        if f.material_index != 1 or f.index in seen or f.index in skip: continue
        island, stack = [], [f]; seen.add(f.index)
        while stack:
            g = stack.pop(); island.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.material_index == 1 and h.index not in seen:
                        seen.add(h.index); stack.append(h)
        if all(len(e.link_faces) == 2 for g in island for e in g.edges): continue  # a closed body (3D flower) is wound outward already
        n = sum((g.normal * g.calc_area() for g in island), Vector())
        c = sum((g.calc_center_median() for g in island), Vector()) / len(island)
        pn = nfun(c) if nfun is not None else tree.find_nearest(c)[1]
        if pn is not None and n.dot(pn) < 0:
            flip.extend(island)
    bmesh.ops.reverse_faces(bm, faces=flip, flip_multires=False)
    bm.to_mesh(ob.data); bm.free()
    return len(flip)


def _analytic(ob, nf, cluster, crown_mix, dims):
    """Write nf(vertex) as the custom normal of every leaf loop (bark keeps its own); cluster: see
    transfer_crown_normals."""
    me = ob.data
    loops = [n.vector.copy() for n in me.corner_normals]
    for p in me.polygons:
        p.use_smooth = True
    cent = {}
    if cluster:
        key = lambda q: (int(q.x // cluster), int(q.y // cluster), int(q.z // cluster))
        acc = {}
        for p in me.polygons:
            if p.material_index == 1:
                k = key(p.center); a = acc.setdefault(k, [Vector(), 0]); a[0] += p.center; a[1] += 1
        cent = {k: v / n for k, (v, n) in acc.items()}
    for p in me.polygons:
        if p.material_index != 1:
            continue
        cc = cent.get(key(p.center)) if cluster else None
        for li in p.loop_indices:
            q = me.vertices[me.loops[li].vertex_index].co
            n = nf(q)
            if cc is not None:
                o = q - cc
                o = o.normalized() if o.length > 1e-4 else n
                n = (n * crown_mix + o * (1 - crown_mix) + Vector((0, 0, 0.25))).normalized()
            loops[li] = n
    me.normals_split_custom_set(loops)
    return dims


def _cone_fn(c, r):
    """Outward normal of the cone through the leaf bbox: apex at its top centre, base ellipse = its half-extents
    at its bottom. n = normalize(radial * cos(a) + up * sin(a)), a = cone half-angle atan(R / H), R = mean
    base radius, radial = horizontal ellipse gradient (straight up on the axis)."""
    import math
    a = math.atan2((r.x + r.y) / 2, max(2 * r.z, 1e-6)); ca, sa = math.cos(a), math.sin(a)
    def nf(q):
        d = q - c; g = Vector((d.x / r.x ** 2, d.y / r.y ** 2, 0.0))
        if g.length < 1e-6:
            return Vector((0.0, 0.0, 1.0))
        return (g.normalized() * ca + Vector((0.0, 0.0, sa))).normalized()
    return nf


BARK_DOWN_Z, BARK_DOWN_K = -0.4, 0.25  # bark corner normals below z -0.4 are compressed toward horizontal (z -1 -> -0.55)


def lift_bark_normals(ob):
    """Bark (material 0) corner normals pointing steeply down (twig / limb bases, the undersides of near-horizontal
    limbs) shade as crisp near-black wedges under a high sun (AU1 r2 R9, the 'dark rhombus'). Every bark loop with
    z < BARK_DOWN_Z gets z' = BARK_DOWN_Z + (z - BARK_DOWN_Z) * BARK_DOWN_K, its horizontal direction kept (straight-down
    loops take their face's horizontal, else the vertex's outward direction from the trunk axis). Loops at or above
    BARK_DOWN_Z and every leaf loop are written back unchanged. Returns the number of loops changed."""
    me = ob.data
    loops = [n.vector.copy() for n in me.corner_normals]
    k = 0
    for p in me.polygons:
        if p.material_index != 0:
            continue
        for li in p.loop_indices:
            n = loops[li]
            if n.z >= BARK_DOWN_Z:
                continue
            h = Vector((n.x, n.y, 0.0))
            if h.length < 0.05:
                h = Vector((p.normal.x, p.normal.y, 0.0))
            if h.length < 0.05:
                co = me.vertices[me.loops[li].vertex_index].co; h = Vector((co.x, co.y, 0.0))
            h = h.normalized() if h.length > 1e-6 else Vector((1.0, 0.0, 0.0))
            z = BARK_DOWN_Z + (n.z - BARK_DOWN_Z) * BARK_DOWN_K
            loops[li] = (h * (1.0 - z * z) ** 0.5 + Vector((0.0, 0.0, z))).normalized(); k += 1
    if k:
        me.normals_split_custom_set(loops)
    return k


def own_leaf_normals(ob, mode, centres=(), up=0.6, floor=0.05, own=(), own_up=0.35):
    """CFG leaf_normals (opt-in): leaf normals that don't come from one dome over the whole crown; bark lifted as always.
    mode "heads": a tree of separate rosette heads (Joshua tree): every leaf corner points out of the nearest of `centres`,
    + `up` x UP, so each head shades as its own ball. mode "solid": closed leaves with a real underside (rosette `solid`):
    the smooth geometric normal of each surface + `up` x UP. Both: the up part never below `floor` (SoftCrown lights the
    mesh normal on both faces: a normal pointing down is black from every side).
    own: atlas rects (u0, v0, u1, v1); in mode "heads" faces showing them keep their own geometric normal + own_up x UP (3D flowers)."""
    me = ob.data; uv = me.uv_layers[0].data
    mid = lambda p: [sum(uv[l].uv[i] for l in p.loop_indices) / p.loop_total for i in (0, 1)]
    mine = {p.index for p in me.polygons if p.material_index == 1 for m in [mid(p)] if any(r[0] <= m[0] <= r[2] and r[1] <= m[1] <= r[3] for r in own)} if own else set()
    if me.has_custom_normals: me.normals_split_custom_set([(0.0, 0.0, 0.0)] * len(me.loops))
    def lifted(n, up=up):
        n = (n + Vector((0.0, 0.0, up))).normalized()
        if n.z >= floor: return n
        h = Vector((n.x, n.y, 0.0)); h = h.normalized() if h.length > 1e-6 else Vector((1.0, 0.0, 0.0))
        return (h * (1.0 - floor * floor) ** 0.5 + Vector((0.0, 0.0, floor))).normalized()
    def out(q):
        d = q - min(centres, key=lambda c: (q - c).length_squared); return lifted(d.normalized() if d.length > 1e-6 else Vector((0.0, 0.0, 1.0)))
    if mode == "heads": align_card_winding(ob, None, out, mine)
    for p in me.polygons: p.use_smooth = True
    me.update(); loops = [n.vector.copy() for n in me.corner_normals]
    for p in me.polygons:
        if p.material_index != 1: continue
        for li in p.loop_indices:
            loops[li] = lifted(loops[li], own_up) if p.index in mine else out(me.vertices[me.loops[li].vertex_index].co) if mode == "heads" else lifted(loops[li])
    me.normals_split_custom_set(loops); lift_bark_normals(ob)
    return mode, len(centres)


def transfer_crown_normals(ob, kind, inflate=1.05, cluster=None, crown_mix=0.35, ref=None):
    """Crown-proxy normals on the leaf cards (_transfer_crown_normals), then lift_bark_normals on the bark."""
    dims = _transfer_crown_normals(ob, kind, inflate, cluster, crown_mix, ref)
    lift_bark_normals(ob)
    return dims


def _transfer_crown_normals(ob, kind, inflate=1.05, cluster=None, crown_mix=0.35, ref=None):
    """Apply proxy normals to leaf cards of `ob`; returns the proxy dimensions for reporting.
    cluster (m, ellipsoid/capsule/cone only): cards are binned into cells of that size and each leaf vertex's
    normal points out of ITS cell's card centroid, mixed with crown_mix of the crown proxy and a little
    up, so every leaf clump shades as its own small dome instead of the whole crown as one bubble.
    ref (object): the proxy is fitted to ref's leaves instead of ob's (lower LODs shade like the LOD they replace)."""
    if ob.data.has_custom_normals:  # re-run on a finished mesh: zero vectors = back to default normals
        ob.data.normals_split_custom_set([(0.0, 0.0, 0.0)] * len(ob.data.loops))
    if kind == "cone":  # analytic only: no proxy mesh, the card winding uses the same cone normal
        vids, pts = _leaf_points(ref or ob)
        lo = Vector((min(q.x for q in pts), min(q.y for q in pts), min(q.z for q in pts)))
        hi = Vector((max(q.x for q in pts), max(q.y for q in pts), max(q.z for q in pts)))
        c, r = (lo + hi) / 2, (hi - lo) / 2
        nf = _cone_fn(c, r)
        align_card_winding(ob, None, nf)
        return _analytic(ob, nf, cluster, crown_mix, tuple(round(2 * x, 2) for x in r))
    if kind == "dome":  # opt-in (K-H ground mounds: saltbush, bluebush): analytic like the cone, no proxy mesh
        # an ellipsoid centred LOW in the leaf bounds (DOME_C x the height above the bottom, top radius to the leaf top)
        # with an up bias: on a mound sitting on the ground the mid-height ellipsoid centre turned the side and back
        # normals horizontal / downward and those cards rendered near-black (Saltbush review, Main 2026-11-17)
        vids, pts = _leaf_points(ref or ob)
        lo = Vector((min(q.x for q in pts), min(q.y for q in pts), min(q.z for q in pts)))
        hi = Vector((max(q.x for q in pts), max(q.y for q in pts), max(q.z for q in pts)))
        c = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z + DOME_C * (hi.z - lo.z)))
        r = Vector((max((hi.x - lo.x) / 2, 1e-3), max((hi.y - lo.y) / 2, 1e-3), max(hi.z - c.z, 1e-3)))

        def nf(q):
            d = q - c; g = Vector((d.x / r.x ** 2, d.y / r.y ** 2, d.z / r.z ** 2))
            n = g.normalized() if g.length > 1e-9 else Vector((0.0, 0.0, 1.0))
            return (n + Vector((0.0, 0.0, DOME_UP))).normalized()
        align_card_winding(ob, None, nf)
        return _analytic(ob, nf, cluster, crown_mix, tuple(round(2 * x, 2) for x in r))
    if kind == "slab":  # opt-in (Park K-C clipped hedge sections, C1-park-pass4 YHC2 / PHC2): analytic, no proxy mesh
        # the ellipsoid normal leans toward the ends over the last third of a 3 m section (14 deg on the long faces,
        # 25 deg on the top, 30-70 deg on the end cards turned to the faces), so with the sun 30 deg off the face
        # normal one side of every joint of a run shaded 25-30 % darker than the other: a dark column per joint.
        # Here the long-axis component is scaled by 1 - max(sf, st): sf = smoothstep(SLAB) of |offset across| /
        # half-depth, st = the same of the height above the centre / half-height: the long faces (inner shell
        # included) and the top carry no long-axis lean; only the core of each end face still faces the end.
        vids, pts = _leaf_points(ref or ob)
        lo = Vector((min(q.x for q in pts), min(q.y for q in pts), min(q.z for q in pts)))
        hi = Vector((max(q.x for q in pts), max(q.y for q in pts), max(q.z for q in pts)))
        c, r = (lo + hi) / 2, (hi - lo) / 2
        r = Vector((max(r.x, 1e-3), max(r.y, 1e-3), max(r.z, 1e-3)))
        la, sa = (0, 1) if r.x >= r.y else (1, 0)

        def _ss(v):
            t = min(1.0, max(0.0, (v - SLAB[0]) / (SLAB[1] - SLAB[0]))); return t * t * (3.0 - 2.0 * t)

        def nf(q):
            d = q - c; g = Vector((d.x / r.x ** 2, d.y / r.y ** 2, d.z / r.z ** 2))
            g[la] *= 1.0 - max(_ss(abs(d[sa]) / r[sa]), _ss(d.z / r.z))
            return g.normalized() if g.length > 1e-9 else Vector((0.0, 0.0, 1.0))
        align_card_winding(ob, None, nf)
        return _analytic(ob, nf, cluster, crown_mix, tuple(round(2 * x, 2) for x in r))
    proxy = make_proxy(ob, kind, inflate, ref)
    for p in proxy.data.polygons:
        p.use_smooth = True
    align_card_winding(ob, proxy)
    vids = _leaf_points(ob)[0]; pts = _leaf_points(ref or ob)[1]  # ob's leaf vertices get the normals of ref's crown
    if kind in ("ellipsoid", "capsule"):
        # analytic: each leaf loop gets the ellipsoid gradient direction at its vertex,
        # (p - c) / r^2 with c / r = leaf-bounds centre / half extents; bark keeps its own normals
        lo = Vector((min(q.x for q in pts), min(q.y for q in pts), min(q.z for q in pts)))
        hi = Vector((max(q.x for q in pts), max(q.y for q in pts), max(q.z for q in pts)))
        c, r = (lo + hi) / 2, (hi - lo) / 2
        def nf(q):
            d = q - c
            return Vector((d.x / r.x ** 2, d.y / r.y ** 2, d.z / r.z ** 2)).normalized()
        dims = _analytic(ob, nf, cluster, crown_mix, tuple(round(2 * x, 2) for x in r))
        bpy.data.objects.remove(proxy, do_unlink=True)
        return dims
    # hull: Data Transfer from the shrink-wrapped proxy mesh
    vg = ob.vertex_groups.new(name="leaves"); vg.add(list(vids), 1.0, 'REPLACE')
    for p in ob.data.polygons:
        p.use_smooth = True  # bark was smooth already; leaf cards must be smooth to hold custom normals
    dt = ob.modifiers.new("crown_normals", 'DATA_TRANSFER')
    dt.object = proxy
    dt.use_loop_data = True
    dt.data_types_loops = {'CUSTOM_NORMAL'}
    dt.loop_mapping = 'POLYINTERP_NEAREST'
    dt.vertex_group = "leaves"
    dt.mix_mode = 'REPLACE'; dt.mix_factor = 1.0
    _apply_all(ob)
    ob.vertex_groups.remove(ob.vertex_groups["leaves"])
    dims = tuple(round(x, 2) for x in proxy.dimensions)
    bpy.data.objects.remove(proxy, do_unlink=True)
    return dims


def leaf_normal_spread(ob):
    """Sanity metric: mean |dot| between each leaf loop normal and its face normal. Flat cards = 1.0."""
    me = ob.data
    tot = n = 0.0
    for p in me.polygons:
        if p.material_index != 1:
            continue
        for li in p.loop_indices:
            tot += abs(me.corner_normals[li].vector.dot(p.normal)); n += 1
    return round(tot / max(1, n), 3)
