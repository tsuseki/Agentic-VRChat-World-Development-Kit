"""CFG bloom=dict(kind="panicle" | "spike", ...) (tree_family_build.py, opt-in): 3D flowers for the _Bloom versions of desert
rosettes and canes. Every flower mass is a closed low-poly body that shows an opaque atlas cell (a painted flower mass) at true
size; only the fringe of single flowers standing out of it is cut-out. All levels are built from the same draws.
  kind "panicle" (agave): one flower stalk out of the rosette with flat flower clusters on short side branches
      base=0.31 (m, foot of the stalk, inside the rosette; >= 0.3 or the packer takes it for a trunk), h (top, m), r=(foot, top),
      lean, n clusters, start (share of the stalk where they begin), len=(lowest, topmost side branch), rad=(lowest, topmost
      cluster radius), flat=0.42 (height / radius)
  kind "spike" (ocotillo): a pointed flower spike on the cane tips: share of the canes, len=(lo, hi), r, tubes per spike,
      tube (m, length of one flower)
  both: patch = opaque cell, patch_m = real width it shows, fringe = cut-out cell, seed
Far levels (2, 3): the same flower bodies (so each finds its LOD0 twin and shares its lightmap chart) and tufts, no horns, a
stalk of fewer sides. Also here: the leafy strips of crown mode "cane" and the crown `bud`."""
import math, random
from types import SimpleNamespace
from mathutils import Vector
UP = Vector((0.0, 0.0, 1.0))


def frame(d):
    a = d.orthogonal().normalized(); return a, d.cross(a)


def body(bm, uvl, c, d, rings, n, rect, m, rng, lump=0.0):
    """closed body about d: rings [(along, radius), ...], the first and last with radius 0. Each face shows its own patch of the
    cell, unstretched (projected onto the face), upright, at true size (m = metres across the cell's width). n even. lump: every
    ring point moved in and out by up to that share of its radius (a lumpy flower head, no polygon outline)"""
    a, b = frame(d); ph = rng.uniform(0, 6.28); W, H = rect[2] - rect[0], rect[3] - rect[1]; mh = m * H / W; vs = []; R = max(r for _, r in rings)
    for i, (t, r) in enumerate(rings):
        if r <= 0: vs.append([bm.verts.new(c + d * t)] * n); continue
        row = []
        for k in range(n):
            z = ph + 2 * math.pi * (k + 0.5 * (i % 2 if lump else 0)) / n; q = r * (1 + rng.uniform(-lump, lump)) if lump else r
            row.append(bm.verts.new(c + d * (t + (rng.uniform(-lump, lump) * R * 0.45 if lump else 0)) + (a * math.cos(z) + b * math.sin(z)) * q))
        vs.append(row)
    for (_, r0), (_, r1), v0, v1 in zip(rings, rings[1:], vs, vs[1:]):
        tip = r0 <= 0 or r1 <= 0
        for k in range(0, n, 2 if tip else 1):  # tips: two faces of the fan in one quad (the far-level cull takes quads only)
            j, l = (k + 1) % n, (k + 2) % n
            q = [v0[k], v1[l], v1[j], v1[k]] if r0 <= 0 else [v0[k], v0[j], v0[l], v1[k]] if r1 <= 0 else [v0[k], v0[j], v1[j], v1[k]]
            f = bm.faces.new(q); f.material_index = 1; P = [v.co for v in q]
            nf = (P[2] - P[0]).cross(P[3] - P[1]).normalized(); o = sum(P, Vector()) / 4; e = d - nf * nf.dot(d)
            if e.length < 0.2: e = o - c; e = e - nf * nf.dot(e)  # a level face: up the picture = outward
            e = e.normalized(); s = e.cross(nf); xy = [((p - o).dot(s) / m, (p - o).dot(e) / mh) for p in P]
            x0, y0 = min(x for x, _ in xy), min(y for _, y in xy); w, h = max(x for x, _ in xy) - x0, max(y for _, y in xy) - y0
            z = min(1.0, 0.98 / max(w, h, 1e-6)); ou, ov = rng.uniform(0, 1 - w * z), rng.uniform(0, 1 - h * z)
            for lp, (x, y) in zip(f.loops, xy): lp[uvl].uv = (rect[0] + (ou + (x - x0) * z) * W, rect[1] + (ov + (y - y0) * z) * H)


def leaf_bud(bm, uvl, p, d, r, B, cells):
    """crown `bud` (tree_family_build.py header): a closed five-sided cone of furled leaves standing on a stem top. Every face is
    the middle strip of one painted leaf (cell; w = the leaf's painted width at the four rows), so nothing of it is cut out."""
    a, b = frame(d); n = 5; q = cells[B["cell"]]["rect"]; L = B["len"]; r *= B.get("r", 1.2); rows = []
    for t, k in ((-0.12, 1.0), (0.30, 1.0), (0.68, 0.52), (1.0, 0.03)):
        rows.append([bm.verts.new(p + d * (L * t) + (a * math.cos(2 * math.pi * i / n) + b * math.sin(2 * math.pi * i / n)) * (r * k)) for i in range(n)])
    vs = (0.05, 0.42, 0.66, 0.86); um = (q[0] + q[2]) / 2
    for k in range(3):
        for i in range(n):
            j = (i + 1) % n; f = bm.faces.new((rows[k][i], rows[k][j], rows[k + 1][j], rows[k + 1][i])); f.material_index = 1
            for l, (s, kk) in zip(f.loops, ((-1, k), (1, k), (1, k + 1), (-1, k + 1))):
                l[uvl].uv = (um + s * 0.36 * B["w"][kk] * (q[2] - q[0]), q[1] + vs[kk] * (q[3] - q[1]))


def horn(bm, uvl, p, d, L, rect, half=((0.0, 0.10), (0.60, 0.10), (1.0, 0.27))):
    """one tubular flower: a 3-sided horn, narrow tube, flared mouth; the faces show the middle strip of the flower cell, so only
    the petals and stamens at the mouth are cut out"""
    a, b = frame(d); W, H = rect[2] - rect[0], rect[3] - rect[1]; wm = L * W / H; rows = []
    for t, h in half:
        r = 2 * h * wm / math.sqrt(3); o = p + d * (L * t)
        rows.append([bm.verts.new(o + (a * math.cos(2.0944 * k) + b * math.sin(2.0944 * k)) * r) for k in range(3)])
    for (t0, h0), (t1, h1), r0, r1 in zip(half, half[1:], rows, rows[1:]):
        for k in range(3):
            j = (k + 1) % 3; f = bm.faces.new((r0[k], r0[j], r1[j], r1[k])); f.material_index = 1
            for l, (x, y) in zip(f.loops, ((0.5 - h0, t0), (0.5 + h0, t0), (0.5 + h1, t1), (0.5 - h1, t1))): l[uvl].uv = (rect[0] + x * W, rect[1] + y * H)


def tufts(bm, uvl, c, d, R, h, n, rect, rng, v=(0.50, 1.0)):
    """the open flowers standing out of a flower head (R, height h): n separate tufts rooted inside it, over half of them leaning far
    out past the rim, the rest nearly upright from the dome, each with its own piece of the flower-tuft cell"""
    k = (n + 1) // 2 + n // 8  # of them round the rim
    a, b = frame(d); ph = rng.uniform(0, 6.28); W, H = rect[2] - rect[0], rect[3] - rect[1]
    for i in range(n):
        rim = i < k; z = ph + 2 * math.pi * (i + rng.uniform(-0.25, 0.25)) / (k if rim else n - k); o = a * math.cos(z) + b * math.sin(z); s = d.cross(o)
        g = (o * rng.uniform(1.0, 1.3) + d * rng.uniform(0.0, 0.5)).normalized() if rim else (d + o * rng.uniform(0.15, 0.5)).normalized()
        s = (s + g.cross(s) * rng.uniform(-0.3, 0.3)).normalized(); L = R * rng.uniform(0.62, 0.78); w = R * rng.uniform(0.85, 1.05)
        p = c + o * (R * (0.50 if rim else 0.30)) + d * (h * (rng.uniform(0.25, 0.6) if rim else 0.72)); x0 = rng.uniform(0.08, 0.44)
        f = bm.faces.new([bm.verts.new(x) for x in (p - s * w * 0.4, p + s * w * 0.4, p + g * L + s * w * 0.6, p + g * L - s * w * 0.6)]); f.material_index = 1
        for l, (x, y) in zip(f.loops, ((x0 + 0.08, v[0]), (x0 + 0.40, v[0]), (x0 + 0.48, v[1]), (x0, v[1]))): l[uvl].uv = (rect[0] + x * W, rect[1] + y * H)


def cane_strips(bm, uvl, branches, meshed, C, cells, keep=None):
    """crown mode "cane" (tree_family_build.py header): leaves along unbranched canes, two crossed quads per ring segment, each quad its
    own island (one wind anchor per piece). Returns no cards: they need no snapping, they are laid on the meshed axis
    (LOD0) or on LOD1's axis (LOD1 and every far level: the same quads, so each far one has its twin in the shipped mesh)."""
    rng = random.Random(C.get("seed", 7331)); live = C.get("cells", [0]); g = (keep or {}).get("grow", 1.0)
    for bi, b in enumerate(branches):
        if b.depth or bi not in meshed: continue
        pts = meshed[bi][0] if keep is None else [b.pts[k] for k in [*range(0, len(b.pts) - 1, 2), len(b.pts) - 1]]; pr = random.Random(rng.random()); base = C.get("start", 0.15)
        for p, q in zip(pts, pts[1:]):
            ax = q - p; L = ax.length; c = pr.choice(live); roll = pr.uniform(0, 1.57); flip = pr.random() < 0.5
            if q.z < base * 2 or L < 1e-3: continue
            if p.z < base: p = p + ax * ((base - p.z) / max(ax.z, 1e-6)); ax = q - p; L = ax.length
            d = ax / L; a, e = frame(d); r = cells[c]["rect"]; w = C["w"] * g / 2
            for k in (0, 1):
                z = roll + k * math.pi / 2; s = (a * math.cos(z) + e * math.sin(z)) * w; u0, u1 = (r[2], r[0]) if flip else (r[0], r[2])
                f = bm.faces.new([bm.verts.new(x) for x in (p - s, p + s, q + s, q - s)]); f.material_index = 1
                for l, uv in zip(f.loops, ((u0, r[1]), (u1, r[1]), (u1, r[3]), (u0, r[3]))): l[uvl].uv = uv
    return []


def add(bm, uvl, branches, F, cells, tube, level, minz=0.0):
    """level = the builder's LOD number (0, 1 = near). tube(bm, branch, sides, lobe, cap) = the builder's bark tube."""
    rng = random.Random(F.get("seed", 9001)); P = cells[F["patch"]]["rect"]; Q = cells[F["fringe"]]["rect"]; m = F["patch_m"]; n0 = len(bm.faces)
    near = level < 2
    if F["kind"] == "spike":
        stems = [b for b in branches if b.depth == 0 and b.pts[-1].z > minz]
        for b in stems:
            pr = random.Random(rng.random()); 
            if pr.random() > F.get("share", 0.7): continue
            d = (b.pts[-1] - b.pts[-2]).normalized(); L = pr.uniform(*F["len"]); r = F["r"] * pr.uniform(0.85, 1.15); c = b.pts[-1] - d * L * 0.25
            prof = [(0, 0), (0.18, 0.8), (0.42, 1.0), (1, 0)]
            body(bm, uvl, c, d, [(t * L, k * r) for t, k in prof], 6, P, m, pr)
            if not near: continue
            a, e = frame(d); ph = pr.uniform(0, 6.28); k = F.get("tubes", 3)
            for i in range(k):
                z = ph + 2.39996 * i; o = a * math.cos(z) + e * math.sin(z); t = 0.16 + 0.42 * i / max(1, k - 1)
                horn(bm, uvl, c + d * L * t + o * r * 0.55, (o + d * 0.55).normalized(), F.get("tube", 0.09) * pr.uniform(0.9, 1.1), Q)
    else:
        z0, h = F.get("base", 0.31), F["h"]; segs = 6 if near else 3 if level == 2 else 2; az = rng.uniform(0, 6.28); lean = F.get("lean", 0.05); r0, r1 = F["r"]
        ax = lambda t: Vector((math.cos(az), math.sin(az), 0.0)) * (lean * h * t * t) + UP * (z0 + (h - z0) * t)
        rad = lambda t: r0 + (r1 - r0) * t
        tube(bm, SimpleNamespace(depth=1, pts=[ax(i / segs) for i in range(segs + 1)], radii=[rad(i / segs) for i in range(segs + 1)]), 5 if near else 3, 0.0, True)
        n = F["n"]
        for i in range(n):
            pr = random.Random(rng.random()); f = i / (n - 1); t = F["start"] + (1.0 - F["start"]) * f ** 0.9
            L = F["len"][0] + (F["len"][1] - F["len"][0]) * f; R = (F["rad"][0] + (F["rad"][1] - F["rad"][0]) * f) * pr.uniform(0.88, 1.12); z = az + 2.39996 * i
            o = Vector((math.cos(z), math.sin(z), 0.0)); p = ax(t); top = i == n - 1
            e = p if top else p + o * L + UP * L * 0.42; d = UP if top else (UP + o * 0.22).normalized(); fl = F.get("flat", 0.42)
            if not top:
                mid = p + o * L * 0.55 + UP * L * 0.18
                tube(bm, SimpleNamespace(depth=2, pts=[p, mid, e] if near else [p, e], radii=[r1 * 0.75, r1 * 0.6, r1 * 0.5] if near else [r1 * 0.75, r1 * 0.5]), 3, 0.0, False)
            c = e - d * R * 0.12
            prof = [(0, 0), (fl * 0.45, 0.72), (fl * 1.0, 0.98), (fl * 1.7, 0.60), (fl * 1.95, 0)]
            body(bm, uvl, c, d, [(x * R, y * R * 0.86) for x, y in prof], 6, P, m, pr, 0.16)  # the tufts make the outline
            tufts(bm, uvl, c, d, R, R * fl * 1.95, F.get("tufts", 8), Q, pr)
    return len(bm.faces) - n0
