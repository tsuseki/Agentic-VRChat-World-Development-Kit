using System.Collections.Generic;
using System.IO;
using NUnit.Framework;
using UnityEngine;

namespace AWDK.AgentTools.Tests
{
    /// <summary>Planted defects for the measured prop checks. Scene: a 10 x 10 m floor with its top at y = 0, props under "Props".</summary>
    public class GateTests
    {
        const string Out = "Temp/AwdkGateTests";
        Transform props;

        [SetUp]
        public void SetUp()
        {
            TestScene.Fresh();
            Box("Floor", new Vector3(0, -0.5f, 0), new Vector3(10, 1, 10), null);
            props = new GameObject("Props").transform;
        }

        GameObject Box(string name, Vector3 pos, Vector3 size, Transform parent)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Cube);
            go.name = name;
            if (parent != null) go.transform.SetParent(parent, false);
            go.transform.position = pos;
            go.transform.localScale = size;
            return go;
        }

        GameObject Crate(string name, float bottomY, float x = 0) => Box(name, new Vector3(x, bottomY + 0.25f, 0), Vector3.one * 0.5f, props);

        static Transform Joint(GameObject on, string name, Vector3 local)
        {
            var t = new GameObject(name).transform;
            t.SetParent(on.transform, false);
            t.localPosition = local;
            t.gameObject.tag = "EditorOnly";
            return t;
        }

        /// <summary>class per value of keyColumn, read from a check's TSV.</summary>
        static Dictionary<string, string> Classes(string file, string keyColumn)
        {
            var lines = File.ReadAllLines(Path.Combine(Out, file));
            int key = System.Array.IndexOf(lines[0].Split('\t'), keyColumn);
            Assert.GreaterOrEqual(key, 0, keyColumn + " not in " + lines[0]);
            var map = new Dictionary<string, string>();
            for (int i = 1; i < lines.Length; i++)
            {
                var cells = lines[i].Split('\t');
                map[cells[key]] = cells[0];
            }
            return map;
        }

        [Test]
        public void ContactSweep_ClassifiesFloatSunkNoSupportAndJointed()
        {
            Crate("OnFloor", 0);
            Crate("Floating", 0.05f, 1);
            Crate("Sunk", -0.05f, 2);
            Crate("Air", 3, 3);
            Joint(Crate("Hung", 3, 4), "Joint_top", new Vector3(0, 0.5f, 0));

            var report = ContactSweep.RunBlocking("Props", Out);
            StringAssert.EndsWith("FINDINGS=3 BLOCKERS=3 COMPLETE", report, report);
            var cls = Classes("contact.tsv", "prop");
            Assert.AreEqual("OK", cls["Props/OnFloor"]);
            Assert.AreEqual("FLOAT", cls["Props/Floating"]);
            Assert.AreEqual("SUNK", cls["Props/Sunk"]);
            Assert.AreEqual("NOSUPPORT", cls["Props/Air"]);
            Assert.AreEqual("JOINT", cls["Props/Hung"]);
        }

        [Test]
        public void OverhangCheck_FindsPropHalfOverTheEdge()
        {
            Crate("OnFloor", 0);
            Crate("OverEdge", 0, 5);

            var report = OverhangCheck.RunBlocking("Props", Out);
            StringAssert.EndsWith("FINDINGS=1 BLOCKERS=1 COMPLETE", report, report);
            var cls = Classes("overhang.tsv", "prop");
            Assert.AreEqual("OK", cls["Props/OnFloor"]);
            Assert.AreEqual("OVERHANG", cls["Props/OverEdge"]);
        }

        [Test]
        public void MeshScan_OpenSheetIsVisibleOnlyWhereItsBackShows()
        {
            Crate("Closed", 0);
            var free = TestScene.Quad(1);
            free.name = "FreeSheet";
            TestScene.MeshObject("Free", free, new Vector3(2, 1, 0), null, props);
            var flat = TestScene.Quad(1);
            flat.name = "FloorSheet";
            TestScene.MeshObject("Flat", flat, new Vector3(-2, 0.001f, 0), null, props);

            var report = MeshScan.RunBlocking("Props", Out);
            StringAssert.EndsWith("FINDINGS=2 BLOCKERS=1 COMPLETE", report, report);
            var cls = Classes("meshscan.tsv", "mesh");
            Assert.AreEqual("OK", cls["Cube"]);
            Assert.AreEqual("B", cls["FreeSheet"]);
            Assert.AreEqual("B", cls["FloorSheet"]);
            var lines = File.ReadAllText(Path.Combine(Out, "meshscan.tsv"));
            StringAssert.Contains("B\tyes\tFreeSheet", lines);
            StringAssert.Contains("B\tno\tFloorSheet", lines);
        }

        [Test]
        public void JointCheck_MeasuresGapAndReadsTheNameSuffix()
        {
            Joint(Box("Post", new Vector3(0, 0.1f, 0), Vector3.one * 0.2f, props), "Joint_base", new Vector3(0, -0.5f, 0));
            var rope = Box("Rope", new Vector3(1, 0.13f, 0), Vector3.one * 0.2f, props);
            Joint(rope, "Joint_end", new Vector3(0, -0.5f, 0));
            Joint(rope, "Joint_loose__g50", new Vector3(0.2f, -0.5f, 0));
            var hook = Box("Hook", new Vector3(2, 1, 0), Vector3.one * 0.2f, props);
            Joint(hook, "Joint_tip", new Vector3(0, -0.5f, 0));
            Joint(hook, "Joint_stale", new Vector3(0, 1.5f, 0));

            var report = JointCheck.RunBlocking("Props", Out);
            StringAssert.EndsWith("FINDINGS=3 BLOCKERS=3 COMPLETE", report, report);
            var cls = Classes("joints.tsv", "joint");
            Assert.AreEqual("OK", cls["base"]);
            Assert.AreEqual("OPEN", cls["end"]);
            Assert.AreEqual("OK", cls["loose"]);
            Assert.AreEqual("NO_TARGET", cls["tip"]);
            Assert.AreEqual("DETACHED", cls["stale"]);
        }

        ParticleSystem Particles(string name)
        {
            var ps = new GameObject(name).AddComponent<ParticleSystem>();
            ps.transform.SetParent(props, false);
            var main = ps.main;
            main.startSize = 0.1f;
            var shape = ps.shape;
            shape.radius = 0.1f;
            return ps;
        }

        [Test]
        public void ParticleAudit_FindsMissingMaterialSquaresAndEmitterOutsideItsVolume()
        {
            Particles("NoMaterial").GetComponent<ParticleSystemRenderer>().sharedMaterial = null;
            Particles("Squares").GetComponent<ParticleSystemRenderer>().sharedMaterial = TestScene.Unlit(Color.white);
            var wide = Particles("Wide");
            wide.GetComponent<ParticleSystemRenderer>().sharedMaterial = TestScene.Unlit(Color.white);
            var shape = wide.shape;
            shape.shapeType = ParticleSystemShapeType.Box;
            shape.scale = new Vector3(3, 1, 1);
            new GameObject(ParticleAudit.VolumeName).transform.SetParent(wide.transform, false);

            var report = ParticleAudit.RunBlocking("Props", Out);
            StringAssert.EndsWith("FINDINGS=3 BLOCKERS=3 COMPLETE", report, report);
            var cls = Classes("particles.tsv", "system");
            Assert.AreEqual("NO_MATERIAL", cls["Props/NoMaterial"]);
            Assert.AreEqual("NO_TEXTURE|OPAQUE", cls["Props/Squares"]);
            Assert.AreEqual("NO_TEXTURE|OPAQUE|EMITS_OUTSIDE", cls["Props/Wide"]);
        }

        [Test]
        public void UnlitPropAudit_FindsUnlitAndEmissionWithoutLamp()
        {
            var flat = TestScene.Unlit(Color.red);
            flat.name = "FlatRed";
            Crate("Flat", 0).GetComponent<MeshRenderer>().sharedMaterial = flat;
            Crate("Crate", 0, 1).GetComponent<MeshRenderer>().sharedMaterial = Emissive("Painted");
            Crate("Lamp", 0, 2).GetComponent<MeshRenderer>().sharedMaterial = Emissive("Shade");
            Crate("Plain", 0, 3).GetComponent<MeshRenderer>().sharedMaterial = new Material(Shader.Find("Standard")) { name = "Wood" };

            var report = UnlitPropAudit.RunBlocking("Props", Out);
            StringAssert.EndsWith("FINDINGS=2 BLOCKERS=2 COMPLETE", report, report);
            var cls = Classes("unlit.tsv", "material");
            Assert.AreEqual("UNLIT", cls["FlatRed"]);
            Assert.AreEqual("EMISSIVE_NOT_LAMP", cls["Painted"]);
            Assert.AreEqual("EMISSIVE_LAMP", cls["Shade"]);
            Assert.IsFalse(cls.ContainsKey("Wood"));
        }

        static Material Emissive(string name)
        {
            var m = new Material(Shader.Find("Standard")) { name = name };
            m.EnableKeyword("_EMISSION");
            m.SetColor("_EmissionColor", Color.white);
            return m;
        }

        [Test]
        public void GeneratedMeshCensus_ListsSceneMeshesPrimitivesAndBoxAssemblies()
        {
            TestScene.MeshObject("Generated", TestScene.Grid(4, 1, false), Vector3.zero, null, props);
            var ball = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            ball.transform.SetParent(props, false);
            var sign = new GameObject("Sign").transform;
            sign.SetParent(props, false);
            for (int i = 0; i < 3; i++) Box("Part" + i, new Vector3(0, i, 0), Vector3.one * 0.1f, sign);

            var report = GeneratedMeshCensus.RunBlocking("Props", Out);
            StringAssert.EndsWith("FINDINGS=3 BLOCKERS=2 COMPLETE", report, report);
            var cls = Classes("generated.tsv", "example");
            Assert.AreEqual("SCENE_MESH", cls["Props/Generated"]);
            Assert.AreEqual("PRIMITIVE", cls["Props/Sphere"]);
            Assert.AreEqual("BOX_ASSEMBLY", cls["Props/Sign"]);
        }

        [Test]
        public void PropGate_RunsAllSevenAndWritesTheSummary()
        {
            Crate("OnFloor", 0);
            Crate("Floating", 0.05f, 1);

            var report = PropGate.RunBlocking("Props", Out);
            StringAssert.Contains("CHECKS=7 ", report, report);
            StringAssert.EndsWith("COMPLETE", report, report);
            var summary = report.Substring(report.LastIndexOf("PROPGATE ", System.StringComparison.Ordinal));
            Assert.GreaterOrEqual(TestScene.Count(summary, "BLOCKERS"), 1, report);
            Assert.AreEqual(8, File.ReadAllLines(Path.Combine(Out, PropGate.SummaryFile)).Length);
        }
    }
}
