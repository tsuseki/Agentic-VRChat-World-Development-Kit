using System;
using System.Collections;
using System.Collections.Generic;
using System.Text.RegularExpressions;
using UnityEngine;

namespace AWDK.AgentTools
{
    /// <summary>
    /// Does every pillow, cushion and bolster rest like a real one. A soft good is the lowest transform whose name matches
    /// a pattern (default *Pillow*;*Cushion*;*Bolster*; a plural name such as "Cushions" is a group, not one).
    /// Blockers: CORNER_REST (the region within 1 cm of its lowest point spans under cornerShare of its width across its
    /// face: a point, not an edge or a face), HOVER (closest contact more than 1 cm above its support, or no support
    /// within 0.3 m), PENETRATION (more than 1 cm into its support or into what it leans on), NO_BACK (upright, its face
    /// within 45 deg of vertical, or a bolster, with nothing within 2 cm behind either face). Findings: LEAN (an upright
    /// pillow leaning on something outside 10-30 deg from vertical), SAME_POSE (same mesh, scale and rotation as another
    /// soft good within 4 m), BUDGET (not measured: the run hit budgetSeconds). Output: pillowrest.tsv.
    /// </summary>
    public static class PillowRestCheck
    {
        public const string Kind = "PillowRestCheck";
        public const string DefaultPatterns = "*Pillow*;*Cushion*;*Bolster*";

        /// <summary>rootPath null = whole scene. patterns: ';'-separated name globs. supportRoots null = whole scene.</summary>
        public static string Start(string rootPath, string outDir, string patterns = null, string supportRoots = null,
            float budgetSeconds = 60f, float cornerShare = 0.15f) =>
            Gate.Start(new PillowRestWork(patterns, supportRoots, budgetSeconds, cornerShare), rootPath, outDir);
        public static string Status() => JobRunner.Status(Kind);
        public static string Cancel() => JobRunner.Cancel(Kind);
        public static string RunBlocking(string rootPath, string outDir, string patterns = null, string supportRoots = null, double maxSeconds = 120) =>
            Gate.RunBlocking(new PillowRestWork(patterns, supportRoots, (float)maxSeconds, 0.15f), rootPath, outDir, maxSeconds);
    }

    /// <summary>
    /// Soft-good names: ';'-separated globs (* and ?), case-insensitive. A plural core ("Cushions", "Pillows_Sofa",
    /// "PillowsLeft": the core, a lower-case s, then the end, a non-letter or a capital) marks a group, not one soft good.
    /// </summary>
    internal sealed class SoftGoodNames
    {
        readonly List<Regex> match = new List<Regex>();
        readonly List<Regex> plural = new List<Regex>();

        public SoftGoodNames(string patterns)
        {
            foreach (var raw in (string.IsNullOrWhiteSpace(patterns) ? PillowRestCheck.DefaultPatterns : patterns).Split(';'))
            {
                var p = raw.Trim();
                if (p.Length == 0) continue;
                match.Add(new Regex("^" + Regex.Escape(p).Replace(@"\*", ".*").Replace(@"\?", ".") + "$", RegexOptions.IgnoreCase));
                var core = p.Trim('*', '?');
                if (core.Length > 0 && core.IndexOfAny(new[] { '*', '?' }) < 0)
                    plural.Add(new Regex("(?i:" + Regex.Escape(core) + ")s(?=$|[^a-z])"));
            }
        }

        public bool IsMatch(string name)
        {
            foreach (var g in plural)
                if (g.IsMatch(name)) return false;
            foreach (var r in match)
                if (r.IsMatch(name)) return true;
            return false;
        }

        /// <summary>The lowest transform from t up to (and including) the first swept root whose name matches; null = none.</summary>
        public Transform UnitOf(Transform t, List<Transform> roots)
        {
            for (; t != null; t = t.parent)
            {
                if (IsMatch(t.name)) return t;
                if (roots.Contains(t)) return null;
            }
            return null;
        }
    }

    /// <summary>
    /// Oriented size of a soft good from its largest renderer's mesh bounds. Index 0 is the thinnest world axis (a flat
    /// pillow's face normal), 2 the longest. A bolster has its two short sizes within 30 % and under 0.45 of its length.
    /// </summary>
    internal sealed class SoftShape
    {
        public MeshRenderer Main;
        public readonly Vector3[] Axis = new Vector3[3];
        public readonly float[] Size = new float[3];
        public readonly int[] Local = new int[3];

        public bool Bolster => Size[1] > 0 && Size[0] / Size[1] > 0.7f && Size[1] / Size[2] < 0.45f;
        public float Width => Size[2];

        public static SoftShape Of(IList<MeshRenderer> renderers)
        {
            SoftShape best = null;
            float bestVol = -1;
            foreach (var r in renderers)
            {
                var mf = r.GetComponent<MeshFilter>();
                if (mf == null || mf.sharedMesh == null) continue;
                var s = new SoftShape { Main = r };
                var m = r.localToWorldMatrix;
                var size = mf.sharedMesh.bounds.size;
                var cols = new Vector3[3];
                var len = new float[3];
                for (int i = 0; i < 3; i++)
                {
                    cols[i] = m.GetColumn(i);
                    len[i] = cols[i].magnitude * size[i];
                }
                var order = new[] { 0, 1, 2 };
                Array.Sort(order, (a, b) => len[a].CompareTo(len[b]));
                for (int k = 0; k < 3; k++)
                {
                    s.Local[k] = order[k];
                    s.Size[k] = len[order[k]];
                    s.Axis[k] = cols[order[k]].sqrMagnitude > 0 ? cols[order[k]].normalized : Vector3.zero;
                }
                float vol = s.Size[0] * s.Size[1] * s.Size[2];
                if (vol > bestVol) { bestVol = vol; best = s; }
            }
            return best;
        }

        /// <summary>Flat pillow: angle of its face from vertical (0 = upright, 90 = lying). Bolster: long axis from horizontal.</summary>
        public float TiltDeg => Bolster
            ? Mathf.Asin(Mathf.Clamp01(Mathf.Abs(Axis[2].y))) * Mathf.Rad2Deg
            : Mathf.Asin(Mathf.Clamp01(Mathf.Abs(Axis[0].y))) * Mathf.Rad2Deg;
    }

    internal sealed class PillowRestWork : GateCheck
    {
        const float Band = 0.01f, Tol = 0.01f, Reach = 0.3f, SinkSearch = 0.1f, BackReach = 0.02f, BackReport = 0.05f;
        const float UprightDeg = 45f, LeanMin = 10f, LeanMax = 30f, SamePoseDeg = 1f, SamePoseDist = 4f;
        const float SeatNormalY = 0.87f; // |normal.y| above this is a seat or a top, never a back
        const int MaxSamples = 24;

        readonly SoftGoodNames names;
        readonly string supportRoots;
        readonly float budget, cornerShare;
        readonly GeoCache geo = new GeoCache();
        readonly SurfaceIndex index = new SurfaceIndex();
        readonly RaycastHit[] hits = new RaycastHit[16];

        sealed class Unit
        {
            public Transform Root;
            public readonly List<MeshRenderer> Renderers = new List<MeshRenderer>();
            public SoftShape Shape;
            public readonly List<Vector3[]> World = new List<Vector3[]>();
            public Bounds Bounds;
            public float MinY;
            public bool SamePose;
        }

        public PillowRestWork(string patterns, string supportRoots, float budgetSeconds, float cornerShare)
        {
            names = new SoftGoodNames(patterns);
            this.supportRoots = supportRoots;
            budget = budgetSeconds > 0 ? budgetSeconds : 60f;
            this.cornerShare = cornerShare > 0 ? cornerShare : 0.15f;
        }

        public override string Kind => PillowRestCheck.Kind;
        public override string FileName => "pillowrest.tsv";
        protected override string Header =>
            "tilt_deg\tgap_m\tsink_m\tback_gap_m\tlow_extent_m\twidth_m\tshape\tsamples\tprop\tmesh\tsupport\tback\tposition";

        protected override IEnumerator Work(AgentJob job)
        {
            var clock = System.Diagnostics.Stopwatch.StartNew();
            var support = Gate.Roots(supportRoots, out string err);
            if (err != null) throw new ArgumentException("supportRoots: " + err);

            var units = new List<Unit>();
            var byRoot = new Dictionary<Transform, Unit>();
            foreach (var root in Roots)
                foreach (var r in root.GetComponentsInChildren<MeshRenderer>(false))
                {
                    if (!Gate.Drawn(r) || Gate.LowerLod(r)) continue;
                    var mf = r.GetComponent<MeshFilter>();
                    if (mf == null || mf.sharedMesh == null) continue;
                    var t = names.UnitOf(r.transform, Roots);
                    if (t == null) continue;
                    if (!byRoot.TryGetValue(t, out var u)) { byRoot[t] = u = new Unit { Root = t }; units.Add(u); }
                    if (!u.Renderers.Contains(r)) u.Renderers.Add(r);
                }

            for (int i = 0; i < units.Count; i++)
            {
                var u = units[i];
                Say(job, "soft goods", i + 1, units.Count);
                u.Shape = SoftShape.Of(u.Renderers);
                u.MinY = float.MaxValue;
                bool first = true;
                foreach (var r in u.Renderers)
                {
                    var g = geo.Get(r.GetComponent<MeshFilter>().sharedMesh);
                    var m = r.localToWorldMatrix;
                    var w = new Vector3[g.V.Length];
                    for (int v = 0; v < w.Length; v++)
                    {
                        w[v] = m.MultiplyPoint3x4(g.V[v]);
                        if (w[v].y < u.MinY) u.MinY = w[v].y;
                    }
                    u.World.Add(w);
                    if (first) { u.Bounds = r.bounds; first = false; } else u.Bounds.Encapsulate(r.bounds);
                }
                var pad = new Vector3(0.06f, 0.06f, 0.06f);
                index.Want(u.Bounds.min - pad - Vector3.up * Reach, u.Bounds.max + pad);
                if ((i & 15) == 15) yield return null;
            }
            MarkSamePose(units);

            var build = index.Build(job, Kind, support, geo);
            while (build.MoveNext()) yield return null;
            Physics.SyncTransforms();

            int upright = 0, unmeasured = 0;
            for (int i = 0; i < units.Count; i++)
            {
                var u = units[i];
                Say(job, "soft good", i + 1, units.Count);
                if (clock.Elapsed.TotalSeconds > budget)
                {
                    unmeasured++;
                    Row("BUDGET", true, false, float.NaN, float.NaN, float.NaN, float.NaN, float.NaN, float.NaN, "", 0,
                        Util.PathOf(u.Root), MeshName(u), "", "", u.Root.position);
                    continue;
                }
                if (u.Shape == null || u.World.Count == 0) continue;
                if (Measure(u)) upright++;
                yield return null;
            }
            Extra = string.Format(Util.Inv, "softgoods={0} upright={1} unmeasured={2} surfaceTris={3}", units.Count, upright, unmeasured, index.Triangles);
        }

        static string MeshName(Unit u) => u.Shape != null ? u.Shape.Main.GetComponent<MeshFilter>().sharedMesh.name : "";

        void MarkSamePose(List<Unit> units)
        {
            for (int a = 0; a < units.Count; a++)
            {
                var sa = units[a].Shape;
                if (sa == null) continue;
                var ta = sa.Main.transform;
                for (int b = a + 1; b < units.Count; b++)
                {
                    var sb = units[b].Shape;
                    if (sb == null) continue;
                    var tb = sb.Main.transform;
                    if (sa.Main.GetComponent<MeshFilter>().sharedMesh != sb.Main.GetComponent<MeshFilter>().sharedMesh) continue;
                    if ((ta.position - tb.position).sqrMagnitude > SamePoseDist * SamePoseDist) continue;
                    if ((ta.lossyScale - tb.lossyScale).magnitude > 0.01f * ta.lossyScale.magnitude) continue;
                    if (Quaternion.Angle(ta.rotation, tb.rotation) > SamePoseDeg) continue;
                    units[a].SamePose = units[b].SamePose = true;
                }
            }
        }

        /// <summary>Measures one soft good and writes its row. Returns true when it stands upright.</summary>
        bool Measure(Unit u)
        {
            var shape = u.Shape;
            var self = new HashSet<int>();
            foreach (var r in u.Renderers)
            {
                int k = index.IndexOf(r);
                if (k >= 0) self.Add(k);
            }

            // The lowest region: vertices within Band of the lowest one, plus every triangle edge crossing the band top.
            float top = u.MinY + Band;
            var low = new List<Vector3>();
            for (int ri = 0; ri < u.World.Count; ri++)
            {
                var w = u.World[ri];
                foreach (var p in w)
                    if (p.y <= top) low.Add(p);
                foreach (var idx in geo.Get(u.Renderers[ri].GetComponent<MeshFilter>().sharedMesh).Sub)
                {
                    if (idx == null) continue;
                    for (int k = 0; k + 2 < idx.Length; k += 3)
                    {
                        Cross(w[idx[k]], w[idx[k + 1]], top, low);
                        Cross(w[idx[k + 1]], w[idx[k + 2]], top, low);
                        Cross(w[idx[k + 2]], w[idx[k]], top, low);
                    }
                }
            }
            // Across its face for a flat pillow (a corner standing on its thickness is still a point), in plan for a bolster.
            float extent = shape.Bolster ? Extent(low, Vector3.right, Vector3.forward) : Extent(low, shape.Axis[1], shape.Axis[2]);

            // Support: vertical probes from the lowest region against the visible surface, then non-trigger colliders.
            float gap = float.NaN, sink = 0;
            string gapName = "", sinkName = "";
            int stride = Mathf.Max(1, (low.Count + MaxSamples - 1) / MaxSamples), samples = 0;
            for (int i = 0; i < low.Count; i += stride)
            {
                var p = low[i];
                samples++;
                index.Probe(p, self, Reach, SinkSearch, out float g, out float s, out string name);
                if (s > sink) { sink = s; sinkName = name; }
                if (s > 0) g = 0; // inside its support: in contact
                if (!float.IsNaN(g) && (float.IsNaN(gap) || g < gap)) { gap = g; gapName = name; }
                if (PhysRay(p + Vector3.up * 0.0005f, Vector3.down, Reach + 0.0005f, u.Root, true, out float cd, out string cn))
                {
                    cd = Mathf.Max(0, cd - 0.0005f);
                    if (float.IsNaN(gap) || cd < gap) { gap = cd; gapName = cn; }
                }
            }
            string supportName = sink > Tol ? sinkName : gapName;

            // Back: upright flat pillows and every bolster need something within BackReach behind one face.
            float tilt = shape.TiltDeg;
            bool upright = shape.Bolster || tilt < UprightDeg;
            float back = float.NaN;
            string backName = "";
            if (upright)
            {
                int dirs = shape.Bolster ? 2 : 1;
                for (int a = 0; a < dirs; a++)
                    for (int sgn = -1; sgn <= 1; sgn += 2)
                    {
                        var d = shape.Axis[a] * sgn;
                        float b = BackGap(u, self, d, shape.Size[a], out string bn);
                        if (!float.IsNaN(b) && (float.IsNaN(back) || b < back)) { back = b; backName = bn; }
                    }
            }

            var flags = new List<string>();
            if (extent < cornerShare * shape.Width) flags.Add("CORNER_REST");
            if (float.IsNaN(gap) || gap > Tol) flags.Add("HOVER");
            if (sink > Tol || (!float.IsNaN(back) && back < -Tol)) flags.Add("PENETRATION");
            if (upright && (float.IsNaN(back) || back > BackReach)) flags.Add("NO_BACK");
            int blockers = flags.Count;
            if (upright && !shape.Bolster && !float.IsNaN(back) && back <= BackReach && (tilt < LeanMin || tilt > LeanMax)) flags.Add("LEAN");
            if (u.SamePose) flags.Add("SAME_POSE");

            string cls = flags.Count == 0 ? "OK" : string.Join("|", flags);
            Row(cls, flags.Count > 0, blockers > 0, tilt, gap, sink, back, extent, shape.Width, shape.Bolster ? "bolster" : "flat", samples,
                Util.PathOf(u.Root), MeshName(u), supportName, backName, u.Root.position);
            return upright;
        }

        /// <summary>
        /// Gap from the face toward d to the nearest surface behind it (negative: inside it). Rays start inside the pillow
        /// from the face points above its lowest 3 cm; seats and tops (|normal.y| over 0.87) are not backs. NaN: nothing
        /// within BackReport.
        /// </summary>
        float BackGap(Unit u, HashSet<int> self, Vector3 d, float thickness, out string name)
        {
            name = "";
            float maxProj = float.MinValue;
            foreach (var w in u.World)
                foreach (var p in w)
                {
                    float q = Vector3.Dot(p, d);
                    if (q > maxProj) maxProj = q;
                }
            var face = new List<Vector3>();
            foreach (var w in u.World)
                foreach (var p in w)
                    if (Vector3.Dot(p, d) >= maxProj - 0.015f && p.y > u.MinY + 0.03f) face.Add(p);
            if (face.Count == 0) return float.NaN;
            float start = Mathf.Min(0.05f, 0.4f * thickness), best = float.NaN;
            int stride = Mathf.Max(1, (face.Count + MaxSamples - 1) / MaxSamples);
            for (int i = 0; i < face.Count; i += stride)
            {
                var o = face[i] - d * start;
                float len = start + BackReport;
                if (index.Ray(o, d, len, self, false, false, out float t, out int tri) && Mathf.Abs(index.Normal(tri).y) <= SeatNormalY)
                {
                    float g = t - start;
                    if (float.IsNaN(best) || g < best) { best = g; name = index.Owner(tri); }
                }
                if (PhysRay(o, d, len, u.Root, false, out float ct, out string cn))
                {
                    float g = ct - start;
                    if (float.IsNaN(best) || g < best) { best = g; name = cn; }
                }
            }
            return best;
        }

        /// <summary>Nearest non-trigger collider hit outside self. supportMode: top-facing only; else not a seat or top.</summary>
        bool PhysRay(Vector3 o, Vector3 d, float max, Transform self, bool supportMode, out float dist, out string name)
        {
            dist = float.MaxValue; name = null;
            int n = Physics.RaycastNonAlloc(o, d, hits, max, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            for (int i = 0; i < n; i++)
            {
                var h = hits[i];
                if (h.collider == null || h.collider.transform.IsChildOf(self)) continue;
                if (supportMode ? h.normal.y <= SurfaceIndex.Top : Mathf.Abs(h.normal.y) > SeatNormalY) continue;
                if (h.distance < dist) { dist = h.distance; name = Util.PathOf(h.collider.transform) + " (collider)"; }
            }
            return name != null;
        }

        static void Cross(Vector3 a, Vector3 b, float top, List<Vector3> into)
        {
            if ((a.y <= top) == (b.y <= top)) return;
            float t = (top - a.y) / (b.y - a.y);
            into.Add(Vector3.Lerp(a, b, t));
        }

        /// <summary>Diagonal of the 2-D box of the points along axes a and b.</summary>
        static float Extent(List<Vector3> pts, Vector3 a, Vector3 b)
        {
            if (pts.Count == 0) return 0;
            float a0 = float.MaxValue, a1 = float.MinValue, b0 = float.MaxValue, b1 = float.MinValue;
            foreach (var p in pts)
            {
                float x = Vector3.Dot(p, a), y = Vector3.Dot(p, b);
                if (x < a0) a0 = x;
                if (x > a1) a1 = x;
                if (y < b0) b0 = y;
                if (y > b1) b1 = y;
            }
            return Mathf.Sqrt((a1 - a0) * (a1 - a0) + (b1 - b0) * (b1 - b0));
        }
    }
}
