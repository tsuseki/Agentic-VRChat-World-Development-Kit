using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using System.Text.RegularExpressions;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace AWDK.AgentTools
{
    /// <summary>
    /// Base of the measured prop checks (MeshScan, ContactSweep, OverhangCheck, ParticleAudit, UnlitPropAudit,
    /// GeneratedMeshCensus, JointCheck). Read-only: a check writes one TSV and returns one summary line ending
    /// "FINDINGS=n BLOCKERS=n COMPLETE". A check locates defects; a clean result never says the scene looks right.
    /// </summary>
    internal abstract class GateCheck
    {
        public abstract string Kind { get; }
        public abstract string FileName { get; }
        protected abstract string Header { get; }
        /// <summary>The time-sliced work: yield return null at least every few milliseconds.</summary>
        protected abstract IEnumerator Work(AgentJob job);

        public string RootPath, FilePath, State = "NOT RUN";
        public List<Transform> Roots;
        public int Rows, Findings, Blockers;
        public double Seconds;
        /// <summary>Free counters printed before the class tallies, e.g. "units=12".</summary>
        protected string Extra = "";
        readonly SortedDictionary<string, int> tally = new SortedDictionary<string, int>(StringComparer.Ordinal);
        readonly StringBuilder tsv = new StringBuilder();

        public string Init(string rootPath, string outDir)
        {
            RootPath = string.IsNullOrWhiteSpace(rootPath) ? null : rootPath.Trim();
            try { FilePath = Path.Combine(Util.OutDir(outDir), FileName); }
            catch (Exception e) { return e.Message; }
            Roots = Gate.Roots(RootPath, out string err);
            return err;
        }

        protected void Row(string cls, bool finding, bool blocker, params object[] cells)
        {
            Rows++;
            if (finding) Findings++;
            if (blocker) Blockers++;
            foreach (var c in cls.Split('|')) { tally.TryGetValue(c, out int n); tally[c] = n + 1; }
            tsv.Append(cls);
            foreach (var c in cells) tsv.Append('\t').Append(Gate.Cell(c));
            tsv.Append('\n');
        }

        protected void Say(AgentJob job, string what, int i, int n) =>
            job.Progress = string.Format(Util.Inv, "{0} {1} {2}/{3}", Kind, what, i, n);

        public string Counts
        {
            get
            {
                var sb = new StringBuilder(Extra);
                foreach (var kv in tally) sb.Append(sb.Length > 0 ? " " : "").Append(kv.Key).Append('=').Append(kv.Value.ToString(Util.Inv));
                if (Application.isPlaying) sb.Append(" playMode=true(static-batched renderers skipped)");
                return sb.ToString();
            }
        }

        /// <summary>Runs the check and writes the TSV; used directly by PropGate.</summary>
        public IEnumerator Body(AgentJob job)
        {
            var clock = System.Diagnostics.Stopwatch.StartNew();
            State = "PARTIAL";
            tsv.Clear();
            tsv.Append("class\t").Append(Header).Append('\n');
            var work = Work(job);
            while (work.MoveNext()) yield return work.Current;
            File.WriteAllText(FilePath, tsv.ToString());
            Seconds = clock.Elapsed.TotalSeconds;
            State = "COMPLETE";
        }

        /// <summary>Standalone job body: Body plus the report.</summary>
        public IEnumerator Run(AgentJob job)
        {
            job.PartialReport = why => Line("PARTIAL (" + why + ", file not written)");
            var body = Body(job);
            while (body.MoveNext()) yield return body.Current;
            job.Result = Line("COMPLETE");
        }

        public string Line(string ending) => string.Format(Util.Inv, "{0} root={1} rows={2} {3} file={4} FINDINGS={5} BLOCKERS={6} {7}",
            Kind.ToUpperInvariant(), RootPath ?? "<all>", Rows, Counts, FilePath, Findings, Blockers, ending);
    }

    /// <summary>Shared helpers of the measured checks.</summary>
    internal static class Gate
    {
        static readonly Regex PropRoot = new Regex(@"(^|[^a-z])(props?|dressing|furniture|decor|clutter)([^a-z]|$)", RegexOptions.IgnoreCase);
        static readonly string[] CullProps = { "_Cull", "_CullMode", "_Culling" };

        public static string Start(GateCheck c, string rootPath, string outDir)
        {
            var err = c.Init(rootPath, outDir);
            if (err != null) return "ERROR " + err;
            JobRunner.Start(c.Kind, c.Run);
            return string.Format(Util.Inv, "STARTED {0} root={1} out={2}; poll {0}.Status() until the last line ends with COMPLETE",
                c.Kind, c.RootPath ?? "<all>", c.FilePath);
        }

        public static string RunBlocking(GateCheck c, string rootPath, string outDir, double maxSeconds)
        {
            var err = c.Init(rootPath, outDir);
            return err != null ? "ERROR " + err : JobRunner.RunBlocking(JobRunner.Create(c.Kind, c.Run), maxSeconds);
        }

        /// <summary>Hierarchy paths separated by ';'. Null = every root object of every loaded scene.</summary>
        public static List<Transform> Roots(string rootPaths, out string error)
        {
            error = null;
            if (string.IsNullOrWhiteSpace(rootPaths)) return Util.ResolveRoots(null);
            var list = new List<Transform>();
            foreach (var p in rootPaths.Split(';'))
            {
                if (string.IsNullOrWhiteSpace(p)) continue;
                var found = Util.ResolveRoots(p);
                if (found.Count == 0) { error = "root not found in any loaded scene: " + p.Trim(); return list; }
                list.AddRange(found);
            }
            return list;
        }

        public static string Cell(object o)
        {
            switch (o)
            {
                case null: return "";
                case float f: return float.IsNaN(f) ? "" : f.ToString("0.####", Util.Inv);
                case Vector3 v: return string.Format(Util.Inv, "{0:0.###},{1:0.###},{2:0.###}", v.x, v.y, v.z);
                case IFormattable x: return x.ToString(null, Util.Inv);
                default: return o.ToString().Replace('\t', ' ').Replace('\n', ' ').Replace('\r', ' ');
            }
        }

        public static float Mm(float metres) => float.IsNaN(metres) ? float.NaN : metres * 1000f;

        /// <summary>A renderer a player can see: enabled, active, not shadows-only, not EditorOnly, not static-batched (play mode).</summary>
        public static bool Drawn(Renderer r) => r != null && r.enabled && r.gameObject.activeInHierarchy
            && r.shadowCastingMode != ShadowCastingMode.ShadowsOnly && !Util.IsEditorOnly(r.transform) && !r.isPartOfStaticBatch;

        /// <summary>True when the renderer belongs only to LOD1 or lower of a LODGroup.</summary>
        public static bool LowerLod(Renderer r)
        {
            var g = r.GetComponentInParent<LODGroup>();
            if (g == null) return false;
            var lods = g.GetLODs();
            bool lower = false;
            for (int i = 0; i < lods.Length; i++)
            {
                if (lods[i].renderers == null || Array.IndexOf(lods[i].renderers, r) < 0) continue;
                if (i == 0) return false;
                lower = true;
            }
            return lower;
        }

        public static bool UnderPropRoot(Transform t)
        {
            for (var p = t.parent; p != null; p = p.parent)
                if (PropRoot.IsMatch(p.name)) return true;
            return false;
        }

        /// <summary>
        /// The prop a renderer belongs to: its nearest prefab instance root, else its LODGroup, else itself.
        /// A candidate that contains one of the swept roots is not a prop and is skipped.
        /// </summary>
        public static Transform UnitRoot(Transform t, List<Transform> roots)
        {
            var prefab = PrefabUtility.GetNearestPrefabInstanceRoot(t.gameObject);
            if (prefab != null && !Contains(prefab.transform, roots)) return prefab.transform;
            var lod = t.GetComponentInParent<LODGroup>();
            if (lod != null && !Contains(lod.transform, roots)) return lod.transform;
            return t;
        }

        static bool Contains(Transform a, List<Transform> roots)
        {
            foreach (var r in roots)
                if (r != a && r.IsChildOf(a)) return true;
            return false;
        }

        public static bool HasJoints(Transform unit)
        {
            foreach (var t in unit.GetComponentsInChildren<Transform>(true))
                if (t.name.StartsWith("Joint_", StringComparison.Ordinal)) return true;
            return false;
        }

        /// <summary>True when the material draws both faces (a culling property set to Off).</summary>
        public static bool TwoSided(Material m)
        {
            if (m == null) return false;
            foreach (var p in CullProps)
                if (m.HasProperty(p) && m.GetFloat(p) < 0.5f) return true;
            return false;
        }

        /// <summary>Moeller-Trumbore, both faces; t is the distance along d (unit length), hits in front of the origin only.</summary>
        public static bool RayTri(Vector3 o, Vector3 d, Vector3 a, Vector3 b, Vector3 c, out float t)
        {
            t = 0;
            var e1 = b - a; var e2 = c - a; var p = Vector3.Cross(d, e2);
            float det = Vector3.Dot(e1, p);
            if (det > -1e-12f && det < 1e-12f) return false;
            float inv = 1f / det; var s = o - a;
            float u = Vector3.Dot(s, p) * inv;
            if (u < 0f || u > 1f) return false;
            var q = Vector3.Cross(s, e1);
            float v = Vector3.Dot(d, q) * inv;
            if (v < 0f || u + v > 1f) return false;
            t = Vector3.Dot(e2, q) * inv;
            return t > 1e-6f;
        }

        public static Vector3 ClosestOnTriangle(Vector3 p, Vector3 a, Vector3 b, Vector3 c)
        {
            var ab = b - a; var ac = c - a; var ap = p - a;
            float d1 = Vector3.Dot(ab, ap), d2 = Vector3.Dot(ac, ap);
            if (d1 <= 0 && d2 <= 0) return a;
            var bp = p - b;
            float d3 = Vector3.Dot(ab, bp), d4 = Vector3.Dot(ac, bp);
            if (d3 >= 0 && d4 <= d3) return b;
            float vc = d1 * d4 - d3 * d2;
            if (vc <= 0 && d1 >= 0 && d3 <= 0) return a + ab * (d1 / (d1 - d3));
            var cp = p - c;
            float d5 = Vector3.Dot(ab, cp), d6 = Vector3.Dot(ac, cp);
            if (d6 >= 0 && d5 <= d6) return c;
            float vb = d5 * d2 - d1 * d6;
            if (vb <= 0 && d2 >= 0 && d6 <= 0) return a + ac * (d2 / (d2 - d6));
            float va = d3 * d6 - d5 * d4;
            if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) return b + (c - b) * ((d4 - d3) / ((d4 - d3) + (d5 - d6)));
            float denom = 1f / (va + vb + vc);
            return a + ab * (vb * denom) + ac * (vc * denom);
        }
    }

    /// <summary>Minimal JSON reader for model sidecars: objects, arrays, strings, numbers, true/false/null.</summary>
    internal static class MiniJson
    {
        public static object Parse(string s)
        {
            int i = 0;
            return Value(s, ref i);
        }

        static void Space(string s, ref int i)
        {
            while (i < s.Length && char.IsWhiteSpace(s[i])) i++;
        }

        static object Value(string s, ref int i)
        {
            Space(s, ref i);
            if (i >= s.Length) throw new FormatException("unexpected end of JSON");
            char c = s[i];
            if (c == '{')
            {
                var d = new Dictionary<string, object>();
                for (i++; ; )
                {
                    Space(s, ref i);
                    if (s[i] == '}') { i++; return d; }
                    if (s[i] == ',') { i++; continue; }
                    string key = Str(s, ref i);
                    Space(s, ref i);
                    if (s[i] != ':') throw new FormatException("':' expected at " + i);
                    i++;
                    d[key] = Value(s, ref i);
                }
            }
            if (c == '[')
            {
                var l = new List<object>();
                for (i++; ; )
                {
                    Space(s, ref i);
                    if (s[i] == ']') { i++; return l; }
                    if (s[i] == ',') { i++; continue; }
                    l.Add(Value(s, ref i));
                }
            }
            if (c == '"') return Str(s, ref i);
            int start = i;
            while (i < s.Length && ",}] \t\r\n".IndexOf(s[i]) < 0) i++;
            string tok = s.Substring(start, i - start);
            if (tok == "true") return true;
            if (tok == "false") return false;
            if (tok == "null") return null;
            return double.Parse(tok, NumberStyles.Float, Util.Inv);
        }

        static string Str(string s, ref int i)
        {
            if (s[i] != '"') throw new FormatException("string expected at " + i);
            var sb = new StringBuilder();
            for (i++; s[i] != '"'; i++)
            {
                if (s[i] != '\\') { sb.Append(s[i]); continue; }
                char e = s[++i];
                if (e == 'u') { sb.Append((char)int.Parse(s.Substring(i + 1, 4), NumberStyles.HexNumber, Util.Inv)); i += 4; }
                else sb.Append(e == 'n' ? '\n' : e == 't' ? '\t' : e == 'r' ? '\r' : e == 'b' ? '\b' : e == 'f' ? '\f' : e);
            }
            i++;
            return sb.ToString();
        }
    }
}
