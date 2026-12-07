using System.Collections.Generic;
using System.IO;
using NUnit.Framework;
using UnityEngine;

namespace AWDK.AgentTools.Tests
{
    /// <summary>
    /// Planted pillow poses on a box sofa: seat top at y = 0.45, its back face at z = 0.25, its front toward -Z.
    /// Positive controls: a pillow balanced on one corner is flagged, a pillow leaning on one edge passes.
    /// </summary>
    public class PillowRestTests
    {
        const string Out = "Temp/AwdkPillowTests";
        const float SeatTop = 0.45f, BackFace = 0.25f;
        static readonly Vector3 Upright = new Vector3(0.45f, 0.45f, 0.15f), Lying = new Vector3(0.45f, 0.15f, 0.45f);
        Transform props;

        [SetUp]
        public void SetUp()
        {
            TestScene.Fresh();
            Box("Floor", new Vector3(0, -0.5f, 0), new Vector3(10, 1, 10), Quaternion.identity, null);
            props = new GameObject("Props").transform;
        }

        static GameObject Box(string name, Vector3 pos, Vector3 size, Quaternion rot, Transform parent)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Cube);
            go.name = name;
            if (parent != null) go.transform.SetParent(parent, false);
            go.transform.SetPositionAndRotation(pos, rot);
            go.transform.localScale = size;
            return go;
        }

        /// <summary>Seat, back over the full width, two arms lower than the back. Seat width w, x from -w/2 to w/2.</summary>
        static Transform Sofa(float w)
        {
            var sofa = new GameObject("Sofa").transform;
            Box("Seat", new Vector3(0, SeatTop * 0.5f, 0), new Vector3(w, SeatTop, 0.9f), Quaternion.identity, sofa);
            Box("Back", new Vector3(0, 0.7f, 0.35f), new Vector3(w + 0.4f, 0.5f, 0.2f), Quaternion.identity, sofa);
            Box("ArmL", new Vector3(w * 0.5f + 0.1f, 0.325f, 0), new Vector3(0.2f, 0.65f, 0.9f), Quaternion.identity, sofa);
            Box("ArmR", new Vector3(-w * 0.5f - 0.1f, 0.325f, 0), new Vector3(0.2f, 0.65f, 0.9f), Quaternion.identity, sofa);
            return sofa;
        }

        /// <summary>A cube pillow whose lowest point is at bottom; its farthest-back point at backZ, or its centre at z.</summary>
        GameObject Pillow(string name, Vector3 size, Quaternion rot, float x, float bottom, float? backZ, float z = -0.1f)
        {
            var go = Box(name, Vector3.zero, size, rot, props);
            var b = go.GetComponent<Renderer>().bounds;
            go.transform.position += new Vector3(x - b.center.x, bottom - b.min.y, backZ.HasValue ? backZ.Value - b.max.z : z - b.center.z);
            return go;
        }

        static Dictionary<string, string> Classes()
        {
            var lines = File.ReadAllLines(Path.Combine(Out, "pillowrest.tsv"));
            int key = System.Array.IndexOf(lines[0].Split('\t'), "prop");
            Assert.GreaterOrEqual(key, 0, lines[0]);
            var map = new Dictionary<string, string>();
            for (int i = 1; i < lines.Length; i++)
            {
                var cells = lines[i].Split('\t');
                map[cells[key]] = cells[0];
            }
            return map;
        }

        [Test]
        public void FlagsCornerHoverPenetrationAndNoBack()
        {
            Sofa(5f);
            Pillow("Pillow_Lean", Upright, Quaternion.Euler(20, 0, 0), -2f, SeatTop + 0.002f, BackFace - 0.003f);
            Pillow("Pillow_Corner", Upright, Quaternion.Euler(20, 0, 0) * Quaternion.Euler(0, 0, 45), -1.2f, SeatTop + 0.002f, BackFace - 0.003f);
            Pillow("Pillow_Hover", Lying, Quaternion.Euler(0, 10, 0), -0.4f, SeatTop + 0.03f, null);
            Pillow("Pillow_Sunk", Lying, Quaternion.Euler(0, 25, 0), 0.4f, SeatTop - 0.03f, null);
            Pillow("Pillow_Open", Upright, Quaternion.identity, 1.2f, SeatTop + 0.002f, null, -0.2f);
            Pillow("Pillow_Flat", Lying, Quaternion.Euler(0, -15, 0), 2f, SeatTop + 0.002f, null);
            Box("Vase", new Vector3(0, 1.5f, -0.1f), Vector3.one * 0.2f, Quaternion.Euler(30, 0, 45), props); // not a soft good

            var report = PillowRestCheck.RunBlocking("Props", Out);
            StringAssert.EndsWith("FINDINGS=4 BLOCKERS=4 COMPLETE", report, report);
            var cls = Classes();
            Assert.AreEqual(6, cls.Count, report);
            Assert.AreEqual("OK", cls["Props/Pillow_Lean"]);
            Assert.AreEqual("CORNER_REST", cls["Props/Pillow_Corner"]);
            Assert.AreEqual("HOVER", cls["Props/Pillow_Hover"]);
            Assert.AreEqual("PENETRATION", cls["Props/Pillow_Sunk"]);
            Assert.AreEqual("NO_BACK", cls["Props/Pillow_Open"]);
            Assert.AreEqual("OK", cls["Props/Pillow_Flat"]);
        }

        [Test]
        public void FlagsIdenticalCopiesButNotAVariedOne()
        {
            Sofa(3f);
            Pillow("Pillow_A", Upright, Quaternion.Euler(20, 0, 0), -1f, SeatTop + 0.002f, BackFace - 0.003f);
            Pillow("Pillow_B", Upright, Quaternion.Euler(20, 0, 0), 0f, SeatTop + 0.002f, BackFace - 0.003f);
            Pillow("Pillow_C", Upright, Quaternion.Euler(20, 7, 0), 1f, SeatTop + 0.002f, BackFace - 0.003f);

            var report = PillowRestCheck.RunBlocking("Props", Out);
            StringAssert.EndsWith("FINDINGS=2 BLOCKERS=0 COMPLETE", report, report);
            var cls = Classes();
            Assert.AreEqual("SAME_POSE", cls["Props/Pillow_A"]);
            Assert.AreEqual("SAME_POSE", cls["Props/Pillow_B"]);
            Assert.AreEqual("OK", cls["Props/Pillow_C"]);
        }

        [Test]
        public void PillowSnap_SeatsACornerBalancedPillowSoItPasses()
        {
            Sofa(2f);
            Box("Pillow_R", new Vector3(0.3f, 1.6f, -0.3f), Upright, Quaternion.Euler(30, 20, 45), props);
            Box("Pillow_L", new Vector3(-0.3f, 1.6f, -0.3f), Upright, Quaternion.Euler(-10, 70, 40), props);

            var r = PillowSnap.Seat("Props/Pillow_R", "Sofa", 1, 0);
            StringAssert.StartsWith("PILLOWSNAP", r, r);
            StringAssert.DoesNotContain("WARNING", r, r);
            var l = PillowSnap.Seat("Props/Pillow_L", "Sofa", -1, 0);
            StringAssert.StartsWith("PILLOWSNAP", l, l);
            StringAssert.DoesNotContain("WARNING", l, l);

            var report = PillowRestCheck.RunBlocking("Props", Out);
            StringAssert.EndsWith("FINDINGS=0 BLOCKERS=0 COMPLETE", report, report + "\n" + r + "\n" + l);
            var cls = Classes();
            Assert.AreEqual("OK", cls["Props/Pillow_R"]);
            Assert.AreEqual("OK", cls["Props/Pillow_L"]);
            // Each sits at its own end: the sofa's right (-X here) and left (+X).
            Assert.Less(GameObject.Find("Pillow_R").transform.position.x, -0.4f);
            Assert.Greater(GameObject.Find("Pillow_L").transform.position.x, 0.4f);
        }
    }
}
