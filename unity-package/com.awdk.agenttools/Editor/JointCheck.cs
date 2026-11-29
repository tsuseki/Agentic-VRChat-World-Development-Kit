using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Text.RegularExpressions;
using UnityEditor;
using UnityEngine;

namespace AWDK.AgentTools
{
    /// <summary>
    /// Declared joints. Every transform named Joint_&lt;name&gt; under the roots is a point where its parent part must
    /// touch something else. Measured: the point to the nearest drawn surface (or terrain) that is not on or under the
    /// joint's parent. Classes: OPEN (gap above the maximum), DEEP (embedded deeper than allowed), NO_TARGET (nothing
    /// within <see cref="SearchRadius"/>), DETACHED (the point is not on its own part), MISSING (declared in the model
    /// sidecar, absent in the scene instance), BAD_SPEC, OK. Output: joints.tsv.
    ///
    /// Limits per joint, first match wins:
    /// 1. name suffix: Joint_&lt;name&gt;[__g&lt;mm&gt;][__e&lt;mm&gt;][__to_&lt;Target&gt;], decimals as "p" (g0p5 = 0.5 mm);
    ///    __to_ restricts the target to renderers whose hierarchy path contains Target (case-insensitive);
    /// 2. sidecar &lt;Model&gt;.model.json next to the model file of the nearest prefab instance:
    ///    {"joints":[{"name":"...","attaches_to":"...","max_gap_m":0.002,"embed_m":0.02}]};
    /// 3. defaults: gap 2 mm, embed 20 mm.
    /// A trailing ".001" or " (1)" on the object name is ignored.
    /// </summary>
    public static class JointCheck
    {
        public const string Kind = "JointCheck";
        public const string Prefix = "Joint_";
        public const string SidecarSuffix = ".model.json";
        public const float DefaultGap = 0.002f, DefaultEmbed = 0.02f;
        public static float SearchRadius = 0.25f;
        /// <summary>A joint point farther than this from its own part's surface is DETACHED.</summary>
        public static float MaxOwnDistance = 0.01f;

        public static string Start(string rootPath, string outDir) => Gate.Start(new JointWork(), rootPath, outDir);
        public static string Status() => JobRunner.Status(Kind);
        public static string Cancel() => JobRunner.Cancel(Kind);
        public static string RunBlocking(string rootPath, string outDir, double maxSeconds = 120) =>
            Gate.RunBlocking(new JointWork(), rootPath, outDir, maxSeconds);
    }

    internal sealed class JointWork : GateCheck
    {
        static readonly Regex CopySuffix = new Regex(@"(\.\d{3}| \(\d+\))$");

        sealed class Spec { public float Gap = JointCheck.DefaultGap, Embed = JointCheck.DefaultEmbed; public string AttachesTo = ""; }

        sealed class Joint
        {
            public Transform T;
            public string Name, Target, Source = "default", Model = "", Error;
            public Spec Spec = new Spec();
        }

        public override string Kind => JointCheck.Kind;
        public override string FileName => "joints.tsv";
        protected override string Header =>
            "joint\tgap_mm\tembed_mm\tmax_gap_mm\tmax_embed_mm\ttarget\tattaches_to\tspec\town_dist_mm\teditor_only\tactive\towner\tposition\tmodel";

        readonly Dictionary<string, Dictionary<string, Spec>> sidecars = new Dictionary<string, Dictionary<string, Spec>>();
        readonly Dictionary<string, string> sidecarErrors = new Dictionary<string, string>();

        protected override IEnumerator Work(AgentJob job)
        {
            var joints = new List<Joint>();
            var instances = new List<Transform>();
            int n = 0;
            foreach (var root in Roots)
                foreach (var t in root.GetComponentsInChildren<Transform>(true))
                {
                    if ((++n & 511) == 0) { Say(job, "objects", n, n); yield return null; }
                    if (t.name.StartsWith(JointCheck.Prefix, StringComparison.Ordinal)) joints.Add(Read(t));
                    else if (PrefabUtility.IsAnyPrefabInstanceRoot(t.gameObject)) instances.Add(t);
                }

            var index = new SurfaceIndex();
            float r = JointCheck.SearchRadius;
            foreach (var j in joints) index.Want(j.T.position - Vector3.one * r, j.T.position + Vector3.one * r);
            var build = index.Build(job, Kind, Util.ResolveRoots(null), new GeoCache());
            while (build.MoveNext()) yield return null;

            int untagged = 0;
            for (int i = 0; i < joints.Count; i++)
            {
                var j = joints[i];
                Say(job, "joint", i + 1, joints.Count);
                var p = j.T.position;
                var self = index.IndicesUnder(j.T.parent);
                HashSet<int> only = null;
                if (!string.IsNullOrEmpty(j.Target))
                {
                    only = new HashSet<int>();
                    for (int k = 0; k < index.Renderers.Count; k++)
                        if (Util.PathOf(index.Renderers[k].transform).IndexOf(j.Target, StringComparison.OrdinalIgnoreCase) >= 0) only.Add(k);
                }

                float own = self.Count > 0 && index.Nearest(p, r, null, self, out float od, out _, out _) ? od : float.NaN;
                float gap = float.NaN, embed = float.NaN;
                string target = "";
                if (index.Nearest(p, r, self, only, out float d, out var q, out int tri))
                {
                    bool inside = Vector3.Dot(p - q, index.Normal(tri)) < 0;
                    gap = inside ? 0 : d; embed = inside ? d : 0;
                    target = index.Owner(tri);
                }
                if (only == null && index.TerrainHeight(p, out float h) && Mathf.Abs(p.y - h) <= r && (target == "" || Mathf.Abs(p.y - h) < Mathf.Max(gap, embed)))
                {
                    gap = Mathf.Max(0, p.y - h); embed = Mathf.Max(0, h - p.y);
                    target = "<terrain>";
                }

                bool active = j.T.gameObject.activeInHierarchy;
                bool hasOwn = j.T.parent != null && j.T.parent.GetComponentInChildren<MeshRenderer>(true) != null;
                bool detached = hasOwn && !(own <= JointCheck.MaxOwnDistance);
                string cls = j.Error != null ? "BAD_SPEC" : !active ? "INACTIVE" : detached ? "DETACHED" : target == "" ? "NO_TARGET"
                    : gap > j.Spec.Gap ? "OPEN" : embed > j.Spec.Embed ? "DEEP" : "OK";
                bool bad = cls != "OK" && cls != "INACTIVE";
                bool tagged = Util.IsEditorOnly(j.T);
                if (!tagged) untagged++;
                Row(cls, bad, bad, j.Name, Gate.Mm(gap), Gate.Mm(embed), Gate.Mm(j.Spec.Gap), Gate.Mm(j.Spec.Embed),
                    target, j.Spec.AttachesTo, j.Error ?? j.Source, Gate.Mm(own), tagged ? "yes" : "no", active ? "yes" : "no",
                    j.T.parent != null ? Util.PathOf(j.T.parent) : "", p, j.Model);
                yield return null;
            }

            // Joints a model declares must exist on every instance of it.
            int checkedInstances = 0;
            foreach (var inst in instances)
            {
                string model = PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(inst.gameObject);
                var declared = Sidecar(model);
                if (declared == null || declared.Count == 0) continue;
                checkedInstances++;
                var present = new HashSet<string>();
                foreach (var t in inst.GetComponentsInChildren<Transform>(true))
                    if (t.name.StartsWith(JointCheck.Prefix, StringComparison.Ordinal)) present.Add(BaseName(t.name));
                foreach (var name in declared.Keys)
                    if (!present.Contains(name))
                        Row("MISSING", true, true, name, "", "", Gate.Mm(declared[name].Gap), Gate.Mm(declared[name].Embed), "", declared[name].AttachesTo,
                            "sidecar", "", "", inst.gameObject.activeInHierarchy ? "yes" : "no", Util.PathOf(inst), inst.position, model);
                yield return null;
            }
            foreach (var kv in sidecarErrors)
                Row("BAD_SPEC", true, true, "", "", "", "", "", "", "", kv.Value, "", "", "", "", "", kv.Key);
            int withSidecar = 0;
            foreach (var s in sidecars.Values)
                if (s != null) withSidecar++;
            Extra = string.Format(Util.Inv, "joints={0} untagged={1} modelsWithSidecar={2} instancesChecked={3}",
                joints.Count, untagged, withSidecar, checkedInstances);
        }

        /// <summary>Joint name without the Joint_ prefix, the spec suffix and any copy suffix.</summary>
        static string BaseName(string objectName)
        {
            string s = CopySuffix.Replace(objectName, "").Substring(JointCheck.Prefix.Length);
            int cut = s.IndexOf("__", StringComparison.Ordinal);
            return cut < 0 ? s : s.Substring(0, cut);
        }

        Joint Read(Transform t)
        {
            var j = new Joint { T = t, Name = BaseName(t.name) };
            j.Model = PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(t.gameObject) ?? "";
            var declared = Sidecar(j.Model);
            if (declared != null && declared.TryGetValue(j.Name, out var side))
            {
                j.Spec = new Spec { Gap = side.Gap, Embed = side.Embed, AttachesTo = side.AttachesTo };
                j.Source = "sidecar";
            }
            var parts = CopySuffix.Replace(t.name, "").Substring(JointCheck.Prefix.Length).Split(new[] { "__" }, StringSplitOptions.None);
            for (int i = 1; i < parts.Length; i++)
            {
                string part = parts[i];
                if (part.StartsWith("to_", StringComparison.Ordinal) && part.Length > 3) j.Target = part.Substring(3);
                else if (part.Length > 1 && part[0] == 'g' && Number(part.Substring(1), out float g)) j.Spec.Gap = g / 1000f;
                else if (part.Length > 1 && part[0] == 'e' && Number(part.Substring(1), out float e)) j.Spec.Embed = e / 1000f;
                else { j.Error = "bad suffix '" + part + "'"; continue; }
                j.Source = "name";
            }
            if (j.Name.Length == 0) j.Error = "empty joint name";
            return j;
        }

        static bool Number(string s, out float v) =>
            float.TryParse(s.Replace('p', '.'), System.Globalization.NumberStyles.Float, Util.Inv, out v) && v >= 0;

        /// <summary>Joint limits declared in the sidecar of a model file; null when there is no sidecar.</summary>
        Dictionary<string, Spec> Sidecar(string modelPath)
        {
            if (string.IsNullOrEmpty(modelPath)) return null;
            if (sidecars.TryGetValue(modelPath, out var known)) return known;
            Dictionary<string, Spec> result = null;
            string file = Path.ChangeExtension(modelPath, null) + JointCheck.SidecarSuffix;
            if (File.Exists(file))
            {
                result = new Dictionary<string, Spec>();
                try
                {
                    var doc = MiniJson.Parse(File.ReadAllText(file)) as Dictionary<string, object>;
                    if (doc != null && doc.TryGetValue("joints", out object list) && list is List<object> items)
                        foreach (var item in items)
                        {
                            if (!(item is Dictionary<string, object> o) || !(o.TryGetValue("name", out object nm) && nm is string name)) continue;
                            var spec = new Spec();
                            if (o.TryGetValue("max_gap_m", out object g) && g is double gd) spec.Gap = (float)gd;
                            if (o.TryGetValue("embed_m", out object e) && e is double ed) spec.Embed = (float)ed;
                            if (o.TryGetValue("attaches_to", out object a) && a is string at) spec.AttachesTo = at;
                            result[name.StartsWith(JointCheck.Prefix, StringComparison.Ordinal) ? name.Substring(JointCheck.Prefix.Length) : name] = spec;
                        }
                }
                catch (Exception ex) { sidecarErrors[file] = "unreadable sidecar: " + ex.Message; }
            }
            sidecars[modelPath] = result;
            return result;
        }
    }
}
