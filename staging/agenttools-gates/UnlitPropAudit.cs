using System.Collections;
using System.Collections.Generic;
using System.Text.RegularExpressions;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace AWDK.AgentTools
{
    /// <summary>
    /// Prop materials that take no scene light or glow without being a lamp. One row per material. Classes, joined with '|':
    /// ERROR_SHADER; UNLIT (no pass with a Built-in lit LightMode, or "unlit" in the shader name); EMISSIVE_NOT_LAMP
    /// (emission on and not black, on a renderer with no lamp evidence: a lamp word in the object, prop or material
    /// name, or a Light in the prop); EMISSIVE_LAMP (info); PROBES_OFF (renderer neither lightmapped nor probe-lit:
    /// ambient only); OK rows are not written. Output: unlit.tsv.
    /// </summary>
    public static class UnlitPropAudit
    {
        public const string Kind = "UnlitPropAudit";
        /// <summary>Emission below this (largest colour channel) counts as off.</summary>
        public static float MinEmission = 0.02f;

        /// <summary>rootPath null = every renderer under a Props/Dressing/Furniture/Decor/Clutter ancestor.</summary>
        public static string Start(string rootPath, string outDir) => Gate.Start(new UnlitCheck(), rootPath, outDir);
        public static string Status() => JobRunner.Status(Kind);
        public static string Cancel() => JobRunner.Cancel(Kind);
        public static string RunBlocking(string rootPath, string outDir, double maxSeconds = 60) =>
            Gate.RunBlocking(new UnlitCheck(), rootPath, outDir, maxSeconds);
    }

    internal sealed class UnlitCheck : GateCheck
    {
        static readonly Regex Lamp = new Regex(@"lamp|light|lantern|bulb|torch|candle|flame|fire|neon|screen|glow|ember|lava", RegexOptions.IgnoreCase);
        static readonly Regex UnlitName = new Regex(@"unlit", RegexOptions.IgnoreCase);
        static readonly HashSet<string> LitModes = new HashSet<string>
            { "FORWARDBASE", "FORWARDADD", "DEFERRED", "VERTEX", "VERTEXLM", "VERTEXLMRGBM", "PREPASSBASE", "PREPASSFINAL" };
        static readonly ShaderTagId LightMode = new ShaderTagId("LightMode");

        sealed class Use
        {
            public Material M;
            public int Uses, NotLamp, ProbesOff;
            public string Example, BadExample;
        }

        public override string Kind => UnlitPropAudit.Kind;
        public override string FileName => "unlit.tsv";
        protected override string Header => "material\tshader\tlightmodes\temission\tuses\tnot_lamp_uses\tprobes_off_uses\texample\tmaterial_asset";

        protected override IEnumerator Work(AgentJob job)
        {
            var uses = new Dictionary<Material, Use>();
            var order = new List<Use>();
            var lampUnit = new Dictionary<Transform, bool>();
            int renderers = 0;
            foreach (var root in Roots)
                foreach (var r in root.GetComponentsInChildren<Renderer>(false))
                {
                    if (!(r is MeshRenderer || r is SkinnedMeshRenderer) || !Gate.Drawn(r) || IsText(r)) continue;
                    if (RootPath == null && !Gate.UnderPropRoot(r.transform)) continue;
                    renderers++;
                    var unit = Gate.UnitRoot(r.transform, Roots);
                    if (!lampUnit.TryGetValue(unit, out bool unitLamp))
                        lampUnit[unit] = unitLamp = Lamp.IsMatch(unit.name) || unit.GetComponentInChildren<Light>(true) != null;
                    bool lamp = unitLamp || Lamp.IsMatch(r.name);
                    var mr = r as MeshRenderer;
                    bool lightmapped = mr != null && mr.receiveGI == ReceiveGI.Lightmaps
                        && (GameObjectUtility.GetStaticEditorFlags(r.gameObject) & StaticEditorFlags.ContributeGI) != 0;
                    bool probesOff = !lightmapped && r.lightProbeUsage == LightProbeUsage.Off;
                    foreach (var mat in r.sharedMaterials)
                    {
                        if (mat == null) continue;
                        if (!uses.TryGetValue(mat, out var u)) { uses[mat] = u = new Use { M = mat, Example = Util.PathOf(r.transform) }; order.Add(u); }
                        u.Uses++;
                        bool bad = false;
                        if (!lamp && !Lamp.IsMatch(mat.name)) { u.NotLamp++; bad = true; }
                        if (probesOff) { u.ProbesOff++; bad = true; }
                        if (bad && u.BadExample == null) u.BadExample = Util.PathOf(r.transform);
                    }
                    if ((renderers & 255) == 255) { Say(job, "renderers", renderers, renderers); yield return null; }
                }

            for (int i = 0; i < order.Count; i++)
            {
                var u = order[i];
                var cls = new List<string>();
                var sh = u.M.shader;
                string modes = "";
                float emission = 0;
                if (sh == null || !sh.isSupported || sh.name == "Hidden/InternalErrorShader") cls.Add("ERROR_SHADER");
                else
                {
                    bool lit = false;
                    for (int p = 0; p < sh.passCount; p++)
                    {
                        string mode = sh.FindPassTagValue(p, LightMode).name;
                        if (string.IsNullOrEmpty(mode)) mode = "Always";
                        if (!modes.Contains(mode)) modes += (modes.Length > 0 ? "," : "") + mode;
                        if (LitModes.Contains(mode.ToUpperInvariant())) lit = true;
                    }
                    if (!lit || UnlitName.IsMatch(sh.name)) cls.Add("UNLIT");
                    emission = Emission(u.M);
                    if (emission >= UnlitPropAudit.MinEmission) cls.Add(u.NotLamp > 0 ? "EMISSIVE_NOT_LAMP" : "EMISSIVE_LAMP");
                }
                if (u.ProbesOff > 0) cls.Add("PROBES_OFF");
                if (cls.Count == 0) continue;
                string joined = string.Join("|", cls);
                bool finding = joined != "EMISSIVE_LAMP";
                bool blocker = cls.Contains("ERROR_SHADER") || cls.Contains("UNLIT") || cls.Contains("EMISSIVE_NOT_LAMP");
                Row(joined, finding, blocker, u.M.name, sh != null ? sh.name : "", modes, emission, u.Uses, u.NotLamp, u.ProbesOff,
                    u.BadExample ?? u.Example, AssetDatabase.GetAssetPath(u.M));
                if ((i & 63) == 63) yield return null;
            }
            Extra = string.Format(Util.Inv, "renderers={0} materials={1}", renderers, order.Count);
        }

        static bool IsText(Renderer r)
        {
            foreach (var c in r.GetComponents<Component>())
                if (c != null && (c is TextMesh || Util.TypeNamed(c.GetType(), "TMP_Text", "TextMeshPro"))) return true;
            return false;
        }

        /// <summary>Largest channel of the emission colour when emission is switched on, else 0.</summary>
        static float Emission(Material m)
        {
            if (!m.HasProperty("_EmissionColor")) return 0;
            bool on = true;
            if (m.HasProperty("_UseEmission")) on = m.GetFloat("_UseEmission") >= 0.5f;
            else if (m.HasProperty("_EnableEmission")) on = m.GetFloat("_EnableEmission") >= 0.5f;
            else if (m.shader.keywordSpace.FindKeyword("_EMISSION").isValid) on = m.IsKeywordEnabled("_EMISSION");
            return on ? m.GetColor("_EmissionColor").maxColorComponent : 0;
        }
    }
}
