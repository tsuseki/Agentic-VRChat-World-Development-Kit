using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace AWDK.AgentTools
{
    /// <summary>
    /// Every ParticleSystem under the roots (inactive included). Classes, joined with '|':
    /// NO_MATERIAL, ERROR_SHADER, NO_TEXTURE (billboard without a texture: draws squares), OPAQUE (billboard on an
    /// opaque-queue material: draws squares), EMITS_OUTSIDE (emission shape leaves its declared volume), LIVE_OUTSIDE
    /// (play mode: live particles leave it), OVERSIZE, UNDECLARED_AREA (area emitter with no declared volume),
    /// NOT_RENDERED, OK. A volume is declared by an empty child named "ParticleVolume" on the system or the nearest
    /// ancestor that has one: its transform is the box (centre = position, size = scale). Output: particles.tsv.
    /// </summary>
    public static class ParticleAudit
    {
        public const string Kind = "ParticleAudit";
        public const string VolumeName = "ParticleVolume";

        public static string Start(string rootPath, string outDir, float maxSize = 0.5f, float areaSize = 2f, float outsideTol = 0.02f) =>
            Gate.Start(new ParticleCheck(maxSize, areaSize, outsideTol), rootPath, outDir);
        public static string Status() => JobRunner.Status(Kind);
        public static string Cancel() => JobRunner.Cancel(Kind);
        public static string RunBlocking(string rootPath, string outDir, double maxSeconds = 60) =>
            Gate.RunBlocking(new ParticleCheck(0.5f, 2f, 0.02f), rootPath, outDir, maxSeconds);
    }

    internal sealed class ParticleCheck : GateCheck
    {
        readonly float maxSize, areaSize, outsideTol;

        public ParticleCheck(float maxSize, float areaSize, float outsideTol)
        {
            this.maxSize = maxSize; this.areaSize = areaSize; this.outsideTol = outsideTol;
        }

        public override string Kind => ParticleAudit.Kind;
        public override string FileName => "particles.tsv";
        protected override string Header =>
            "system\tactive\trender_mode\tmaterial\tshader\ttexture\tmax_size_m\temit_center\temit_size\treach_m\tvolume\toutside_m\tlive_outside_m\tmax_particles";

        protected override IEnumerator Work(AgentJob job)
        {
            var systems = new List<ParticleSystem>();
            var seen = new HashSet<int>();
            foreach (var root in Roots)
                foreach (var ps in root.GetComponentsInChildren<ParticleSystem>(true))
                    if (!Util.IsEditorOnly(ps.transform) && seen.Add(ps.GetInstanceID())) systems.Add(ps);
            for (int i = 0; i < systems.Count; i++)
            {
                Say(job, "system", i + 1, systems.Count);
                Audit(systems[i]);
                if ((i & 15) == 15) yield return null;
            }
            Extra = string.Format(Util.Inv, "systems={0}", systems.Count);
        }

        void Audit(ParticleSystem ps)
        {
            var cls = new List<string>();
            var main = ps.main;
            var psr = ps.GetComponent<ParticleSystemRenderer>();
            bool trails = ps.trails.enabled;
            bool rendered = psr != null && psr.enabled && (psr.renderMode != ParticleSystemRenderMode.None || trails);
            bool billboard = rendered && psr.renderMode != ParticleSystemRenderMode.Mesh && psr.renderMode != ParticleSystemRenderMode.None;
            var mat = rendered ? (psr.renderMode == ParticleSystemRenderMode.None ? psr.trailMaterial : psr.sharedMaterial) : null;
            string texture = "";
            if (!rendered) cls.Add("NOT_RENDERED");
            else if (mat == null || (trails && psr.trailMaterial == null)) cls.Add("NO_MATERIAL");
            else if (mat.shader == null || !mat.shader.isSupported || mat.shader.name == "Hidden/InternalErrorShader") cls.Add("ERROR_SHADER");
            else
            {
                texture = Texture(mat);
                if (billboard && texture == "") cls.Add("NO_TEXTURE");
                if (billboard && mat.renderQueue < 2450) cls.Add("OPAQUE");
            }

            float scale = main.scalingMode == ParticleSystemScalingMode.Hierarchy ? MaxAbs(ps.transform.lossyScale)
                : main.scalingMode == ParticleSystemScalingMode.Local ? MaxAbs(ps.transform.localScale) : 1f;
            float size = main.startSize3D ? Mathf.Max(Max(main.startSizeX), Mathf.Max(Max(main.startSizeY), Max(main.startSizeZ))) : Max(main.startSize);
            var sol = ps.sizeOverLifetime;
            if (sol.enabled) size *= Mathf.Max(1f, Max(sol.size));
            size *= scale;
            if (rendered && size > maxSize) cls.Add("OVERSIZE");
            float reach = Max(main.startSpeed) * Max(main.startLifetime) * scale;

            // Emission box against the declared volume: overshoot of the worst corner, in metres.
            var volume = Volume(ps.transform);
            float outside = float.NaN, live = float.NaN;
            object center = "", extent = "";
            if (EmitBox(ps, out var toWorld, out var c, out var half))
            {
                var corners = new Vector3[8];
                var min = Vector3.positiveInfinity; var max = Vector3.negativeInfinity;
                for (int k = 0; k < 8; k++)
                {
                    corners[k] = toWorld.MultiplyPoint3x4(c + Vector3.Scale(half, new Vector3((k & 1) == 0 ? -1 : 1, (k & 2) == 0 ? -1 : 1, (k & 4) == 0 ? -1 : 1)));
                    min = Vector3.Min(min, corners[k]); max = Vector3.Max(max, corners[k]);
                }
                center = (min + max) * 0.5f; extent = max - min;
                if (volume != null)
                {
                    outside = Overshoot(volume, corners);
                    if (outside > outsideTol) cls.Add("EMITS_OUTSIDE");
                }
                else if (MaxAbs(max - min) >= areaSize) cls.Add("UNDECLARED_AREA");
            }
            if (volume != null && rendered && Application.isPlaying && ps.particleCount > 0)
            {
                var b = psr.bounds;
                var corners = new Vector3[8];
                for (int k = 0; k < 8; k++)
                    corners[k] = b.center + Vector3.Scale(b.extents, new Vector3((k & 1) == 0 ? -1 : 1, (k & 2) == 0 ? -1 : 1, (k & 4) == 0 ? -1 : 1));
                live = Overshoot(volume, corners) - size * 0.5f; // the bounds include the particle quads
                if (live > outsideTol) cls.Add("LIVE_OUTSIDE");
            }

            if (cls.Count == 0) cls.Add("OK");
            bool finding = false, blocker = false;
            foreach (var k in cls)
            {
                if (k != "OK" && k != "NOT_RENDERED") finding = true;
                if (k != "OK" && k != "NOT_RENDERED" && k != "OVERSIZE" && k != "UNDECLARED_AREA") blocker = true;
            }
            Row(string.Join("|", cls), finding, blocker, Util.PathOf(ps.transform), ps.gameObject.activeInHierarchy ? "yes" : "no",
                psr != null ? psr.renderMode.ToString() : "-", mat != null ? mat.name : "", mat != null && mat.shader != null ? mat.shader.name : "",
                texture, size, center, extent, reach, volume != null ? Util.PathOf(volume) : "", outside, live, main.maxParticles);
        }

        static float MaxAbs(Vector3 v) => Mathf.Max(Mathf.Abs(v.x), Mathf.Max(Mathf.Abs(v.y), Mathf.Abs(v.z)));

        /// <summary>Upper bound of a start value; curves count as their multiplier.</summary>
        static float Max(ParticleSystem.MinMaxCurve c)
        {
            switch (c.mode)
            {
                case ParticleSystemCurveMode.Constant: return c.constant;
                case ParticleSystemCurveMode.TwoConstants: return c.constantMax;
                default: return c.curveMultiplier;
            }
        }

        static string Texture(Material m)
        {
            if (m.HasProperty("_MainTex") && m.GetTexture("_MainTex") != null) return m.GetTexture("_MainTex").name;
            foreach (var p in m.GetTexturePropertyNames())
                if (m.GetTexture(p) != null) return m.GetTexture(p).name;
            return "";
        }

        static Transform Volume(Transform t)
        {
            for (var a = t; a != null; a = a.parent)
            {
                var v = a.Find(ParticleAudit.VolumeName);
                if (v != null) return v;
            }
            return null;
        }

        /// <summary>How far the worst corner lies outside the volume's unit box, in world metres (0 or less: inside).</summary>
        static float Overshoot(Transform volume, Vector3[] corners)
        {
            var toLocal = volume.worldToLocalMatrix;
            var s = volume.lossyScale;
            float worst = float.NegativeInfinity;
            foreach (var c in corners)
            {
                var l = toLocal.MultiplyPoint3x4(c);
                worst = Mathf.Max(worst, Mathf.Max((Mathf.Abs(l.x) - 0.5f) * Mathf.Abs(s.x),
                    Mathf.Max((Mathf.Abs(l.y) - 0.5f) * Mathf.Abs(s.y), (Mathf.Abs(l.z) - 0.5f) * Mathf.Abs(s.z))));
            }
            return worst;
        }

        /// <summary>Local box (centre, half size) that holds the emission shape, and its matrix to world. False: shape not measurable.</summary>
        static bool EmitBox(ParticleSystem ps, out Matrix4x4 toWorld, out Vector3 center, out Vector3 half)
        {
            var sh = ps.shape;
            var t = ps.transform;
            center = Vector3.zero; half = Vector3.zero;
            toWorld = ps.main.scalingMode == ParticleSystemScalingMode.Local ? Matrix4x4.TRS(t.position, t.rotation, t.localScale) : t.localToWorldMatrix;
            if (!sh.enabled) return true; // point emitter
            toWorld *= Matrix4x4.TRS(sh.position, Quaternion.Euler(sh.rotation), sh.scale);
            float r = sh.radius;
            switch (sh.shapeType)
            {
                case ParticleSystemShapeType.Box:
                case ParticleSystemShapeType.BoxShell:
                case ParticleSystemShapeType.BoxEdge: half = Vector3.one * 0.5f; return true;
                case ParticleSystemShapeType.Rectangle: half = new Vector3(0.5f, 0.5f, 0); return true;
                case ParticleSystemShapeType.Sphere:
                case ParticleSystemShapeType.Hemisphere: half = Vector3.one * r; return true;
                case ParticleSystemShapeType.Circle: half = new Vector3(r, r, 0); return true;
                case ParticleSystemShapeType.Donut: half = new Vector3(r + sh.donutRadius, r + sh.donutRadius, sh.donutRadius); return true;
                case ParticleSystemShapeType.SingleSidedEdge: half = new Vector3(r, 0, 0); return true;
                case ParticleSystemShapeType.Cone: half = new Vector3(r, r, 0); return true;
                case ParticleSystemShapeType.ConeVolume:
                    float top = r + sh.length * Mathf.Tan(sh.angle * Mathf.Deg2Rad);
                    center = new Vector3(0, 0, sh.length * 0.5f); half = new Vector3(top, top, sh.length * 0.5f); return true;
                case ParticleSystemShapeType.Mesh:
                    if (sh.mesh == null) return false;
                    center = sh.mesh.bounds.center; half = sh.mesh.bounds.extents; return true;
                case ParticleSystemShapeType.MeshRenderer:
                    if (sh.meshRenderer == null) return false;
                    toWorld = Matrix4x4.identity; center = sh.meshRenderer.bounds.center; half = sh.meshRenderer.bounds.extents; return true;
                case ParticleSystemShapeType.SkinnedMeshRenderer:
                    if (sh.skinnedMeshRenderer == null) return false;
                    toWorld = Matrix4x4.identity; center = sh.skinnedMeshRenderer.bounds.center; half = sh.skinnedMeshRenderer.bounds.extents; return true;
                default: return false;
            }
        }
    }
}
