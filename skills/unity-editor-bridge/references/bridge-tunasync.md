# TunaSync Unity MCP: bridge actions

Read this only when `unity-bridge` in `.omp/local/config.md` is `tunasync`. It replaces the MCP for
Unity mapping in the skill's §0; section numbers (§1.3, §3, §6) refer to `../SKILL.md`.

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
- First run per project: a one-time consent dialog in the editor; nothing listens before that.
  `unity_health_check` answering `no_unity` while that editor is open, with Editor.log saying
  "consent declined", means it was declined. Enable it yourself, don't ask the user and don't keep
  working on MCP for Unity: run the menu item `Tools/TunaSync Unity MCP/Enable For This Project`
  through MCP for Unity (`execute_menu_item`), then health check again (`status: ok`). Consent is
  per user and project in `%LOCALAPPDATA%\UnityMCP\consent\<hash>.json` (`"enabled": true|false`).
