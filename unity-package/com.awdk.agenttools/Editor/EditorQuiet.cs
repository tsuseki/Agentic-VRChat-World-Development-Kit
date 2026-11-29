using System.IO;
using UnityEditor;
using UnityEngine;

namespace AWDK.AgentTools
{
    /// <summary>
    /// Stops editor popups that interrupt the user and block agent bridge calls (user, 2026-11-28):
    /// - "NormalMap settings" (BumpMapSettingsFixingWindow): silenced via Unity's own
    ///   BumpMapSettings.silentMode, which behaves like the window's "Ignore" button.
    ///   Textures stay as imported; fix real normal maps in their importer.
    /// - "TMP Importer" (TMP_PackageResourceImporterWindow): appears while a project with the
    ///   TextMeshPro package has no TMP Essential Resources. They are imported once, silently.
    /// - Bakery's native "Progress [N%]" window (simpleProgressBar.dll), a separate Win32 window
    ///   that pops over other apps during every bake. Bakery re-enables it at each bake start, so
    ///   each editor tick turns ftRenderLightmap.showProgressBar off and closes the window. The
    ///   bake runs unchanged; cancel it from code (bakery-light-baking skill, cancel procedure).
    /// </summary>
    [InitializeOnLoad]
    static class EditorQuiet
    {
        const string TmpEssentials = "Packages/com.unity.textmeshpro/Package Resources/TMP Essential Resources.unitypackage";

        static EditorQuiet()
        {
            SilenceNormalMapDialog();
            EditorApplication.delayCall += ImportTmpEssentialsIfMissing;
            EditorApplication.delayCall += HookBakeryProgressWindow;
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

        static System.Reflection.FieldInfo bakeryShowProgress;
        static System.Reflection.MethodInfo bakeryProgressEnd;

        static void HookBakeryProgressWindow()
        {
            System.Type ft = null;
            foreach (var a in System.AppDomain.CurrentDomain.GetAssemblies()) { ft = a.GetType("ftRenderLightmap"); if (ft != null) break; }  // lives in BakeryEditorAssembly
            if (ft == null) return;                                             // no Bakery in this project
            const System.Reflection.BindingFlags S = System.Reflection.BindingFlags.Static | System.Reflection.BindingFlags.Public;
            bakeryShowProgress = ft.GetField("showProgressBar", S);
            bakeryProgressEnd = ft.GetMethod("simpleProgressBarEnd", S);
            if (bakeryShowProgress == null || bakeryProgressEnd == null) { Debug.LogWarning("[AWDK EditorQuiet] Bakery progress-bar API not found; its window stays."); return; }
            EditorApplication.update += HideBakeryProgressWindow;
        }

        static void HideBakeryProgressWindow()
        {
            if (!(bool)bakeryShowProgress.GetValue(null)) return;
            bakeryShowProgress.SetValue(null, false);
            bakeryProgressEnd.Invoke(null, null);                               // close the window opened this tick
        }
    }
}
