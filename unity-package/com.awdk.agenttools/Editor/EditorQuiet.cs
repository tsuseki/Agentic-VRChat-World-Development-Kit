using System.IO;
using UnityEditor;
using UnityEngine;

namespace AWDK.AgentTools
{
    /// <summary>
    /// Stops two editor popups that interrupt the user and block agent MCP calls (user, 2026-11-28):
    /// - "NormalMap settings" (BumpMapSettingsFixingWindow): silenced via Unity's own
    ///   BumpMapSettings.silentMode, which behaves like the window's "Ignore" button.
    ///   Textures stay as imported; fix real normal maps in their importer.
    /// - "TMP Importer" (TMP_PackageResourceImporterWindow): appears while a project with the
    ///   TextMeshPro package has no TMP Essential Resources. They are imported once, silently.
    /// </summary>
    [InitializeOnLoad]
    static class EditorQuiet
    {
        const string TmpEssentials = "Packages/com.unity.textmeshpro/Package Resources/TMP Essential Resources.unitypackage";

        static EditorQuiet()
        {
            SilenceNormalMapDialog();
            EditorApplication.delayCall += ImportTmpEssentialsIfMissing;
        }

        static void SilenceNormalMapDialog()
        {
            var t = typeof(Editor).Assembly.GetType("UnityEditor.BumpMapSettings");
            var p = t?.GetProperty("silentMode", System.Reflection.BindingFlags.Static | System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.NonPublic);
            if (p == null) { Debug.LogWarning("[AWDK EditorQuiet] BumpMapSettings.silentMode not found; normal-map popup not silenced."); return; }
            p.SetValue(null, true);
        }

        static void ImportTmpEssentialsIfMissing()
        {
            if (!File.Exists(Path.GetFullPath(TmpEssentials))) return;          // no TextMeshPro package
            if (AssetDatabase.FindAssets("t:TMP_Settings").Length > 0) return;  // essentials present
            Debug.Log("[AWDK EditorQuiet] TMP Essential Resources missing; importing them (replaces the TMP Importer popup).");
            AssetDatabase.ImportPackage(TmpEssentials, false);
        }
    }
}
