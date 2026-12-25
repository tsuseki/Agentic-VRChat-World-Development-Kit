"""CFG bloom=dict(kind="panicle" | "spike", ...) (tree_family_build.py, opt-in): 3D flowers for the _Bloom versions of desert
rosettes and canes. All levels are built from the same draws.
  kind "panicle" (agave): one flower stalk out of the rosette with flower heads on short side branches. A head is a closed lumpy
      core with an opaque atlas cell (a painted flower mass) and flower tufts (cut-out) standing out of it.
      base=0.31 (m, foot of the stalk, inside the rosette; >= 0.3 or the packer takes it for a trunk), h (top, m), r=(foot, top),
      lean, n heads, start (share of the stalk where they begin), len=(lowest, topmost side branch), rad=(lowest, topmost head
      radius), flat=0.42 (height / radius), tufts, patch = opaque cell, patch_m = real width it shows, fringe = tuft cell
      under=<cell>: rounder heads: a smaller core of `sides` sides whose underside shows that (dark) cell, `low` branchlet sprigs
      from the stalk's end out under it, and rim_n single 3D flowers and buds (cells rim=(open, bud), rim_rows per cell, rim_len,
      rim_fat) round the rim and below, so the lower outline is flowers and not a facet edge; the far levels build every second one
  kind "spike" (ocotillo): on the cane tips a thin stalk with separate 3D flowers, buds toward the top: share of the canes, len=(lo,
      hi) of the stalk, lean, n=(lo, hi) flowers, buds=(lo, hi) share, size (m, height of one flower cell), fat, bud_len, cells
      open=[..], bud, stalk, and their profiles open_rows (one per cell), bud_rows, stalk_rows (see piece()); far={level:
      dict(every, keep, grow, sides)}: which flowers a far level builds, how much larger, with which sides
  both: seed
Far pieces have the faces, cells and axes of their LOD0 twins, so each finds its twin and shares its lightmap chart. Also here: the
leafy strips of crown mode "cane" and the crown `bud`."""
import math, random
from types import SimpleNamespace
from mathutils import Vector
UP = Vector((0.0, 0.0, 1.0))


def frame(d):
    a = d.orthogonal().normalized(); return a, d.cross(a)


def body(bm, uvl, c, d, rings, n, rect, m, rng, lump=0.0, low=None):
    """closed body about d: rings [(along, radius), ...], the first and last with radius 0. Each face shows its own patch of the
    cell, unstretched (projected onto the face), upright, at true size (m = metres across the cell's width). n even. lump: every
    ring point moved in and out by up to that share of its radius (a lumpy flower head, no polygon outline). low = (cell, count): the
    lowest rings of faces show that cell instead (the shaded underside)"""
    a, b = frame(d); ph = rng.uniform(0, 6.28); top = rect; vs = []; R = max(r for _, r in rings)
    for i, (t, r) in enumerate(rings):
        if r <= 0: vs.append([bm.verts.new(c + d * t)] * n); continue
        row = []
        for k in range(n):
            z = ph + 2 * math.pi * (k + 0.5 * (i % 2 if lump else 0)) / n; q = r * (1 + rng.uniform(-lump, lump)) if lump else r
            row.append(bm.verts.new(c + d * (t + (rng.uniform(-lump, lump) * R * 0.45 if lump else 0)) + (a * math.cos(z) + b * math.sin(z)) * q))
        vs.append(row)
    for i, ((_, r0), (_, r1), v0, v1) in enumerate(zip(rings, rings[1:], vs, vs[1:])):
        tip = r0 <= 0 or r1 <= 0; rect = low[0] if low and i < low[1] else top; W, H = rect[2] - rect[0], rect[3] - rect[1]; mh = m * H / W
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


def piece(bm, uvl, p, d, L, rect, rows, roll=0.0, sides=(0, 1, 2), fat=1.0):
    """one separate flower, bud or stalk about d: a 3-sided tube through rows [(share of the length, half width in cell widths), ...].
    Every side shows the cell's middle strip at true proportions (L = the cell's height; fat = thicker than painted); where the painted flower is narrower than the
    strip the cut-out makes the outline (petal lips, stamens). sides: the far levels build only these, the same faces as in LOD0"""
    a, b = frame(d); W, H = rect[2] - rect[0], rect[3] - rect[1]; wm = L * W / H; vs = []; use = sorted({c for k in sides for c in (k, (k + 1) % 3)})
    for t, h in rows:
        r = 2 * h * wm * fat / math.sqrt(3); o = p + d * (L * t)
        vs.append({k: bm.verts.new(o + (a * math.cos(roll + 2.0944 * k) + b * math.sin(roll + 2.0944 * k)) * r) for k in use})
    for (t0, h0), (t1, h1), r0, r1 in zip(rows, rows[1:], vs, vs[1:]):
        for k in sides:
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


def spikes(bm, uvl, stems, F, cells, level, rng):
    """kind "spike": on each cane tip a thin stalk with separate open flowers and, toward the top, closed buds, spiralling round it.
    Nothing else: the sky shows between them. Each spike has its own length, lean, flower count, size and share of buds."""
    q = [[*cells[i]["rect"]] for i in F["open"]]; B, S = cells[F["bud"]]["rect"], cells[F["stalk"]]["rect"]; far = F.get("far", {}).get(level)
    for b in stems:
        pr = random.Random(rng.random())
        if pr.random() > F.get("share", 0.7): continue
        d0 = (b.pts[-1] - b.pts[-2]).normalized(); a, e = frame(d0); z = pr.uniform(0, 6.28); u = pr.random(); L = F["len"][0] + (F["len"][1] - F["len"][0]) * u
        d = (d0 + (a * math.cos(z) + e * math.sin(z)) * pr.uniform(0.05, F.get("lean", 0.3))).normalized(); c = b.pts[-1] - d0 * 0.03; a, e = frame(d)
        n = round(F["n"][0] + (F["n"][1] - F["n"][0]) * u); nb = round(n * pr.uniform(*F["buds"])); ph = pr.uniform(0, 6.28); sz = F["size"] * pr.uniform(0.88, 1.12)
        piece(bm, uvl, c, d, L, S, F["stalk_rows"], ph, (0, 1, 2) if far is None else (0, 1))
        for i in range(n):
            f = i / (n - 1); z = ph + 2.39996 * i + pr.uniform(-0.4, 0.4); o = a * math.cos(z) + e * math.sin(z); bud = i >= n - nb
            tilt = (1.15 - 0.95 * f ** 1.3) * pr.uniform(0.8, 1.2); g = (d * math.cos(tilt) + o * math.sin(tilt) + UP * pr.uniform(0.0, 0.35)).normalized()
            l = sz * (pr.uniform(0.92, 1.12) if not bud else F.get("bud_len", 0.62) * (1.1 - 0.5 * max(0.0, f - 0.6)) * pr.uniform(0.85, 1.1)); k = pr.randrange(len(q)); u_, v_ = frame(g); r = math.atan2(-v_.z, -u_.z) - 5.236 + pr.uniform(-0.3, 0.3)  # side 2, which the far levels leave out, faces down
            p = c + d * (L * (0.06 + 0.92 * f)) + o * (0.05 * sz); sides = (0, 1, 2)
            if far is not None:
                if (i % far["every"] >= far["keep"]): continue
                l *= far["grow"]; sides = far.get("sides", sides)
            piece(bm, uvl, p, g, l, B if bud else q[k], F["bud_rows"] if bud else F["open_rows"][k], r, sides, F.get("fat", 1.0))


def add(bm, uvl, branches, F, cells, tube, level, minz=0.0):
    """level = the builder's LOD number (0, 1 = near). tube(bm, branch, sides, lobe, cap) = the builder's bark tube."""
    rng = random.Random(F.get("seed", 9001)); n0 = len(bm.faces); near = level < 2
    if F["kind"] == "spike": spikes(bm, uvl, [b for b in branches if b.depth == 0 and b.pts[-1].z > minz], F, cells, level, rng)
    else:
        P = cells[F["patch"]]["rect"]; Q = cells[F["fringe"]]["rect"]; m = F["patch_m"]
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
            c = e - d * R * 0.12; U = F.get("under"); fw = pr.uniform(0.0, 6.28)
            if U is None:
                prof = [(0, 0), (fl * 0.45, 0.72), (fl * 1.0, 0.98), (fl * 1.7, 0.60), (fl * 1.95, 0)]
                body(bm, uvl, c, d, [(x * R, y * R * 0.86) for x, y in prof], 6, P, m, pr, 0.16)  # the tufts make the outline
            else:  # a smaller, rounder core with a dark underside; real single flowers and buds round the rim and below make the outline
                prof = [(0.04, 0), (fl * 0.50, 0.46), (fl * 1.05, 0.72), (fl * 1.65, 0.54), (fl * 1.9, 0)]
                body(bm, uvl, c, d, [(x * R, y * R * 0.86) for x, y in prof], F.get("sides", 8), P, m, pr, 0.16, (cells[U]["rect"], 2))
                a, b = frame(d); k = F.get("rim_n", 11); l = R * F.get("rim_len", 0.80); W, H = Q[2] - Q[0], Q[3] - Q[1]
                for j in range(F.get("low", 9)):  # branchlets with buds from the stalk's end out under the core, each its own cut-out sprig
                    y = fw + 6.2832 * (j + pr.uniform(-0.25, 0.25)) / F.get("low", 9); s = a * math.cos(y) + b * math.sin(y); g = (s + d * pr.uniform(0.05, 0.50)).normalized()
                    t = d.cross(s); t = (t + g.cross(t) * pr.uniform(-0.35, 0.35)).normalized(); w = R * pr.uniform(0.80, 1.0); x0 = pr.uniform(0.04, 0.46); q = c + s * (R * 0.08) - d * (R * 0.02); sl = R * pr.uniform(0.74, 0.92)
                    f_ = bm.faces.new([bm.verts.new(x) for x in (q - t * w * 0.14, q + t * w * 0.14, q + g * sl + t * w * 0.5, q + g * sl - t * w * 0.5)]); f_.material_index = 1
                    for lp, (x, v) in zip(f_.loops, ((x0 + 0.17, 0.44), (x0 + 0.33, 0.44), (x0 + 0.50, 1.0), (x0, 1.0))): lp[uvl].uv = (Q[0] + x * W, Q[1] + v * H)
                for j in range(k):
                    y = fw + 2.39996 * j + pr.uniform(-0.2, 0.2); s = a * math.cos(y) + b * math.sin(y); low = j % 3 == 2  # every third hangs lower
                    g = (s + d * (pr.uniform(-0.30, 0.0) if low else pr.uniform(0.05, 0.45))).normalized(); w = 1 if low or pr.random() < 0.35 else 0
                    ll = l * pr.uniform(0.85, 1.15) * (0.8 if w else 1.0); roll = pr.uniform(0, 6.28)
                    if not near and j % 2: continue
                    piece(bm, uvl, c + d * (R * fl * (0.45 if low else 0.8)) + s * (R * (0.22 if low else 0.36)), g, ll, cells[F["rim"][w]]["rect"], F["rim_rows"][w], roll, (0, 1, 2), F.get("rim_fat", 1.5))
            tufts(bm, uvl, c, d, R, R * fl * 1.95, F.get("tufts", 8), Q, pr)
    return len(bm.faces) - n0
