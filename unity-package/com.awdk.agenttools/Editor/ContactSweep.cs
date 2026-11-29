using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace AWDK.AgentTools
{
    /// <summary>
    /// Does each prop rest on the visible surface under it. Mesh vertices of the prop's underside against the drawn
    /// triangles and terrain below: no colliders, no bounding boxes. Per prop (see <see cref="Gate.UnitRoot"/>):
    /// FLOAT (nearest contact more than floatTol above its support), SUNK (a sample more than sinkTol under a top-facing
    /// opaque surface), NOSUPPORT (nothing top-facing within maxSupport below), JOINT (FLOAT or NOSUPPORT on a prop
    /// that declares Joint_* points: JointCheck measures it), OK. Output: contact.tsv.
    /// </summary>
    public static class ContactSweep
    {
        public const string Kind = "ContactSweep";

        /// <summary>rootPath null = every prop under a Props/Dressing/Furniture/Decor/Clutter ancestor. supportRoots null = whole scene.</summary>
        public static string Start(string rootPath, string outDir, string supportRoots = null,
            float floatTol = 0.01f, float sinkTol = 0.02f, float maxSupport = 0.6f) =>
            Gate.Start(new ContactCheck(supportRoots, floatTol, sinkTol, maxSupport), rootPath, outDir);
        public static string Status() => JobRunner.Status(Kind);
        public static string Cancel() => JobRunner.Cancel(Kind);
        public static string RunBlocking(string rootPath, string outDir, string supportRoots = null, double maxSeconds = 300) =>
            Gate.RunBlocking(new ContactCheck(supportRoots, 0.01f, 0.02f, 0.6f), rootPath, outDir, maxSeconds);
    }

    /// <summary>
    /// Does part of a prop's footprint hang past its support (a pot half over a pool edge). Share of the underside
    /// samples with no top-facing surface within supportGap below: OVERHANG (minShare or more, but not all),
    /// HANGING (none supported; JOINT when the prop declares joints), OK. Output: overhang.tsv.
    /// </summary>
    public static class OverhangCheck
    {
        public const string Kind = "OverhangCheck";

        public static string Start(string rootPath, string outDir, string supportRoots = null, float supportGap = 0.05f, float minShare = 0.10f) =>
            Gate.Start(new OverhangWork(supportRoots, supportGap, minShare), rootPath, outDir);
        public static string Status() => JobRunner.Status(Kind);
        public static string Cancel() => JobRunner.Cancel(Kind);
        public static string RunBlocking(string rootPath, string outDir, string supportRoots = null, double maxSeconds = 300) =>
            Gate.RunBlocking(new OverhangWork(supportRoots, 0.05f, 0.10f), rootPath, outDir, maxSeconds);
    }

    /// <summary>One prop: its drawn LOD0 renderers and sample points on its underside.</summary>
    internal sealed class PropUnit
    {
        public Transform Root;
        public readonly List<MeshRenderer> Renderers = new List<MeshRenderer>();
        public readonly List<Vector3> Samples = new List<Vector3>();
        public float MinY;
        public string Mesh = "";
    }

    internal abstract class SupportCheck : GateCheck
    {
        /// <summary>Underside band: vertices and faces within this height of the prop's lowest vertex are its footprint.</summary>
        protected const float Band = 0.03f;
        const float MinSpacing = 0.02f;
        const int MaxCandidates = 2000;

        readonly string supportRoots;
        protected readonly GeoCache Geo = new GeoCache();
        protected readonly SurfaceIndex Index = new SurfaceIndex();
        protected readonly List<PropUnit> Units = new List<PropUnit>();

        protected SupportCheck(string supportRoots) { this.supportRoots = supportRoots; }

        /// <summary>Collects the props and their samples, then indexes the surfaces within reach of the samples.</summary>
        protected IEnumerator Prepare(AgentJob job, int maxSamples, float below, float above)
        {
            var support = Gate.Roots(supportRoots, out string err);
            if (err != null) throw new System.ArgumentException("supportRoots: " + err);
            var byRoot = new Dictionary<Transform, PropUnit>();
            foreach (var root in Roots)
                foreach (var r in root.GetComponentsInChildren<MeshRenderer>(false))
                {
                    if (!Gate.Drawn(r) || Gate.LowerLod(r) || (RootPath == null && !Gate.UnderPropRoot(r.transform))) continue;
                    var mf = r.GetComponent<MeshFilter>();
                    if (mf == null || mf.sharedMesh == null) continue;
                    var unit = Gate.UnitRoot(r.transform, Roots);
                    if (!byRoot.TryGetValue(unit, out var u)) { byRoot[unit] = u = new PropUnit { Root = unit, Mesh = mf.sharedMesh.name }; Units.Add(u); }
                    if (!u.Renderers.Contains(r)) u.Renderers.Add(r);
                }
            for (int i = 0; i < Units.Count; i++)
            {
                Say(job, "samples", i + 1, Units.Count);
                Sample(Units[i], maxSamples);
                foreach (var p in Units[i].Samples)
                    Index.Want(new Vector3(p.x - 0.01f, p.y - below - 0.01f, p.z - 0.01f), new Vector3(p.x + 0.01f, p.y + above + 0.01f, p.z + 0.01f));
                yield return null;
            }
            var build = Index.Build(job, Kind, support, Geo);
            while (build.MoveNext()) yield return null;
        }

        protected HashSet<int> Self(PropUnit u)
        {
            var set = new HashSet<int>();
            foreach (var r in u.Renderers)
            {
                int i = Index.IndexOf(r);
                if (i >= 0) set.Add(i);
            }
            return set;
        }

        // Footprint candidates: vertices in the underside band, plus centroid and edge midpoints of every face lying in
        // it (a flat bottom on a smaller support touches in the middle, not at its corners). Then farthest-point picks.
        void Sample(PropUnit u, int maxSamples)
        {
            var world = new List<Vector3[]>();
            u.MinY = float.MaxValue;
            foreach (var r in u.Renderers)
            {
                var g = Geo.Get(r.GetComponent<MeshFilter>().sharedMesh);
                var m = r.localToWorldMatrix;
                var w = new Vector3[g.V.Length];
                for (int i = 0; i < w.Length; i++)
                {
                    w[i] = m.MultiplyPoint3x4(g.V[i]);
                    if (w[i].y < u.MinY) u.MinY = w[i].y;
                }
                world.Add(w);
            }
            float top = u.MinY + Band;
            var cand = new List<Vector3>();
            for (int ri = 0; ri < world.Count; ri++)
            {
                var w = world[ri];
                foreach (var p in w)
                    if (p.y <= top) cand.Add(p);
                foreach (var idx in Geo.Get(u.Renderers[ri].GetComponent<MeshFilter>().sharedMesh).Sub)
                {
                    if (idx == null) continue;
                    for (int k = 0; k + 2 < idx.Length; k += 3)
                    {
                        var a = w[idx[k]]; var b = w[idx[k + 1]]; var c = w[idx[k + 2]];
                        if (a.y > top || b.y > top || c.y > top) continue;
                        cand.Add((a + b + c) / 3f); cand.Add((a + b) * 0.5f); cand.Add((b + c) * 0.5f); cand.Add((c + a) * 0.5f);
                    }
                }
            }
            if (cand.Count == 0) return;
            int stride = (cand.Count + MaxCandidates - 1) / MaxCandidates;
            var pool = new List<Vector3>();
            int lowest = 0;
            for (int i = 0; i < cand.Count; i += stride)
            {
                pool.Add(cand[i]);
                if (cand[i].y < pool[lowest].y) lowest = pool.Count - 1;
            }
            var dist = new float[pool.Count];
            for (int i = 0; i < dist.Length; i++) dist[i] = float.MaxValue;
            int next = lowest;
            while (u.Samples.Count < maxSamples)
            {
                var pick = pool[next];
                u.Samples.Add(pick);
                float far = 0;
                for (int i = 0; i < pool.Count; i++)
                {
                    float dx = pool[i].x - pick.x, dz = pool[i].z - pick.z;
                    float d = dx * dx + dz * dz;
                    if (d < dist[i]) dist[i] = d;
                    if (dist[i] > far) { far = dist[i]; next = i; }
                }
                if (far < MinSpacing * MinSpacing) break;
            }
        }
    }

    internal sealed class ContactCheck : SupportCheck
    {
        const float SinkSearch = 0.3f;
        readonly float floatTol, sinkTol, maxSupport;

        public ContactCheck(string supportRoots, float floatTol, float sinkTol, float maxSupport) : base(supportRoots)
        {
            this.floatTol = floatTol; this.sinkTol = sinkTol; this.maxSupport = maxSupport;
        }

        public override string Kind => ContactSweep.Kind;
        public override string FileName => "contact.tsv";
        protected override string Header => "gap_m\tgap_max_m\tsink_m\tsamples\tunsupported\tmin_y\tscale\tprop\tmesh\tsupport\tposition";

        protected override IEnumerator Work(AgentJob job)
        {
            var prep = Prepare(job, 24, maxSupport, SinkSearch);
            while (prep.MoveNext()) yield return null;
            int scaled = 0;
            for (int i = 0; i < Units.Count; i++)
            {
                var u = Units[i];
                Say(job, "prop", i + 1, Units.Count);
                if (u.Samples.Count == 0) continue;
                var self = Self(u);
                float minGap = float.NaN, maxGap = float.NaN, maxSink = 0;
                int unsupported = 0;
                string support = "", sunkInto = "";
                foreach (var p in u.Samples)
                {
                    Index.Probe(p, self, maxSupport, SinkSearch, out float gap, out float sink, out string name);
                    if (sink > maxSink) { maxSink = sink; sunkInto = name; }
                    if (sink > 0) gap = 0; // inside its support: in contact
                    if (float.IsNaN(gap)) { unsupported++; continue; }
                    if (float.IsNaN(minGap) || gap < minGap) { minGap = gap; support = name; }
                    if (float.IsNaN(maxGap) || gap > maxGap) maxGap = gap;
                }
                string cls = maxSink > sinkTol ? "SUNK" : float.IsNaN(minGap) ? "NOSUPPORT" : minGap > floatTol ? "FLOAT" : "OK";
                if (cls == "SUNK") support = sunkInto;
                if ((cls == "FLOAT" || cls == "NOSUPPORT") && Gate.HasJoints(u.Root)) cls = "JOINT";
                var s = u.Root.lossyScale;
                if (Mathf.Abs(s.x - 1) > 0.01f || Mathf.Abs(s.y - 1) > 0.01f || Mathf.Abs(s.z - 1) > 0.01f) scaled++;
                bool bad = cls != "OK" && cls != "JOINT";
                Row(cls, bad, bad, minGap, maxGap, maxSink, u.Samples.Count, unsupported, u.MinY, s, Util.PathOf(u.Root), u.Mesh, support, u.Root.position);
                yield return null;
            }
            Extra = string.Format(Util.Inv, "props={0} scaled={1} surfaceTris={2}", Units.Count, scaled, Index.Triangles);
        }
    }

    internal sealed class OverhangWork : SupportCheck
    {
        const float Below = 0.35f;
        readonly float supportGap, minShare;

        public OverhangWork(string supportRoots, float supportGap, float minShare) : base(supportRoots)
        {
            this.supportGap = supportGap; this.minShare = minShare;
        }

        public override string Kind => OverhangCheck.Kind;
        public override string FileName => "overhang.tsv";
        protected override string Header => "unsupported_share\tsamples\tunsupported\tmin_y\tprop\tmesh\tsupport\thangs_at\tposition";

        protected override IEnumerator Work(AgentJob job)
        {
            var prep = Prepare(job, 40, Below, supportGap);
            while (prep.MoveNext()) yield return null;
            for (int i = 0; i < Units.Count; i++)
            {
                var u = Units[i];
                Say(job, "prop", i + 1, Units.Count);
                if (u.Samples.Count == 0) continue;
                var self = Self(u);
                int unsupported = 0;
                var hangs = Vector3.zero;
                string support = "";
                foreach (var p in u.Samples)
                {
                    Index.Probe(p, self, Below, supportGap, out float gap, out float sink, out string name);
                    if (sink > 0 || gap <= supportGap) support = name; // NaN gap compares false
                    else { unsupported++; hangs += p; }
                }
                float share = (float)unsupported / u.Samples.Count;
                string cls = unsupported == u.Samples.Count ? (Gate.HasJoints(u.Root) ? "JOINT" : "HANGING") : share >= minShare ? "OVERHANG" : "OK";
                Row(cls, cls == "OVERHANG" || cls == "HANGING", cls == "OVERHANG", share, u.Samples.Count, unsupported, u.MinY,
                    Util.PathOf(u.Root), u.Mesh, support, unsupported > 0 ? (object)(hangs / unsupported) : "", u.Root.position);
                yield return null;
            }
            Extra = string.Format(Util.Inv, "props={0} surfaceTris={1}", Units.Count, Index.Triangles);
        }
    }
}
