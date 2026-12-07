using System.Collections.Generic;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace AWDK.AgentTools
{
    /// <summary>
    /// Seats one pillow on its sofa (or a bed with a headboard) the way a real one rests: one long edge down on the seat,
    /// its back face leaning on the backrest at leanDeg from vertical, in the arm-back corner of the chosen end, turned a
    /// few degrees toward the middle, with a small roll. A bolster lies along the back instead. Deterministic: the
    /// variation comes from seed and the pillow's name. Writes the pillow root's rotation and position (Undo-recorded,
    /// scene marked dirty); save the scene yourself, then prove the result with PillowRestCheck and a close-up.
    /// </summary>
    public static class PillowSnap
    {
        const float Contact = 0.002f, ArmClear = 0.02f, Probe = 0.05f, Reach = 1.5f, SeatNormalY = 0.7f, BackNormalY = 0.87f;
        const int MaxPoints = 96, Rounds = 3;

        /// <summary>
        /// side: +1 = the sofa's own right end (a seated person's right hand), -1 = its left end, 0 = the middle of the back.
        /// leanDeg NaN = 15-25 deg from the seed. frontYawDeg NaN = the front read from the mesh (away from the highest
        /// 15 % of its vertices, the backrest); else the world yaw the sofa's seats face (0 = +Z).
        /// </summary>
        public static string Seat(string pillowPath, string sofaPath, int side = 1, int seed = 0, float leanDeg = float.NaN, float frontYawDeg = float.NaN)
        {
            var pillow = One(pillowPath, out string err);
            if (err != null) return "ERROR pillow: " + err;
            var sofa = One(sofaPath, out err);
            if (err != null) return "ERROR sofa: " + err;
            if (pillow == sofa || sofa.IsChildOf(pillow)) return "ERROR the sofa is the pillow or inside it";
            side = System.Math.Sign(side);

            var pr = new List<MeshRenderer>();
            foreach (var r in pillow.GetComponentsInChildren<MeshRenderer>(false))
                if (Gate.Drawn(r) && !Gate.LowerLod(r) && r.GetComponent<MeshFilter>() != null && r.GetComponent<MeshFilter>().sharedMesh != null) pr.Add(r);
            var shape = SoftShape.Of(pr);
            if (shape == null) return "ERROR pillow has no drawn mesh: " + pillowPath;
            var soup = new TriSoup(sofa, pillow);
            if (soup.Count == 0) return "ERROR sofa has no drawn mesh: " + sofaPath;

            // Sofa frame: front, its own right, the seat top, the back face and the arm face.
            var c = soup.Bounds.center;
            Vector3 front;
            if (!float.IsNaN(frontYawDeg)) front = Quaternion.Euler(0, frontYawDeg, 0) * Vector3.forward;
            else
            {
                var b = soup.HighCentroid(0.15f) - c;
                b.y = 0;
                if (b.sqrMagnitude < 1e-6f) return "ERROR cannot read the sofa's front from its mesh; pass frontYawDeg";
                front = -b.normalized;
            }
            var right = Vector3.Cross(Vector3.up, front);
            var probe = new Vector3(c.x, 0, c.z) + front * 0.1f;
            if (!soup.Ray(probe + Vector3.up * (soup.Bounds.max.y + 0.05f), Vector3.down, soup.Bounds.size.y + 0.1f, SeatNormalY, true, out float sd))
                return "ERROR no seat found under the sofa's middle";
            float seatY = soup.Bounds.max.y + 0.05f - sd;
            var mid = new Vector3(probe.x, seatY + 0.2f, probe.z);
            if (!soup.Ray(mid, -front, soup.Bounds.size.magnitude, BackNormalY, false, out float bd))
                return "ERROR no backrest found behind the seat";

            // Variation, deterministic.
            var rng = new System.Random(unchecked((int)Fnv(pillow.name) ^ (seed * 486187739) ^ (side * 7919)));
            float lean = float.IsNaN(leanDeg) ? 15f + 10f * (float)rng.NextDouble() : leanDeg;
            float yaw = side != 0 ? 6f + 8f * (float)rng.NextDouble() : -4f + 8f * (float)rng.NextDouble();
            float roll = -2.5f + 5f * (float)rng.NextDouble();
            if (shape.Bolster) yaw = -3f + 6f * (float)rng.NextDouble(); // lies along the back, nearly parallel

            // Target orientation of the main renderer's mesh axes.
            var face = side != 0
                ? (front * Mathf.Cos(yaw * Mathf.Deg2Rad) - side * right * Mathf.Sin(yaw * Mathf.Deg2Rad)).normalized
                : Quaternion.AngleAxis(yaw, Vector3.up) * front;
            var tr = shape.Main.transform;
            var col = new Vector3[3];
            var m = tr.localToWorldMatrix;
            for (int i = 0; i < 3; i++) col[i] = ((Vector3)m.GetColumn(i)).normalized;
            var want = new Vector3[3];
            int a0, a1;
            Vector3 w0, w1;
            if (shape.Bolster)
            {
                var along = Vector3.Cross(Vector3.up, Quaternion.AngleAxis(yaw, Vector3.up) * front).normalized;
                a0 = shape.Local[2]; w0 = along * Sign(Vector3.Dot(col[a0], along));
                a1 = shape.Local[0]; w1 = Vector3.up * Sign(Vector3.Dot(col[a1], Vector3.up));
                lean = 0; roll = 0;
            }
            else
            {
                var n = (face * Mathf.Cos(lean * Mathf.Deg2Rad) + Vector3.up * Mathf.Sin(lean * Mathf.Deg2Rad)).normalized;
                var up = (Vector3.up * Mathf.Cos(lean * Mathf.Deg2Rad) - face * Mathf.Sin(lean * Mathf.Deg2Rad)).normalized;
                up = Quaternion.AngleAxis(roll, n) * up;
                a0 = shape.Local[0]; w0 = n * Sign(Vector3.Dot(col[a0], face));
                // A lumbar pillow lies on its long edge; a square one keeps whichever side is nearer up now.
                bool lumbar = (shape.Size[2] - shape.Size[1]) > 0.15f * shape.Size[2];
                a1 = lumbar ? shape.Local[1] : (Mathf.Abs(Vector3.Dot(col[shape.Local[1]], Vector3.up)) >= Mathf.Abs(Vector3.Dot(col[shape.Local[2]], Vector3.up)) ? shape.Local[1] : shape.Local[2]);
                w1 = up * Sign(Vector3.Dot(col[a1], Vector3.up));
            }
            want[a0] = w0; want[a1] = w1;
            int a2 = 3 - a0 - a1;
            // Keep the basis right-handed in Unity's sense (x cross y = z).
            if (a2 == 2) want[2] = Vector3.Cross(want[0], want[1]);
            else if (a2 == 0) want[0] = Vector3.Cross(want[1], want[2]);
            else want[1] = Vector3.Cross(want[2], want[0]);
            var rendererRot = Quaternion.LookRotation(want[2], want[1]);
            var rel = Quaternion.Inverse(pillow.rotation) * tr.rotation;

            Undo.RecordObject(pillow, "PillowSnap");
            pillow.rotation = rendererRot * Quaternion.Inverse(rel);

            // Start over the seat in front of the back, toward the chosen end, clear above everything.
            var pts = Points(pr);
            var ext = Extents(pts, right, front);
            var backPoint = mid - front * bd;
            float armDist = float.NaN;
            if (side != 0 && soup.Ray(mid, side * right, soup.Bounds.size.magnitude, BackNormalY, false, out float ad)) armDist = ad;
            float halfSeat = float.IsNaN(armDist) ? Mathf.Abs(Vector3.Dot(soup.Bounds.extents, right)) - 0.05f : armDist;
            var start = backPoint + front * (ext.y * 0.5f + 0.05f) + side * right * Mathf.Max(0, halfSeat - ext.x * 0.5f - 0.05f);
            pillow.position += new Vector3(start.x, seatY + 0.05f + (Center(pr).y - Low(pts)), start.z) - Center(pr);

            // Snap: seat, back, arm, a few rounds (each move changes what is under and behind it).
            float seatGap = float.NaN, backGap = float.NaN, armGap = float.NaN;
            for (int k = 0; k < Rounds; k++)
            {
                seatGap = SnapDown(pillow, pr, soup);
                backGap = SnapAlong(pillow, pr, soup, -front, Contact);
                if (side != 0 && !shape.Bolster) armGap = SnapAlong(pillow, pr, soup, side * right, ArmClear);
            }
            seatGap = SnapDown(pillow, pr, soup);
            backGap = SnapAlong(pillow, pr, soup, -front, Contact);
            seatGap = SnapDown(pillow, pr, soup);

            EditorSceneManager.MarkSceneDirty(pillow.gameObject.scene);
            var sb = new StringBuilder();
            sb.Append(string.Format(Util.Inv,
                "PILLOWSNAP pillow={0} sofa={1} side={2} shape={3} lean_deg={4:0.0} yaw_in_deg={5:0.0} roll_deg={6:0.0} seat_gap_m={7} back_gap_m={8} arm_gap_m={9} position={10} rotation={11}",
                Util.PathOf(pillow), Util.PathOf(sofa), side, shape.Bolster ? "bolster" : "flat", lean, yaw, roll,
                Gate.Cell(seatGap), Gate.Cell(backGap), Gate.Cell(armGap), Util.F3(pillow.position), Util.F3(pillow.eulerAngles)));
            if (float.IsNaN(seatGap) || float.IsNaN(backGap)) sb.Append(" WARNING seat or back not reached: look at it");
            sb.Append(" DONE; save the scene, run PillowRestCheck on it and look at a close-up");
            return sb.ToString();
        }

        static Transform One(string path, out string err)
        {
            err = null;
            var found = Util.ResolveRoots(path);
            if (string.IsNullOrWhiteSpace(path) || found.Count == 0) { err = "not found in any loaded scene: " + path; return null; }
            if (found.Count > 1) { err = "path is ambiguous (" + found.Count + " objects): " + path; return null; }
            return found[0];
        }

        static float Sign(float v) => v < 0 ? -1f : 1f;

        static uint Fnv(string s)
        {
            uint h = 2166136261;
            foreach (char ch in s) { h ^= ch; h *= 16777619; }
            return h;
        }

        static List<Vector3> Points(List<MeshRenderer> rs)
        {
            var all = new List<Vector3>();
            foreach (var r in rs)
            {
                var v = r.GetComponent<MeshFilter>().sharedMesh.vertices;
                var m = r.localToWorldMatrix;
                foreach (var p in v) all.Add(m.MultiplyPoint3x4(p));
            }
            return all;
        }

        /// <summary>The (at most MaxPoints) candidates farthest along dir: the points that touch first.</summary>
        static List<Vector3> Leading(List<Vector3> cand, Vector3 dir)
        {
            if (cand.Count <= MaxPoints) return cand;
            cand.Sort((p, q) => Vector3.Dot(q, dir).CompareTo(Vector3.Dot(p, dir)));
            return cand.GetRange(0, MaxPoints);
        }

        static float Low(List<Vector3> pts)
        {
            float y = float.MaxValue;
            foreach (var p in pts) if (p.y < y) y = p.y;
            return y;
        }

        static Vector3 Center(List<MeshRenderer> rs)
        {
            var b = rs[0].bounds;
            foreach (var r in rs) b.Encapsulate(r.bounds);
            return b.center;
        }

        /// <summary>x: size along a, y: size along b.</summary>
        static Vector2 Extents(List<Vector3> pts, Vector3 a, Vector3 b)
        {
            float a0 = float.MaxValue, a1 = float.MinValue, b0 = float.MaxValue, b1 = float.MinValue;
            foreach (var p in pts)
            {
                float x = Vector3.Dot(p, a), y = Vector3.Dot(p, b);
                a0 = Mathf.Min(a0, x); a1 = Mathf.Max(a1, x); b0 = Mathf.Min(b0, y); b1 = Mathf.Max(b1, y);
            }
            return new Vector2(a1 - a0, b1 - b0);
        }

        /// <summary>Sets the pillow on the highest seat face under its lowest 3 cm, Contact above it; returns that gap (NaN: no seat).</summary>
        static float SnapDown(Transform pillow, List<MeshRenderer> rs, TriSoup soup)
        {
            var pts = Points(rs);
            float low = Low(pts), best = float.NaN;
            var cand = new List<Vector3>();
            foreach (var p in pts) if (p.y <= low + 0.03f) cand.Add(p);
            foreach (var p in Leading(cand, Vector3.down))
            {
                if (!soup.Ray(p + Vector3.up * Probe, Vector3.down, Reach, SeatNormalY, true, out float d)) continue;
                float gap = d - Probe;
                if (float.IsNaN(best) || gap < best) best = gap;
            }
            if (float.IsNaN(best)) return float.NaN;
            pillow.position += Vector3.down * (best - Contact);
            return Contact;
        }

        /// <summary>Slides the pillow along dir until its nearest point is clear from a face that is not a seat; returns that gap.</summary>
        static float SnapAlong(Transform pillow, List<MeshRenderer> rs, TriSoup soup, Vector3 dir, float clear)
        {
            var pts = Points(rs);
            float low = Low(pts), best = float.NaN;
            var cand = new List<Vector3>();
            foreach (var p in pts) if (p.y >= low + 0.01f) cand.Add(p); // the edge on the seat never decides the contact
            foreach (var p in Leading(cand, dir))
            {
                if (!soup.Ray(p - dir * Probe, dir, Reach, BackNormalY, false, out float d)) continue;
                float gap = d - Probe;
                if (float.IsNaN(best) || gap < best) best = gap;
            }
            if (float.IsNaN(best)) return float.NaN;
            pillow.position += dir * (best - clear);
            return clear;
        }

        /// <summary>World triangles of a support's drawn LOD0 meshes, the pillow's subtree left out.</summary>
        sealed class TriSoup
        {
            readonly List<Vector3> a = new List<Vector3>(), b = new List<Vector3>(), c = new List<Vector3>(), n = new List<Vector3>();
            readonly List<Vector3> allPts = new List<Vector3>();
            public Bounds Bounds;
            public int Count => a.Count;

            public TriSoup(Transform support, Transform skip)
            {
                bool any = false;
                foreach (var r in support.GetComponentsInChildren<MeshRenderer>(false))
                {
                    if (!Gate.Drawn(r) || Gate.LowerLod(r) || r.transform.IsChildOf(skip)) continue;
                    var mf = r.GetComponent<MeshFilter>();
                    if (mf == null || mf.sharedMesh == null) continue;
                    var mesh = mf.sharedMesh;
                    var m = r.localToWorldMatrix;
                    bool flip = m.determinant < 0;
                    var v = mesh.vertices;
                    var w = new Vector3[v.Length];
                    for (int i = 0; i < v.Length; i++) { w[i] = m.MultiplyPoint3x4(v[i]); allPts.Add(w[i]); }
                    for (int s = 0; s < mesh.subMeshCount; s++)
                    {
                        if (mesh.GetTopology(s) != MeshTopology.Triangles) continue;
                        var idx = mesh.GetTriangles(s);
                        for (int k = 0; k + 2 < idx.Length; k += 3)
                        {
                            var p0 = w[idx[k]]; var p1 = w[idx[k + (flip ? 2 : 1)]]; var p2 = w[idx[k + (flip ? 1 : 2)]];
                            a.Add(p0); b.Add(p1); c.Add(p2);
                            n.Add(Vector3.Cross(p1 - p0, p2 - p0).normalized);
                        }
                    }
                    if (any) Bounds.Encapsulate(r.bounds); else { Bounds = r.bounds; any = true; }
                }
            }

            /// <summary>Centroid of the vertices in the top share of the height range (a sofa's backrest, a bed's headboard).</summary>
            public Vector3 HighCentroid(float share)
            {
                float cut = Bounds.max.y - share * Bounds.size.y;
                var sum = Vector3.zero;
                int k = 0;
                foreach (var p in allPts) if (p.y >= cut) { sum += p; k++; }
                return k > 0 ? sum / k : Bounds.center;
            }

            /// <summary>Nearest hit along d. seat: only faces with normal.y over normalY; else only faces with |normal.y| at most normalY.</summary>
            public bool Ray(Vector3 o, Vector3 d, float max, float normalY, bool seat, out float dist)
            {
                dist = float.MaxValue;
                var end = o + d * max;
                var lo = Vector3.Min(o, end); var hi = Vector3.Max(o, end);
                for (int i = 0; i < a.Count; i++)
                {
                    var p0 = a[i]; var p1 = b[i]; var p2 = c[i];
                    if (Mathf.Max(p0.x, Mathf.Max(p1.x, p2.x)) < lo.x || Mathf.Min(p0.x, Mathf.Min(p1.x, p2.x)) > hi.x) continue;
                    if (Mathf.Max(p0.y, Mathf.Max(p1.y, p2.y)) < lo.y || Mathf.Min(p0.y, Mathf.Min(p1.y, p2.y)) > hi.y) continue;
                    if (Mathf.Max(p0.z, Mathf.Max(p1.z, p2.z)) < lo.z || Mathf.Min(p0.z, Mathf.Min(p1.z, p2.z)) > hi.z) continue;
                    if (seat ? n[i].y <= normalY : Mathf.Abs(n[i].y) > normalY) continue;
                    if (Gate.RayTri(o, d, p0, p1, p2, out float t) && t <= max && t < dist) dist = t;
                }
                return dist < float.MaxValue;
            }
        }
    }
}
