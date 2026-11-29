using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace AWDK.AgentTools
{
    /// <summary>Vertices and per-submesh triangle indices of a mesh (null entry: submesh is not triangles).</summary>
    internal sealed class MeshGeo
    {
        public Vector3[] V;
        public int[][] Sub;
        public int Tris;
    }

    internal sealed class GeoCache
    {
        readonly Dictionary<Mesh, MeshGeo> map = new Dictionary<Mesh, MeshGeo>();

        public MeshGeo Get(Mesh m)
        {
            if (map.TryGetValue(m, out var g)) return g;
            g = new MeshGeo { V = m.vertices, Sub = new int[m.subMeshCount][] };
            for (int s = 0; s < g.Sub.Length; s++)
            {
                if (m.GetTopology(s) != MeshTopology.Triangles) continue;
                g.Sub[s] = m.GetTriangles(s);
                g.Tris += g.Sub[s].Length / 3;
            }
            map[m] = g;
            return g;
        }
    }

    internal struct GateCell : IEquatable<GateCell>
    {
        public int L, X, Y, Z;
        public GateCell(int l, int x, int y, int z) { L = l; X = x; Y = y; Z = z; }
        public bool Equals(GateCell o) => X == o.X && Y == o.Y && Z == o.Z && L == o.L;
        public override bool Equals(object o) => o is GateCell k && Equals(k);
        public override int GetHashCode() { unchecked { return ((X * 73856093) ^ (Y * 19349663) ^ (Z * 83492791)) + L * 486187739; } }
    }

    /// <summary>
    /// World-space triangles of the drawn MeshRenderers (LOD0 only) near the points a check asked for with
    /// <see cref="Want"/>, in a hierarchical uniform grid, plus the active Terrains by height sample.
    /// This is the "visible surface": no colliders, no bounding boxes. Skinned meshes are not in it.
    /// </summary>
    internal sealed class SurfaceIndex
    {
        const float BaseCell = 0.25f, Lift = 0.0005f;
        const int MaxLevel = 16;
        /// <summary>A surface counts as top-facing (something can rest on it) when its normal.y exceeds this.</summary>
        public const float Top = 0.3f;

        public readonly List<MeshRenderer> Renderers = new List<MeshRenderer>();
        readonly Dictionary<int, int> indexOf = new Dictionary<int, int>();
        readonly List<Vector3> A = new List<Vector3>(), B = new List<Vector3>(), C = new List<Vector3>();
        readonly List<int> R = new List<int>();
        readonly List<bool> opaque = new List<bool>();
        readonly Dictionary<GateCell, List<int>> grid = new Dictionary<GateCell, List<int>>();
        readonly bool[] used = new bool[MaxLevel + 1];
        readonly HashSet<long> want = new HashSet<long>();
        readonly List<int> scratch = new List<int>();
        Bounds wantBounds;
        bool any;
        Terrain[] terrains = Array.Empty<Terrain>();

        public int Triangles => R.Count;

        static long Coarse(int x, int y, int z) =>
            ((long)(x + 1048576) & 0x1FFFFF) | (((long)(y + 1048576) & 0x1FFFFF) << 21) | (((long)(z + 1048576) & 0x1FFFFF) << 42);

        /// <summary>Marks a world box whose surfaces the check will query (1 m cells).</summary>
        public void Want(Vector3 min, Vector3 max)
        {
            for (int x = Mathf.FloorToInt(min.x); x <= Mathf.FloorToInt(max.x); x++)
                for (int y = Mathf.FloorToInt(min.y); y <= Mathf.FloorToInt(max.y); y++)
                    for (int z = Mathf.FloorToInt(min.z); z <= Mathf.FloorToInt(max.z); z++)
                        want.Add(Coarse(x, y, z));
            var b = new Bounds();
            b.SetMinMax(min, max);
            if (any) wantBounds.Encapsulate(b); else { wantBounds = b; any = true; }
        }

        bool Wanted(Vector3 min, Vector3 max)
        {
            int x0 = Mathf.FloorToInt(min.x), x1 = Mathf.FloorToInt(max.x), y0 = Mathf.FloorToInt(min.y), y1 = Mathf.FloorToInt(max.y),
                z0 = Mathf.FloorToInt(min.z), z1 = Mathf.FloorToInt(max.z);
            if ((x1 - x0 + 1L) * (y1 - y0 + 1L) * (z1 - z0 + 1L) > 64) return true;
            for (int x = x0; x <= x1; x++)
                for (int y = y0; y <= y1; y++)
                    for (int z = z0; z <= z1; z++)
                        if (want.Contains(Coarse(x, y, z))) return true;
            return false;
        }

        /// <summary>Collects the wanted triangles under supportRoots. Call after every <see cref="Want"/>.</summary>
        public IEnumerator Build(AgentJob job, string kind, List<Transform> supportRoots, GeoCache geo)
        {
            var ts = new List<Terrain>();
            foreach (var t in Terrain.activeTerrains)
                if (t != null && t.terrainData != null) ts.Add(t);
            terrains = ts.ToArray();
            if (!any) yield break;
            var seen = new HashSet<int>();
            var list = new List<MeshRenderer>();
            foreach (var root in supportRoots)
                foreach (var r in root.GetComponentsInChildren<MeshRenderer>(false))
                    if (seen.Add(r.GetInstanceID())) list.Add(r);
            int work = 0;
            for (int i = 0; i < list.Count; i++)
            {
                var r = list[i];
                if ((i & 63) == 0)
                {
                    job.Progress = string.Format(Util.Inv, "{0} surfaces {1}/{2} tris={3}", kind, i, list.Count, R.Count);
                    yield return null;
                }
                if (!Gate.Drawn(r) || !r.bounds.Intersects(wantBounds) || Gate.LowerLod(r)) continue;
                var mf = r.GetComponent<MeshFilter>();
                if (mf == null || mf.sharedMesh == null) continue;
                var g = geo.Get(mf.sharedMesh);
                if (g.V.Length == 0) continue;
                var m = r.localToWorldMatrix;
                bool flip = m.determinant < 0;
                var w = new Vector3[g.V.Length];
                for (int v = 0; v < w.Length; v++) w[v] = m.MultiplyPoint3x4(g.V[v]);
                var mats = r.sharedMaterials;
                int ri = -1;
                for (int s = 0; s < g.Sub.Length; s++)
                {
                    var idx = g.Sub[s];
                    if (idx == null) continue;
                    var mat = s < mats.Length ? mats[s] : null;
                    bool solid = mat == null || mat.renderQueue <= 2500;
                    for (int k = 0; k + 2 < idx.Length; k += 3)
                    {
                        var a = w[idx[k]]; var b = w[idx[k + (flip ? 2 : 1)]]; var c = w[idx[k + (flip ? 1 : 2)]];
                        var mn = Vector3.Min(a, Vector3.Min(b, c));
                        var mx = Vector3.Max(a, Vector3.Max(b, c));
                        if (Wanted(mn, mx))
                        {
                            if (ri < 0) { ri = Renderers.Count; Renderers.Add(r); indexOf[r.GetInstanceID()] = ri; }
                            Insert(a, b, c, mn, mx, ri, solid);
                        }
                        if (++work >= 20000) { work = 0; yield return null; }
                    }
                }
            }
        }

        static float Size(int level) => BaseCell * (1 << level);
        static int Cell(float v, int level) => (int)Math.Floor(v / Size(level));

        void Insert(Vector3 a, Vector3 b, Vector3 c, Vector3 mn, Vector3 mx, int renderer, bool solid)
        {
            int t = R.Count;
            A.Add(a); B.Add(b); C.Add(c); R.Add(renderer); opaque.Add(solid);
            var ext = mx - mn;
            float e = Mathf.Max(ext.x, Mathf.Max(ext.y, ext.z));
            int l = 0;
            while (l < MaxLevel && Size(l) < e) l++;
            used[l] = true;
            for (int x = Cell(mn.x, l); x <= Cell(mx.x, l); x++)
                for (int y = Cell(mn.y, l); y <= Cell(mx.y, l); y++)
                    for (int z = Cell(mn.z, l); z <= Cell(mx.z, l); z++)
                    {
                        var k = new GateCell(l, x, y, z);
                        if (!grid.TryGetValue(k, out var cell)) grid[k] = cell = new List<int>(4);
                        cell.Add(t);
                    }
        }

        void Collect(Vector3 mn, Vector3 mx)
        {
            scratch.Clear();
            for (int l = 0; l <= MaxLevel; l++)
            {
                if (!used[l]) continue;
                for (int x = Cell(mn.x, l); x <= Cell(mx.x, l); x++)
                    for (int y = Cell(mn.y, l); y <= Cell(mx.y, l); y++)
                        for (int z = Cell(mn.z, l); z <= Cell(mx.z, l); z++)
                            if (grid.TryGetValue(new GateCell(l, x, y, z), out var cell)) scratch.AddRange(cell);
            }
        }

        /// <summary>Index of a renderer in <see cref="Renderers"/>, or -1 when none of its triangles was wanted.</summary>
        public int IndexOf(Renderer r) => r != null && indexOf.TryGetValue(r.GetInstanceID(), out int i) ? i : -1;

        public HashSet<int> IndicesUnder(Transform root)
        {
            var set = new HashSet<int>();
            if (root == null) return set;
            foreach (var r in root.GetComponentsInChildren<MeshRenderer>(true))
            {
                int i = IndexOf(r);
                if (i >= 0) set.Add(i);
            }
            return set;
        }

        public Vector3 Normal(int tri) => Vector3.Cross(B[tri] - A[tri], C[tri] - A[tri]).normalized;
        public string Owner(int tri) => Util.PathOf(Renderers[R[tri]].transform);

        /// <summary>Nearest hit along a ray of at most 4 m (d unit length). Keep rays short: cost grows with the box they span.</summary>
        public bool Ray(Vector3 o, Vector3 d, float max, HashSet<int> skip, bool topOnly, bool opaqueOnly, out float dist, out int tri)
        {
            dist = float.MaxValue; tri = -1;
            var end = o + d * max;
            Collect(Vector3.Min(o, end), Vector3.Max(o, end));
            for (int i = 0; i < scratch.Count; i++)
            {
                int t = scratch[i];
                if (opaqueOnly && !opaque[t]) continue;
                if (skip != null && skip.Contains(R[t])) continue;
                if (!Gate.RayTri(o, d, A[t], B[t], C[t], out float u) || u > max || u >= dist) continue;
                if (topOnly && Normal(t).y <= Top) continue;
                dist = u; tri = t;
            }
            return tri >= 0;
        }

        /// <summary>Nearest surface point within radius, among renderers not in skip (and in only, when given).</summary>
        public bool Nearest(Vector3 p, float radius, HashSet<int> skip, HashSet<int> only, out float dist, out Vector3 point, out int tri)
        {
            var rr = new Vector3(radius, radius, radius);
            Collect(p - rr, p + rr);
            float best = radius * radius;
            tri = -1; point = p;
            for (int i = 0; i < scratch.Count; i++)
            {
                int t = scratch[i];
                if (skip != null && skip.Contains(R[t])) continue;
                if (only != null && !only.Contains(R[t])) continue;
                var q = Gate.ClosestOnTriangle(p, A[t], B[t], C[t]);
                float d2 = (q - p).sqrMagnitude;
                if (d2 <= best) { best = d2; tri = t; point = q; }
            }
            dist = Mathf.Sqrt(best);
            return tri >= 0;
        }

        /// <summary>World height of the terrain surface nearest to p.y at p's XZ. Terrain holes are not read.</summary>
        public bool TerrainHeight(Vector3 p, out float height)
        {
            height = 0;
            bool found = false;
            foreach (var t in terrains)
            {
                if (t == null) continue;
                var tp = t.GetPosition();
                var size = t.terrainData.size;
                if (p.x < tp.x || p.z < tp.z || p.x > tp.x + size.x || p.z > tp.z + size.z) continue;
                float y = tp.y + t.SampleHeight(p);
                if (!found || Mathf.Abs(y - p.y) < Mathf.Abs(height - p.y)) { height = y; found = true; }
            }
            return found;
        }

        public bool TerrainBlocks(Vector3 o, Vector3 d, float max)
        {
            if (terrains.Length == 0) return false;
            for (float t = 0.15f; t <= max; t += 0.15f)
                if (TerrainHeight(o + d * t, out float h) && (o + d * t).y < h) return true;
            return false;
        }

        /// <summary>
        /// Vertical probe at a point on the underside of a prop.
        /// gap: distance down to the nearest top-facing surface within below (NaN: none).
        /// sink: depth under an opaque top-facing surface that is the first surface above, within above (0: none).
        /// Transparent surfaces carry things (glass, water) but never count as something a prop is sunk into.
        /// </summary>
        public void Probe(Vector3 p, HashSet<int> skip, float below, float above, out float gap, out float sink, out string support)
        {
            gap = float.NaN; sink = 0; support = "";
            if (Ray(p + Vector3.up * Lift, Vector3.down, below + Lift, skip, true, false, out float d, out int td))
            {
                gap = Mathf.Max(0, d - Lift);
                support = Owner(td);
            }
            bool upHit = Ray(p, Vector3.up, above, skip, false, true, out float u, out int tu);
            if (upHit && Normal(tu).y > Top) { sink = u; support = Owner(tu); }
            if (!TerrainHeight(p, out float h)) return;
            float dy = p.y - h;
            if (dy >= -Lift)
            {
                if (dy <= below && (float.IsNaN(gap) || dy < gap)) { gap = Mathf.Max(0, dy); support = "<terrain>"; }
            }
            else if (-dy <= above && !(upHit && u < -dy) && -dy > sink) { sink = -dy; support = "<terrain>"; }
        }
    }
}
