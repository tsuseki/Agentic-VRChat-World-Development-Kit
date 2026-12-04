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
- Consent: the plugin listens only after a per-project consent record,
  `%LOCALAPPDATA%\UnityMCP\consent\<fnv1a32 of the lower-case, forward-slash project path, hex8>.json`
  = `{"schemaVersion":1,"enabled":true,"decidedAt":"<UTC ISO>"}`. A recorded `false` wins over
  everything else. No record + user env var `UNITY_MCP_AUTOCONSENT=1` = auto-enabled; no record
  without it = a dialog in the editor. Agents never leave this to the user: set the env var on setup
  and write `enabled: true` for every project that has the package (also after creating one). If
  `unity_health_check` says `no_unity` while that editor is open and Editor.log says "consent
  declined", fix it in place: menu `Tools/TunaSync Unity MCP/Enable For This Project` through MCP
  for Unity (`execute_menu_item`), or write the record and reopen. Never fall back to MCP for Unity
  instead.
