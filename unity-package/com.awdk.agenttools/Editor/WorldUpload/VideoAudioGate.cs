using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;
using UnityEditor;
using UnityEngine;
using UnityEngine.SceneManagement;
using VRC.SDK3.Video.Components.AVPro;
using VRC.SDKBase.Editor.BuildPipeline;

namespace AWDK.AgentTools
{
    /// <summary>
    /// Blocks the SDK build (Build and Test, Build and Publish) of a world where several video players could be heard at the same time.
    /// With two or more AVPro video players in the open scenes, every speaker's AudioSource must be referenced by an active zone script:
    /// a component whose class name ends in "AudioZones" and whose source switches <c>.enabled</c> (kit template <c>VideoAudioZones</c>).
    /// Also blocks, with any number of players, an audio filter component on a speaker's GameObject: with one there, even disabled,
    /// the real client plays the speaker at full volume at every distance and ignores mute. ClientSim hides that.
    /// Bridge eval: <c>return AWDK.AgentTools.VideoAudioGate.Check();</c> (read-only, first word OK or FAIL).
    /// </summary>
    public sealed class VideoAudioGate : IVRCSDKBuildRequestedCallback
    {
        static readonly Regex SwitchesEnabled = new Regex(@"\.enabled\s*=[^=]");

        public int callbackOrder => -100;

        public bool OnBuildRequested(VRCSDKRequestedBuildType requestedBuildType)
        {
            if (requestedBuildType != VRCSDKRequestedBuildType.Scene) return true;
            string report = Check();
            if (report.StartsWith("OK")) return true;
            Debug.LogError("[AWDK VideoAudioGate] BUILD BLOCKED. " + report);
            return false;
        }

        public static string Check()
        {
            var roots = new List<GameObject>();
            for (int i = 0; i < SceneManager.sceneCount; i++)
                if (SceneManager.GetSceneAt(i).isLoaded) roots.AddRange(SceneManager.GetSceneAt(i).GetRootGameObjects());

            var speakers = roots.SelectMany(r => r.GetComponentsInChildren<VRCAVProVideoSpeaker>(true))
                .Where(s => s.VideoPlayer != null && !EditorOnly(s.transform)).ToList();
            var filtered = speakers.Where(HasFilter).ToList();
            if (filtered.Count > 0)
                return "FAIL audio filter on a video speaker (no distance falloff and no mute in the client, even when the filter is disabled). Remove the filter component from:"
                    + string.Concat(filtered.Select(s => "\n  " + Path(s.transform)));

            int players = speakers.Select(s => s.VideoPlayer).Distinct().Count();
            if (players < 2) return "OK " + players + " video player(s) with speakers: no zones needed";

            var covered = new HashSet<Object>();
            var zones = new List<string>();
            foreach (var mb in roots.SelectMany(r => r.GetComponentsInChildren<MonoBehaviour>(true)))
            {
                if (mb == null || !mb.GetType().Name.EndsWith("AudioZones") || EditorOnly(mb.transform)) continue;
                if (!mb.enabled || !mb.gameObject.activeInHierarchy)
                {
                    zones.Add(mb.GetType().Name + " (ignored: switched off)");
                    continue;
                }
                var script = MonoScript.FromMonoBehaviour(mb);
                if (script == null || !SwitchesEnabled.IsMatch(script.text))
                {
                    zones.Add(mb.GetType().Name + " (ignored: never sets AudioSource.enabled)");
                    continue;
                }
                zones.Add(mb.GetType().Name);
                var it = new SerializedObject(mb).GetIterator();
                while (it.Next(true))
                    if (it.propertyType == SerializedPropertyType.ObjectReference && it.objectReferenceValue is AudioSource a) covered.Add(a);
            }

            var open = speakers.Where(s => !covered.Contains(s.GetComponent<AudioSource>())).ToList();
            var sb = new StringBuilder();
            sb.Append(open.Count == 0 ? "OK " : "FAIL ").Append(players).Append(" video players, ").Append(speakers.Count)
              .Append(" speakers, zone scripts: ").Append(zones.Count == 0 ? "none" : string.Join(", ", zones));
            if (open.Count > 0)
            {
                sb.Append(". These speakers would be heard in the whole world; add them to VideoAudioZones (.omp/templates/udon/VideoAudioZones.cs.txt):");
                foreach (var s in open) sb.Append("\n  ").Append(Path(s.transform));
            }
            return sb.ToString();
        }

        // measured in the client with AudioLowPassFilter; the other built-in filters use the same mechanism and are blocked as well
        static bool HasFilter(Component c) =>
            c.GetComponent<AudioLowPassFilter>() || c.GetComponent<AudioHighPassFilter>() || c.GetComponent<AudioEchoFilter>() ||
            c.GetComponent<AudioDistortionFilter>() || c.GetComponent<AudioReverbFilter>() || c.GetComponent<AudioChorusFilter>();

        static bool EditorOnly(Transform t)
        {
            for (; t != null; t = t.parent) if (t.CompareTag("EditorOnly")) return true;
            return false;
        }

        static string Path(Transform t) => t.parent == null ? t.name : Path(t.parent) + "/" + t.name;
    }
}
