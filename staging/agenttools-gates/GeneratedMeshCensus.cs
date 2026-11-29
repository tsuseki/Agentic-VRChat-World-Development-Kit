using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace AWDK.AgentTools
{
    /// <summary>
    /// Scene meshes with no model file behind them: candidates for "modelled in Unity". One row per distinct mesh that is
    /// not a model import and has more than a box's 12 triangles: SCENE_MESH (lives in the scene file), PROBUILDER,
    /// PRIMITIVE (Unity sphere, capsule or cylinder), MESH_ASSET (a .asset or .mesh written by a script or tool).
    /// BOX_ASSEMBLY: one row per parent with <see cref="MinBoxes"/> or more box meshes as direct children.
    /// Model imports and single boxes are counted, not listed. Output: generated.tsv.
    /// </summary>
    public static class GeneratedMeshCensus
    {
        public const string Kind = "GeneratedMeshCensus";
        public const int BoxTriangles = 12;
        public static int MinBoxes = 3;

        public static string Start(string rootPath, string outDir) => Gate.Start(new CensusCheck(), rootPath, outDir);
        public static string Status() => JobRunner.Status(Kind);
        public static string Cancel() => JobRunner.Cancel(Kind);
        public static string RunBlocking(string rootPath, string outDir, double maxSeconds = 60) =>
            Gate.RunBlocking(new CensusCheck(), rootPath, outDir, maxSeconds);
    }

    internal sealed class CensusCheck : GateCheck
    {
        static readonly HashSet<string> ModelExt = new HashSet<string>(StringComparer.OrdinalIgnoreCase) { ".glb", ".gltf", ".vrm", ".usd", ".usdz", ".abc" };

        sealed class Item { public Mesh M; public string Origin, Path, Example; public int Tris, Inst; }

        public override string Kind => GeneratedMeshCensus.Kind;
        public override string FileName => "generated.tsv";
        protected override string Header => "mesh\ttris\torigin\tinstances\tsize\texample";

        protected override IEnumerator Work(AgentJob job)
        {
            var map = new Dictionary<Mesh, Item>();
            var order = new List<Item>();
            var boxes = new Dictionary<Transform, int>();
            int n = 0;
            foreach (var root in Roots)
                foreach (var t in root.GetComponentsInChildren<Transform>(true))
                {
                    if ((++n & 1023) == 0) { Say(job, "objects", n, n); yield return null; }
                    var mf = t.GetComponent<MeshFilter>();
                    var sm = t.GetComponent<SkinnedMeshRenderer>();
                    var mesh = mf != null ? mf.sharedMesh : sm != null ? sm.sharedMesh : null;
                    if (mesh == null || Util.IsEditorOnly(t)) continue;
                    if (!map.TryGetValue(mesh, out var it))
                    {
                        map[mesh] = it = new Item { M = mesh, Example = Util.PathOf(t), Path = AssetDatabase.GetAssetPath(mesh) };
                        for (int s = 0; s < mesh.subMeshCount; s++)
                            if (mesh.GetTopology(s) == MeshTopology.Triangles) it.Tris += (int)(mesh.GetIndexCount(s) / 3);
                        it.Origin = Origin(it, t);
                        order.Add(it);
                    }
                    it.Inst++;
                    if (it.Origin != "MODEL" && it.Tris <= GeneratedMeshCensus.BoxTriangles && t.parent != null && t.GetComponent<Renderer>() != null)
                    {
                        boxes.TryGetValue(t.parent, out int c);
                        boxes[t.parent] = c + 1;
                    }
                }

            int models = 0, small = 0;
            foreach (var it in order)
            {
                if (it.Origin == "MODEL") { models++; continue; }
                if (it.Tris <= GeneratedMeshCensus.BoxTriangles || it.Origin == "PRIMITIVE_FLAT") { small++; continue; }
                var size = it.M.bounds.size;
                Row(it.Origin, true, it.Origin != "MESH_ASSET", it.M.name, it.Tris, it.Path, it.Inst,
                    string.Format(Util.Inv, "{0:0.###}x{1:0.###}x{2:0.###}", size.x, size.y, size.z), it.Example);
            }
            foreach (var kv in boxes)
                if (kv.Key != null && kv.Value >= GeneratedMeshCensus.MinBoxes)
                    Row("BOX_ASSEMBLY", true, false, "", "", kv.Value.ToString(Util.Inv) + " box meshes under one parent", kv.Value, "", Util.PathOf(kv.Key));
            Extra = string.Format(Util.Inv, "meshes={0} modelImports={1} boxesOrFlat={2}", order.Count, models, small);
        }

        static string Origin(Item it, Transform t)
        {
            if (string.IsNullOrEmpty(it.Path))
            {
                foreach (var c in t.GetComponents<Component>())
                    if (c != null && Util.TypeNamed(c.GetType(), "ProBuilderMesh")) return "PROBUILDER";
                return "SCENE_MESH";
            }
            if (it.Path.StartsWith("Library/", StringComparison.OrdinalIgnoreCase) || it.Path.StartsWith("Resources/unity_builtin", StringComparison.OrdinalIgnoreCase))
                return it.M.name == "Plane" || it.M.name == "Quad" ? "PRIMITIVE_FLAT" : "PRIMITIVE";
            if (AssetImporter.GetAtPath(it.Path) is ModelImporter || ModelExt.Contains(Path.GetExtension(it.Path))) return "MODEL";
            return "MESH_ASSET";
        }
    }
}
