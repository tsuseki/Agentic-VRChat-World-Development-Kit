---
name: unity-editor-bridge
description: Driving the open Unity Editor from an agent through the editor bridge (MCP for Unity, TunaSync Unity MCP, later the Unity CLI) — the kit's fixed bridge actions (`target`, `eval`, `console`, `refresh`, `find`, `delete-asset`, `capture`) and how each bridge product provides them, short time-budgeted `eval` calls, the Start/Status pattern for long jobs, the write lease, dirty-marking and saving scenes, compile-error checks, persistent capture cameras, locale-safe floats, and the editor-scripting traps that silently corrupt a scene. Load before the first editor call of a session, before writing any C# for `eval`, or when a bridge call times out or is refused, a save does not stick, play mode will not start, or a scripted edit "succeeded" but the scene disagrees.
---

# Driving the Unity Editor through the editor bridge

Scope: Unity 2022.3 (the VRChat-supported editor). The **editor bridge** is whatever connects the
agent to the open editor. The kit names a few **bridge actions** (§0); this skill is the only place
that maps them to a product's tool names, and every other kit file says `eval`, `console`, `refresh`
and so on. Which bridge this machine uses: `unity-bridge` in `.omp/local/config.md` (unset = MCP for
Unity). Install and editor preferences: `.omp/docs/bootstrap.md` §3. The `com.awdk.agenttools` API
(`ZFightScan`, `ZFightRender`, `WorldCapture`, `PerfSample`, `WorldAudit`): `.omp/docs/unity-tools.md`.
No native MCP support in your host: `.omp/scripts/unity_mcp.py` (see `.omp/scripts/README.md`).

**Drive the live editor, never the files.** Hand-edited `.unity` YAML needs a manual reload, is
clobbered when the editor saves its in-memory state, and cannot add DLL-based components (e.g.
`VRCUiShape`). Reading YAML is fine: re-apply old values from git by indexing the committed scene by fileID,
following the GameObject's Transform, matching by `m_Name`, then setting the values by script. While another agent
owns the editor, plan offline with `python .omp/skills/unity-editor-bridge/scripts/scene_tree.py <scene.unity>`
(roots, and prefab-instance counts by source prefab per second-level path, ~2 s per scene; read-only).

## 0. Bridge actions

| Action | Meaning |
|---|---|
| `target` | Choose which open editor (project) a call goes to, on every call |
| `eval` | Run a C# method body on the editor's main thread and return its `return` value |
| `console` | Read the editor console (errors, warnings, logs) |
| `refresh` | Make the editor pick up files changed on disk and recompile scripts |
| `find` | Find scene objects by name, component type or subtree without writing C# |
| `delete-asset` | Delete an asset through the editor (asset and `.meta` together) |
| `capture` | Render a picture. On every bridge this is `eval` calling `AWDK.AgentTools.WorldCapture` (§6), never a bridge's own screenshot tool |

Read each tool's schema as your host exposes it before first use; hosts rename tools (a prefix per
server) and argument names differ by version.

### MCP for Unity (CoplayDev unity-mcp)

| Action | Tool |
|---|---|
| `target` | List editors via the `mcpforunity://instances` resource; pin with `set_active_instance` (exact `Name@hash`) **and** pass `unity_instance` on every call: the session default does not reliably stick |
| `eval` | `execute_code` with `{"action": "execute", "code": "..."}` (`compiler: roslyn`) |
| `console` | `read_console`; errors only: `{"action": "get", "types": ["error"], "count": "20", "format": "plain"}` (`"format": "detailed", "include_stacktrace": true` for stacks) |
| `refresh` | `refresh_unity` with `{"compile": "request", "wait_for_ready": false}`; `wait_for_ready: true` has blocked past the client timeout and killed the calling kernel |
| `find` | `find_gameobjects` |
| `delete-asset` | `manage_asset` with the `delete` action; `AssetDatabase.DeleteAsset` inside `eval` hung and killed the calling session |

- **Time limit.** The server gives up on an `eval` after roughly 10 s; some timeouts arrive only at 30 s.
- **Compiler.** Without Roslyn installed `eval` silently falls back to a C# 6 compiler (bootstrap §3).
- **Wrapper.** The body is compiled inside a class with exactly `using System; System.Collections.Generic;
  System.Linq; System.Reflection; UnityEngine; UnityEditor;`.
- **Blocked text patterns.** The server refuses any body containing `System.IO.File.Delete`,
  `System.IO.Directory.Delete`, `FileUtil.DeleteFileOrDirectory`, `AssetDatabase.DeleteAsset`,
  `AssetDatabase.MoveAssetToTrash`, `EditorApplication.Exit`, `Process.Start`, `Process.Kill`, `while(true)` or
  `for(;;)` (a substring check, case-insensitive). Delete scratch files from the shell, run exes from the shell or
  PowerShell, and use bounded loops or an `EditorApplication.update` job. Methods of a compiled editor script are not
  scanned.
- **No lock between agents.** Nothing stops two sessions writing at once; §1.3 is the only protection.
- **Connection.** In stdio mode the bridge auto-starts and revives after "End Session" on the next
  recompile; a bridge that seems down may have bound a fallback port (`StdioBridgeHost.StartAutoConnect()`
  rebinds). A server started with `uvx --offline` fails when the package is not in the uv cache; the
  editor side must show "Session Active".
- **Its screenshot tool.** `manage_camera` with `view_position`/`view_rotation` renders through a
  temporary ~60° perspective camera, ignoring the named camera's projection and FOV; frame plans by
  distance (visible half-height ≈ height above subject × 0.577, view_rotation `[90,0,0]`) and pass
  `include_image: true`, `max_resolution: 1600` (default 640 px is unreadable).
- `refresh_unity` reporting `recovered_from_disconnect` means the compile was interrupted (§5).
- API lookup: the `unity_reflect` tool.

### TunaSync Unity MCP

Unity 2022.3 only (its eval probe refuses other major versions). Facts below were measured on
version 2.6.10 or read from its package source.

| Action | Tool |
|---|---|
| `target` | `project` argument (project name or path) on every call; `unity_health_check` must answer `status: ok`, `connectionState: ready` for that project |
| `eval` | `execute_editor_command` with `code` (statements are auto-wrapped); the answer carries `result`, `logs`, `executionMs` |
| `console` | `get_logs` with `level: error` (add `regex: "error CS"` for compile errors) |
| `refresh` | No tool: `eval` `UnityEditor.AssetDatabase.Refresh();` (add `UnityEditor.Compilation.CompilationPipeline.RequestScriptCompilation();` to force a recompile), then `unity_health_check` with `wait: compile_idle` |
| `find` | `scene_query` (`query`, `type`, `under`) |
| `delete-asset` | No tool and no text filter: `AssetDatabase.DeleteAsset` in an `eval` of its own, verified in a later call. Untested here; the MCP for Unity hang may apply |

- **Time limit.** Pass `timeout_ms` on an `eval` that may take more than a few seconds, or
  `run_as_job: true`: a 20 s body returned its result as a job. The editor is still frozen for the
  whole body, and every other call during it fails at once with `BUSY_MODAL` (retryable). A job is
  not a background task: §3 still applies to anything that must not freeze the editor.
- **Play mode.** `eval` is refused in play mode (`PLAY_MODE_ACTIVE`) unless the call passes
  `allow_play_mode: true`. Play-mode sampling, ClientSim moves and walk tests need it.
- **Wrapper.** `using System; System.Collections; System.Collections.Generic; System.IO; System.Linq;
  System.Reflection; System.Text; Newtonsoft.Json; Newtonsoft.Json.Linq; UnityEditor;
  UnityEditor.SceneManagement; UnityEngine; UnityEngine.SceneManagement;` and `Debug = UnityEngine.Debug`.
  Your own top-level `using` lines are hoisted. Compiler: Unity's bundled Roslyn, effective C# 10.
- **Write lease.** Every `eval` (read-only ones too) takes the editor's write lease for its server
  session, and the lease lasts until 120 s after that session's last call. Another session's `eval`
  is refused with `LEASE_HELD`; `find`, `console`, `get_editor_state` and the health check need no
  lease. So: call `session_lease` with `release` when a burst of editor work ends, before handing the
  editor to another agent and before any long wait. On `LEASE_HELD`, wait and retry; use `takeover`
  only when the orchestrator confirms the holder has finished or died. Agents running inside one
  host session probably share one server session and therefore one lease (not verified), so the
  lease does not replace §1.3.
- **Busy editor.** `BUSY_MODAL` names what blocks the main thread (a modal dialog's title and
  buttons, or "unresponsive for N ms"). Never answer a dialog with `native_dialog` without the user's
  word. During a domain reload calls fail with `TIMEOUT` or `BUSY_MODAL` for about 10 s, then the
  same connection works again: retry, don't reconnect.
- **Its screenshot tool.** Don't use `camera_capture` with `view: camera` or `focus_target`: it
  renders through a temporary camera and destroys it right after `Render()`, the crash pattern of §6
  (read from the source; the crash was not reproduced).
- **Not for agents without the user's go:** `vrc_upload` (the user uploads), `unity_editor` quit.
  Packages: `vpm_manage` wraps vrc-get and is allowed where the kit allows vrc-get.
- First run per project: the user approves a one-time consent dialog in the editor; nothing listens
  before that.

### Unity CLI (Unity 6000.0+)

Unity's own CLI (`unity eval`, `unity command`, `unity mcp`) drives a running editor only through
`com.unity.pipeline`, which needs Unity 6000.0 or later, so it cannot connect to 2022.3. When the
VRChat SDK moves to Unity 6, add its mapping here; nothing else in the kit names a bridge product.

## 1. Connect and pin the instance

1. `target` the editor (§0) on every call. A call routed to the wrong editor edits the wrong project
   silently.
2. First `eval` of every session (and after anyone may have switched project or scene):
   ```csharp
   return "dataPath=" + UnityEngine.Application.dataPath
        + " | scene=" + UnityEditor.SceneManagement.EditorSceneManager.GetActiveScene().path;
   ```
   `Library/LastSceneManagerSetup.txt` exists in every project and goes stale; it is not evidence of
   what is open, and projects can share scene names.
3. **One agent mutates the editor at a time.** Worktrees do not isolate it. Re-query objects before
   editing or deleting them; unfamiliar objects may be another session's live work. Re-verify what a
   long operation (bake, import) covered before acting on its result: it snapshots the scene at start.
4. **Timeout ≠ disconnected.** Usually the editor is busy (a heavy reimport can block the main thread
   ~5 min); check the window title and wait. Reconnecting or restarting mid-import causes damage.
5. Setup failures: new MCP servers show tools only in a fresh host session. Unity launched from a
   script needs `ALLUSERSPROFILE` and `PUBLIC` in its environment or UPM silently ignores new
   packages, and process start is not bridge readiness. Bridge-specific causes: §0.

## 2. Shape of an `eval` call

`eval` runs a C# method body on the main thread: the editor is frozen while it runs, and the bridge
gives up after a product-specific time (§0). Size every call for a 10 s window on every bridge.

- **Short and single-purpose.** Return one compact string report; avoid dumping hierarchies.
- **Every loop over scene geometry gets a time budget.** An unbounded O(n²) triangle loop hung an
  editor holding unsaved work. Budget, report what remains, call again:
  ```csharp
  var sw = System.Diagnostics.Stopwatch.StartNew();
  int done = 0;
  foreach (var mf in todo) {                 // todo: filtered to items without a "done" marker
      if (sw.ElapsedMilliseconds > 2000) break;
      Process(mf); mf.name += "__M";         // idempotent marker → resumable
      done++;
  }
  return "done=" + done + " remaining=" + (todo.Count - done);
  ```
- **A timeout on a mutation means "unknown", not "did not run".** A timed-out merge left both the
  combined mesh and its sources (3.74 M tris instead of 2.00 M). Query the resulting state before
  retrying; batch small (~6 heavy items); never re-run a non-idempotent step over a half-done state,
  regenerate instead.
- **Verify in a later call.** After `SaveAndReimport`/`ImportAsset`, a measurement or screenshot in
  the same call sees the old mesh; new assets may not load via `LoadAssetAtPath` until the next call;
  files written to disk need `AssetDatabase.ImportAsset(path, ForceUpdate | ForceSynchronousImport)`.
- **Measure across calls**, e.g. FPS from `Time.frameCount` / `Time.realtimeSinceStartup` deltas ~8 s
  apart; tris and draw calls from `UnityEditor.UnityStats` via reflection.
- **Delete assets with the `delete-asset` action (§0)**, in a call of its own.
- **Embedding C# in a Python/IPython cell:** never start a line with `ident = !expr`; IPython rewrites
  it as a shell capture even inside a string literal. Write `ident = (!expr);`. Passing C# through a
  shell: use `unity_mcp.py --args-file` to avoid quoting damage. A cell that blocks ~30 s on a recompile or
  reconnect can kill the kernel and every helper defined in it: keep helpers in a file and
  `exec(open(path).read())` at the top of each cell, and pass an explicit `timeout` to every bridge call.

### C# traps in the `eval` wrapper

The body is compiled inside a class with a fixed `using` set that differs per bridge (§0). The rules
below hold on every bridge; the fully qualified forms always compile.

| Trap | Rule |
|---|---|
| "Ambiguous reference between UnityEngine.Object and object" (also `Random`) | Write `UnityEngine.Object.FindObjectsOfType<T>()`, `UnityEngine.Random` |
| Type not found: `EditorSceneManager`, `LightProbeUsage`, kit tools | Qualify: `UnityEditor.SceneManagement.EditorSceneManager`, `UnityEngine.Rendering.*`, `AWDK.AgentTools.ZFightScan` / `.WorldAudit` |
| `System.Tuple` ambiguous (a second definition ships in an editor assembly) | Value tuples `(a, b)` or `KeyValuePair` |
| `Renderer` has no `receiveGI` / `scaleInLightmap` | Both are `MeshRenderer` members: `(r as MeshRenderer)`, or `SerializedObject` `m_ScaleInLightmap` (+ `PrefabUtility.RecordPrefabInstancePropertyModifications` on prefab instances) |
| "Cannot convert double to float" | `f` literals for float parameters; C# never narrows double implicitly, lambdas included |
| A one-line body with a `//` comment compiles to nonsense or masks the real error | Newlines between statements, or `/* */` comments |

## 3. Long jobs: Start / Status

Anything that cannot finish well inside one call (scans over every triangle, multi-shot captures,
bakes, play-mode sampling) runs time-sliced on `EditorApplication.update`:

- `X.Start(...)` returns `STARTED ...` at once; poll `X.Status()` in later calls until it returns the
  final report. **A timed-out call is re-polled, never re-started**: a second `Start()` supersedes
  the running job (possibly someone else's). Only the documented completion line counts as done;
  `STATE=idle` means a script reload dropped the job. Contracts per tool: `.omp/docs/unity-tools.md`.
- Your own long work: `AWDK.AgentTools.JobRunner.Start(kind, job => Body(job))`, where `Body` is an
  iterator that sets `job.Progress`, `yield return null`s every few milliseconds and sets
  `job.Result` at the end; poll with `JobRunner.Status(kind)`. Jobs live in memory only.
- Third-party long operations follow the same shape: trigger in one call, poll a flag across separate
  calls, then re-verify scene state. Bakery: open the `ftRenderLightmap` window instance,
  `LoadRenderSettings` then `RenderButton` (details: `.omp/skills/bakery-light-baking/SKILL.md`).
- **Jobs that block the editor for minutes** (a Bakery `RenderButton`, `BuildPipeline.BuildAssetBundles` ~55 s, a
  big crunch reimport): invoked directly they hold the bridge call until it times out, with "started or not" unknown.
  Check the job isn't already running (Bakery: `bakeInProgress == false`), queue **exactly one**
  `EditorApplication.delayCall += () => ...;` from a short call and return; poll the job's own signal from later
  calls (Bakery: the active scene becomes `Assets/Bakery/_tempScene.unity`, then `bakeInProgress`; a bundle: its
  result file). `bakeInProgress` can read false for ~100 s after queueing: never queue a second launch on that. A
  `delayCall` waits for an editor tick, so an unfocused or busy editor can delay it for minutes; check the window
  before re-queuing, and clear a stale queue with `EditorApplication.delayCall = null`.

## 4. Dirty-marking, saving and recovery

- **Scripted reparent/rename does not dirty the scene**, and `SaveScene`/`SaveOpenScenes` then skip
  it while returning `true`. Always `EditorSceneManager.MarkSceneDirty(scene)` then `SaveScene(scene)`,
  and verify on disk (file `LastWriteTime`, grep for a renamed `m_Name:`).
- **Free undo while not dirty:** if `scene.isDirty` is still `false` after scripted damage,
  `EditorSceneManager.OpenScene(path, OpenSceneMode.Single)` restores the file version without a
  prompt. Do risky mesh work before the first `MarkSceneDirty`.
- **Save before** editing an Editor script, a screenshot pass or any risky bulk edit. A recompile can
  land the editor on an empty untitled scene (`name == ""`, `rootCount == 0`) where every query
  returns a plausible lie (0 lights, 0 lightmaps); reopen the scene and assert `scene.name` and
  `rootCount` before measuring. `LightmapSettings.lightmaps` can read 0 briefly right after
  `OpenScene`; re-query.
- **Save-before-diagnose is the hazard after asset churn.** `DeleteAsset` + `CreateAsset` at the same
  path nulls every live reference (45 `MeshFilter`s in one case). If the `.meta` is unchanged and the
  scene unsaved, reopening the scene recovers them. Prevent it by mutating meshes in place
  (`LoadAssetAtPath`, `m.Clear()`, refill every channel, `SetDirty`, `SaveAssets`), and after any
  asset rebuild count `sharedMesh == null` in the scene.
- **Snapshot/restore passes record every field they write back**: `SetColor(new Color(r,g,b))` forces
  alpha 1, and defaults can rewrite `m_LightmapFlags`. For tracked files prefer
  `git checkout <commit> -- <files>`, and check `git diff` (alpha changes are invisible in renders).
- Exit play mode before relying on edits; play-mode edits revert.
- **Moving or renaming a shader:** `git mv` the `.shader` together with its `.meta` (the GUID is what materials
  reference), then edit `Shader "A/B"`; every material stays bound. Verify `material.shader.name` and
  `Shader.Find("A/B").isSupported` in a later call.

## 5. Compile-error checks

After **every** script change (yours or written to disk by anyone): `refresh` without waiting in the
same call (the editor auto-refreshes only on focus), then poll
`EditorApplication.isCompiling` / `isUpdating` from short `eval` calls until both stay false, then
`console`, and resolve every `error CS` before anything else. Same shape for
`AssetDatabase.ImportAsset(path, ForceUpdate)`: import in one call, check the result in a later one.

- Play mode **silently refuses** to start with compile errors: the request reports success, then the
  editor drops back to edit mode. Compile errors block every other agent on the editor too.
- Read the messages, not just a type filter: MCP for Unity's `read_console` has mislabeled ordinary
  logs as exceptions in some versions. An `ObjectDisposedException` from
  `UnityEditor.Search.PropertyDatabase.MergeStoresToFile` is harmless editor noise.
- A compile interrupted by a disconnect or reload (§0 lists each bridge's signal) means: treat
  UdonSharp programs as stale (the VM can run the old program while exposing new variables) and
  force `UdonSharpCompilerV1.CompileSync(new UdonSharpCompileOptions())`. `CompileSync()` returns
  normally even with errors: clear the console, recompile, re-read. Prove U# behaviour changes in
  play mode; reading a value back proves serialization, not execution.

## 6. Capture cameras and screenshots

- **Never destroy a camera after `Render()`.** Edit-mode `Render()` sets `Camera.current`; the next
  GUI repaint dereferences the freed camera and the editor segfaults a few calls later. Reuse one
  persistent `__CapCam__` (`WorldCapture` does this). Inherited code that already destroys a temp
  camera: `Camera.SetupCurrent(null)`, `RenderTexture.active = null`, `cam.targetTexture = null`
  before the destroy, then move it to the persistent camera; a `delayCall`-deferred destroy is no fix (it waits for
  an editor tick that can come minutes later). Save the scene before a screenshot pass.
- **Never render through `PreviewRenderUtility` (or any other preview scene) from an agent call.** A preview
  scene has no `LightmapSettings`. The first render worked; the second froze the editor on a native
  "Fatal Error! GetManagerFromContext: pointer to object of manager 'LightmapSettings' is NULL" modal,
  whose only button is Quit, and that lost every unsaved scene change. For isolated test renders,
  build the test objects far off in the open scene, render them with the persistent `__CapCam__` and
  delete them afterwards. Save the scene first.
- **Sweep `__*__` objects and assert zero realtime/mixed lights** before every save, commit, bake or
  build; review tools may leave a realtime `__CapLight__`, and the SDK saves the open scene on build.
  Run both checks; either can miss on its own.
- Captures go through `AWDK.AgentTools.WorldCapture` from `eval`. The bridges' own screenshot
  tools use temporary cameras with their own framing rules or the destroy-after-render pattern (§0).
- Distant objects missing in the Scene view: raise `SceneView.lastActiveSceneView.cameraSettings.farClip`
  (it can sit at 100 m), not layers. Capture cameras have their own clip planes.
- Particle systems do not render in edit-mode captures; do not report them missing.

## 7. Locale-safe floats

The editor inherits the OS culture. Under a comma-decimal locale `ToString()` prints `1,15`, and
parsing it back yields 115 **even with `InvariantCulture`** (`,` is read as a group separator; 13
lights were set to 115 instead of 1.15), while the current culture reads `172.5` as 1725.

- Target values are float literals in code (`1.15f`, `new Vector3(0f, 2.4f, 174.5f)`), never copied
  from a previous tool result's text, where commas may be decimal separators.
- Never round-trip a number through its own string; key histograms on `Mathf.RoundToInt(v * 100)`.
- Format reports with `CultureInfo.InvariantCulture`. If you must parse:
  `float.Parse(s, NumberStyles.Float & ~NumberStyles.AllowThousands, CultureInfo.InvariantCulture)`.
- Gate every bulk write by asserting the resulting range.

## 8. Scene-query and edit traps

| Trap | Rule |
|---|---|
| `GameObject.Find` / `transform.Find` skip inactive objects, so disable-then-restore silently no-ops | Cache the reference at disable time; find inactive objects by walking `scene.GetRootGameObjects()`; print `found = N (must be >= 1)` |
| `DestroyImmediate` inside `foreach (Transform c in parent)` skips every other child | Collect first, destroy after; assert against a fresh scene query, not your loop counter |
| Cleanup queues keyed by bare names (`Placeholder`, `Text`, `Content`, `Label`) delete live UI children | Record full hierarchy paths; check incoming references before deleting |
| A generator that destroys and rebuilds its root erases hand placement under it | Hand dressing gets its own root |
| `Renderer.bounds` is world-axis-aligned: a 45°-yawed prop measures 1.41× too wide | Measure size from `sharedMesh.bounds.size × lossyScale`; use renderer bounds only as a pre-filter |
| Reparenting a child out of a prefab instance silently fails; FBX-embedded material edits don't persist; importer `AddRemap` doesn't update existing instances | `PrefabUtility.UnpackPrefabInstance` first; use material assets; fix importer and instance renderers |
| Setting an instance's `localScale` to the prefab's value records no override, so regenerating the prefab resets it | Put size corrections in the importer/prefab source |
| Scripted UdonSharp add: `UdonSharpEditorUtility.AddUdonSharpComponent` doesn't exist, `ArgumentNullException: key`, wrong `SyncMethod` | Create and compile the program asset, add in a later call via `UdonSharpEditor.UdonSharpComponentExtensions.AddUdonSharpComponent(go, type)`, set `ub.SyncMethod` from the asset's sync mode; with several U# behaviours match `programSource.name` |
| Play-mode per-renderer triangle counts read the static-batched combined mesh (~30× inflated) | Count tris in edit mode |

When an API name is uncertain, reflect over the loaded assemblies from `eval` (or use the bridge's
reflection tool where it has one) instead of guessing, and remove half-built components before retrying.
