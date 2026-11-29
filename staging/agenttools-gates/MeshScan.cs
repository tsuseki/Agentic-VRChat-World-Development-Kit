using System;
using System.Collections;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace AWDK.AgentTools
{
    /// <summary>
    /// Mesh integrity scan of every distinct mesh under the roots (MeshFilter and SkinnedMeshRenderer, inactive included).
    /// Vertices are welded on a 0.1 mm grid in mesh space; triangles that collapse are counted as degenerate and ignored.
    /// Severity A: inverted closed part, winding edge, inward-facing triangle or normal flip. B: open edges. C: non-manifold only.
    /// "visible" = a culled face of an A or B defect has open air in front of it and a floor under that air, at one of the
    /// first 3 drawn instances. Output: meshscan.tsv.
    /// </summary>
    public static class MeshScan
    {
        public const string Kind = "MeshScan";
        /// <summary>Meshes with more triangles get a SKIPPED row instead of a scan.</summary>
        public static int MaxTriangles = 300000;

        public static string Start(string rootPath, string outDir) => Gate.Start(new MeshScanCheck(), rootPath, outDir);
        public static string Status() => JobRunner.Status(Kind);
        public static string Cancel() => JobRunner.Cancel(Kind);
        public static string RunBlocking(string rootPath, string outDir, double maxSeconds = 300) =>
            Gate.RunBlocking(new MeshScanCheck(), rootPath, outDir, maxSeconds);
    }

    internal sealed class MeshScanCheck : GateCheck
    {
        const float Reach = 0.75f, FloorBelow = 3f, Offset = 0.0002f;
        const int MaxInstances = 3;

        public override string Kind => MeshScan.Kind;
        public override string FileName => "meshscan.tsv";
        protected override string Header =>
            "visible\tmesh\tasset\tinstances\ttris\tsize\tparts\tclosed_parts\topen_edges\tnonmanifold\twinding_edges\tdegenerate_tris\tinverted_parts\tinward_tris\tinward_sampled\tnormal_flip\texposed\texample\texample_pos\tnote";

        internal struct Suspect { public int A, B, C, Sub; public bool Front; }
        internal struct Probe { public Vector3 O, N; }

        internal sealed class Item
        {
            public Mesh M;
            public string Example, Sev = "OK", Note = "";
            public Vector3 Pos;
            public int Inst, Tris, Parts, Closed, Open, NonMan, Wind, Degenerate, Inverted, Inward, Sampled, Flip, Exposed;
            public readonly List<MeshRenderer> Drawn = new List<MeshRenderer>();
            public readonly List<Suspect> Suspects = new List<Suspect>();
            public readonly List<Probe> Probes = new List<Probe>();
        }

        static readonly Vector3[] Dirs = MakeDirs();
        readonly GeoCache geo = new GeoCache();
        readonly SurfaceIndex index = new SurfaceIndex();

        static Vector3[] MakeDirs()
        {
            var list = new List<Vector3> { Vector3.up };
            foreach (float el in new[] { -35f, 10f, 50f })
                for (int a = 0; a < 8; a++)
                    list.Add(Quaternion.Euler(-el, a * 45f, 0) * Vector3.forward);
            return list.ToArray();
        }

        protected override IEnumerator Work(AgentJob job)
        {
            var map = new Dictionary<Mesh, Item>();
            var items = new List<Item>();
            foreach (var root in Roots)
            {
                foreach (var mf in root.GetComponentsInChildren<MeshFilter>(true))
                {
                    var it = Add(map, items, mf.sharedMesh, mf.transform);
                    var mr = mf.GetComponent<MeshRenderer>();
                    if (it != null && it.Drawn.Count < MaxInstances && Gate.Drawn(mr)) it.Drawn.Add(mr);
                }
                foreach (var sm in root.GetComponentsInChildren<SkinnedMeshRenderer>(true)) Add(map, items, sm.sharedMesh, sm.transform);
            }

            for (int i = 0; i < items.Count; i++)
            {
                Say(job, "mesh", i + 1, items.Count);
                var scan = Scan(items[i]);
                while (true)
                {
                    bool more;
                    try { more = scan.MoveNext(); }
                    catch (Exception e) { items[i].Sev = "ERROR"; items[i].Note = e.Message; break; }
                    if (!more) break;
                    yield return null;
                }
                yield return null;
            }

            // Which A and B defects can a player see: probe the culled side of the suspect triangles.
            var pending = new List<Item>();
            foreach (var it in items)
            {
                if ((it.Sev != "A" && it.Sev != "B") || it.Drawn.Count == 0) continue;
                MakeProbes(it);
                foreach (var p in it.Probes)
                    index.Want(p.O - new Vector3(Reach, Reach + FloorBelow, Reach), p.O + new Vector3(Reach, Reach, Reach));
                pending.Add(it);
            }
            var build = index.Build(job, Kind, Util.ResolveRoots(null), geo);
            while (build.MoveNext()) yield return null;
            for (int i = 0; i < pending.Count; i++)
            {
                Say(job, "exposure", i + 1, pending.Count);
                foreach (var p in pending[i].Probes)
                    if (Exposed(p)) pending[i].Exposed++;
                yield return null;
            }

            int visible = 0;
            foreach (var it in items)
            {
                bool defect = it.Sev == "A" || it.Sev == "B";
                string vis = !defect ? "" : it.Drawn.Count == 0 ? "n/a" : it.Exposed > 0 ? "yes" : "no";
                if (vis == "yes") visible++;
                var size = it.M.bounds.size;
                Row(it.Sev, it.Sev != "OK", vis == "yes" || it.Sev == "ERROR", vis, it.M.name, AssetDatabase.GetAssetPath(it.M), it.Inst, it.Tris,
                    string.Format(Util.Inv, "{0:0.###}x{1:0.###}x{2:0.###}", size.x, size.y, size.z),
                    it.Parts, it.Closed, it.Open, it.NonMan, it.Wind, it.Degenerate, it.Inverted, it.Inward, it.Sampled, it.Flip,
                    defect ? it.Exposed + "/" + it.Probes.Count : "", it.Example, it.Pos, it.Note);
            }
            Extra = string.Format(Util.Inv, "meshes={0} visible={1}", items.Count, visible);
        }

        static Item Add(Dictionary<Mesh, Item> map, List<Item> items, Mesh m, Transform t)
        {
            if (m == null || Util.IsEditorOnly(t)) return null;
            if (!map.TryGetValue(m, out var it))
            {
                map[m] = it = new Item { M = m, Example = Util.PathOf(t), Pos = t.position };
                items.Add(it);
            }
            it.Inst++;
            return it;
        }

        static int Find(int[] p, int x)
        {
            while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; }
            return x;
        }

        static long Key(int a, int b) => a < b ? ((long)a << 32) | (uint)b : ((long)b << 32) | (uint)a;

        static void AddEdge(Dictionary<long, int> e, int a, int b)
        {
            long key = Key(a, b);
            e.TryGetValue(key, out int v);
            e[key] = v + (a < b ? 1 : 1 << 16);
        }

        IEnumerator Scan(Item it)
        {
            var g = geo.Get(it.M);
            it.Tris = g.Tris;
            if (g.Tris > MeshScan.MaxTriangles) { it.Sev = "SKIPPED"; it.Note = "more than MeshScan.MaxTriangles"; return Done(); }
            if (g.V.Length == 0 && it.M.vertexCount > 0) { it.Sev = "SKIPPED"; it.Note = "vertices not readable"; return Done(); }
            return Topology(it, g, it.M.normals, it.M.bounds.size.magnitude);
        }

        static IEnumerator Done() { yield break; }

        /// <summary>Topology counts, severity and suspect triangles of one mesh (no Unity object is touched).</summary>
        internal static IEnumerator Topology(Item it, MeshGeo g, Vector3[] N, float diagonal)
        {
            var V = g.V;
            if (g.Tris == 0) yield break;
            bool hasN = N != null && N.Length == V.Length;

            // Flat triangle list; ends[s] = first triangle after submesh s.
            var T = new int[g.Tris * 3];
            var ends = new int[g.Sub.Length];
            int filled = 0;
            for (int s = 0; s < g.Sub.Length; s++)
            {
                if (g.Sub[s] != null) { Array.Copy(g.Sub[s], 0, T, filled, g.Sub[s].Length); filled += g.Sub[s].Length; }
                ends[s] = filled / 3;
            }

            var weld = new Dictionary<(int, int, int), int>(V.Length);
            var wid = new int[V.Length];
            int welded = 0;
            for (int i = 0; i < V.Length; i++)
            {
                var k = (Mathf.RoundToInt(V[i].x * 10000f), Mathf.RoundToInt(V[i].y * 10000f), Mathf.RoundToInt(V[i].z * 10000f));
                if (!weld.TryGetValue(k, out int id)) weld[k] = id = welded++;
                wid[i] = id;
                if ((i & 0x3FFF) == 0x3FFF) yield return null;
            }

            var parent = new int[welded];
            for (int i = 0; i < welded; i++) parent[i] = i;
            var edges = new Dictionary<long, int>(g.Tris * 2);
            var good = new List<int>(g.Tris);
            var flips = new List<int>();
            for (int t = 0; t < g.Tris; t++)
            {
                int i0 = T[3 * t], i1 = T[3 * t + 1], i2 = T[3 * t + 2];
                int a = wid[i0], b = wid[i1], c = wid[i2];
                if (a == b || b == c || a == c) { it.Degenerate++; continue; }
                good.Add(t);
                parent[Find(parent, a)] = Find(parent, b);
                parent[Find(parent, b)] = Find(parent, c);
                AddEdge(edges, a, b); AddEdge(edges, b, c); AddEdge(edges, c, a);
                if (hasN)
                {
                    var gn = Vector3.Cross(V[i1] - V[i0], V[i2] - V[i0]);
                    var vn = N[i0] + N[i1] + N[i2];
                    if (gn.sqrMagnitude > 1e-14f && vn.sqrMagnitude > 1e-10f && Vector3.Dot(gn.normalized, vn.normalized) < -0.05f) { it.Flip++; flips.Add(t); }
                }
                if ((t & 0x1FFF) == 0x1FFF) yield return null;
            }

            var openParts = new HashSet<int>();
            foreach (var kv in edges)
            {
                int f = kv.Value & 0xFFFF, bk = kv.Value >> 16;
                if (f + bk == 1) { it.Open++; openParts.Add(Find(parent, (int)(kv.Key >> 32))); }
                else if (f + bk > 2) it.NonMan++;
                else if (f == 2 || bk == 2) it.Wind++;
            }
            yield return null;

            var border = new List<int>();
            var wound = new List<int>();
            var parts = new Dictionary<int, List<int>>();
            foreach (int t in good)
            {
                int a = wid[T[3 * t]], b = wid[T[3 * t + 1]], c = wid[T[3 * t + 2]];
                int e0 = edges[Key(a, b)], e1 = edges[Key(b, c)], e2 = edges[Key(c, a)];
                if (e0 == 1 || e0 == 1 << 16 || e1 == 1 || e1 == 1 << 16 || e2 == 1 || e2 == 1 << 16) border.Add(t);
                else if (e0 == 2 || e0 == 2 << 16 || e1 == 2 || e1 == 2 << 16 || e2 == 2 || e2 == 2 << 16) wound.Add(t);
                int r = Find(parent, a);
                if (!parts.TryGetValue(r, out var list)) parts[r] = list = new List<int>();
                list.Add(t);
            }
            it.Parts = parts.Count;
            yield return null;

            var inward = new List<int>();
            float eps = Mathf.Max(1e-7f, 1e-5f * diagonal);
            int work = 0;
            foreach (var kv in parts)
            {
                var tl = kv.Value;
                if (openParts.Contains(kv.Key) || tl.Count < 4) continue;
                it.Closed++;
                var o = Vector3.zero;
                foreach (int t in tl) o += V[T[3 * t]];
                o /= tl.Count;
                double vol = 0;
                foreach (int t in tl) vol += Vector3.Dot(V[T[3 * t]] - o, Vector3.Cross(V[T[3 * t + 1]] - o, V[T[3 * t + 2]] - o)) / 6.0;
                if (vol < 0) it.Inverted++;
                // Parity: a ray from a triangle along its normal crosses the rest of its closed part an odd number of times
                // exactly when that normal points into the solid.
                int stride = (tl.Count + 299) / 300;
                for (int q = 0; q < tl.Count; q += stride)
                {
                    int t = tl[q];
                    var a = V[T[3 * t]]; var b = V[T[3 * t + 1]]; var c = V[T[3 * t + 2]];
                    var n = Vector3.Cross(b - a, c - a);
                    float area = n.magnitude;
                    if (area < 1e-10f) continue;
                    n /= area;
                    var origin = (a + b + c) / 3f + n * eps;
                    int cross = 0;
                    foreach (int u in tl)
                        if (u != t && Gate.RayTri(origin, n, V[T[3 * u]], V[T[3 * u + 1]], V[T[3 * u + 2]], out _)) cross++;
                    it.Sampled++;
                    if ((cross & 1) == 1) { it.Inward++; inward.Add(t); }
                    work += tl.Count;
                    if (work > 100000) { work = 0; yield return null; }
                }
            }

            it.Sev = it.Inverted > 0 || it.Wind > 0 || it.Inward > 0 || it.Flip > 0 ? "A" : it.Open > 0 ? "B" : it.NonMan > 0 ? "C" : "OK";
            Pick(it, T, ends, border, 8, false);
            Pick(it, T, ends, wound, 4, false);
            Pick(it, T, ends, inward, 8, false);
            Pick(it, T, ends, flips, 6, true);
        }

        static void Pick(Item it, int[] T, int[] ends, List<int> tris, int max, bool front)
        {
            int stride = Mathf.Max(1, (tris.Count + max - 1) / max);
            for (int i = 0; i < tris.Count; i += stride)
            {
                int t = tris[i], sub = 0;
                while (sub < ends.Length - 1 && t >= ends[sub]) sub++;
                it.Suspects.Add(new Suspect { A = T[3 * t], B = T[3 * t + 1], C = T[3 * t + 2], Sub = sub, Front = front });
            }
        }

        // One probe per suspect triangle and drawn instance, on the side that shows the defect: the culled back face
        // (a hole or an inside-out face), or the front face for a normal flip. Two-sided materials show no hole.
        void MakeProbes(Item it)
        {
            var V = geo.Get(it.M).V;
            foreach (var r in it.Drawn)
            {
                var m = r.localToWorldMatrix;
                bool flip = m.determinant < 0;
                var mats = r.sharedMaterials;
                foreach (var s in it.Suspects)
                {
                    if (Gate.TwoSided(s.Sub < mats.Length ? mats[s.Sub] : null)) continue;
                    var a = m.MultiplyPoint3x4(V[s.A]);
                    var b = m.MultiplyPoint3x4(V[flip ? s.C : s.B]);
                    var c = m.MultiplyPoint3x4(V[flip ? s.B : s.C]);
                    var n = Vector3.Cross(b - a, c - a).normalized;
                    if (n == Vector3.zero) continue;
                    if (!s.Front) n = -n;
                    it.Probes.Add(new Probe { O = (a + b + c) / 3f + n * Offset, N = n });
                }
            }
        }

        // Exposed: some direction on that side is clear for Reach (an eye fits there) and has a surface to stand on below.
        bool Exposed(Probe p)
        {
            foreach (var d in Dirs)
            {
                if (Vector3.Dot(d, p.N) < 0.25f) continue;
                if (index.Ray(p.O, d, Reach, null, false, false, out _, out _) || index.TerrainBlocks(p.O, d, Reach)) continue;
                var eye = p.O + d * Reach;
                if (index.Ray(eye, Vector3.down, FloorBelow, null, true, false, out _, out _)) return true;
                if (index.TerrainHeight(eye, out float h) && h <= eye.y && eye.y - h <= FloorBelow) return true;
            }
            return false;
        }
    }
}
