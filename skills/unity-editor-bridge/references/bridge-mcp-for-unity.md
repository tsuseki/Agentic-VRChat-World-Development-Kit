# MCP for Unity (CoplayDev unity-mcp): bridge actions

Read this only when `unity-bridge` in `.omp/local/config.md` is `mcp-for-unity` or unset. Section
numbers (§1.3, §5) refer to `../SKILL.md`; "bootstrap §3" is `.omp/docs/bootstrap.md`.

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
