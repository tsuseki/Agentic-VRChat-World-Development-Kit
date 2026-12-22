using System;
using System.IO;
using System.Runtime.InteropServices;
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
    ///   that pops over other apps, fullscreen video included. Closing it from an editor tick is too
    ///   late: Bakery opens it and then blocks the main thread for the whole scene export. So the
    ///   DLL's "show" function is turned into a no-op in this process's memory on every script load;
    ///   the file on disk is untouched. The bake runs unchanged; cancel it from code
    ///   (bakery-light-baking skill, cancel procedure).
    /// </summary>
    [InitializeOnLoad]
    public static class EditorQuiet
    {
        const string TmpEssentials = "Packages/com.unity.textmeshpro/Package Resources/TMP Essential Resources.unitypackage";

        static EditorQuiet()
        {
            SilenceNormalMapDialog();
            EditorApplication.delayCall += ImportTmpEssentialsIfMissing;
            BlockBakeryProgressWindow();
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

        [DllImport("kernel32", CharSet = CharSet.Unicode)] static extern IntPtr GetModuleHandle(string name);
        [DllImport("kernel32", CharSet = CharSet.Ansi)] static extern IntPtr GetProcAddress(IntPtr module, string name);
        [DllImport("kernel32")] static extern bool VirtualProtect(IntPtr address, UIntPtr size, uint protect, out uint oldProtect);

        static readonly byte[] ReturnZero = { 0x31, 0xC0, 0xC3 };               // x64: xor eax,eax; ret

        /// <summary>True when Bakery's window can't open in this editor process.</summary>
        public static bool BakeryWindowBlocked
        {
            get
            {
                var show = GetProcAddress(GetModuleHandle("simpleProgressBar.dll"), "simpleProgressBarShow");
                if (show == IntPtr.Zero) return false;
                for (int i = 0; i < ReturnZero.Length; i++) if (Marshal.ReadByte(show, i) != ReturnZero[i]) return false;
                return true;
            }
        }

        static void BlockBakeryProgressWindow()
        {
            Type ft = null;
            foreach (var a in AppDomain.CurrentDomain.GetAssemblies()) { ft = a.GetType("ftRenderLightmap"); if (ft != null) break; }  // lives in BakeryEditorAssembly
            if (ft == null) return;                                             // no Bakery in this project
            ft.GetMethod("simpleProgressBarCancelled")?.Invoke(null, null);     // harmless call that loads the DLL
            var show = GetProcAddress(GetModuleHandle("simpleProgressBar.dll"), "simpleProgressBarShow");
            var size = (UIntPtr)(uint)ReturnZero.Length;
            if (show == IntPtr.Zero || !VirtualProtect(show, size, 0x40, out var old)) { Debug.LogWarning("[AWDK EditorQuiet] Bakery progress window not blocked; it will pop up during bakes."); return; }
            Marshal.Copy(ReturnZero, 0, show, ReturnZero.Length);
            VirtualProtect(show, size, old, out _);
        }
    }
}
