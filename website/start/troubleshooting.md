# Troubleshooting

First rule: tell the agent what you see, in your own words, with a screenshot if you have one.
It checks the kit's notes before guessing.

```mermaid
flowchart TB
    Q{"Where does it stop?"}
    Q -- "Unity will not open,<br>or sits loading" --> U["Unity and the launcher"]
    Q -- "The agent cannot<br>reach Unity" --> B["The editor bridge"]
    Q -- "Red errors in<br>the Unity console" --> C["Compile errors"]
    Q -- "No images<br>or models" --> T["Generation tools"]
    Q -- "The agent itself<br>stops or errors" --> A["The agent program"]
```

## Unity and the launcher

| What you see | Cause | What to do |
|---|---|---|
| First launch sits on "loading" forever | A licence window is waiting behind it | Sign in to Unity Hub and activate a free personal licence first |
| The agent reports `Daemon start request timed out` | The launcher did not start Unity for it | Press **OPEN UNITY** in ALCOM or the Creator Companion yourself. A launcher failure does not mean Unity is broken |
| New project: import finishes, but the agent still cannot connect | A window *Scene(s) Have Been Modified* is waiting for an answer | If it names only `Untitled`, press *Don't Save*. The bridge starts after that |
| Unity offers an upgrade | VRChat supports only 2022.3.22f1 | Never accept it |
| Newly added packages are silently ignored | Unity was started from a script with an incomplete environment | Tell the agent. The launch recipe is in `docs/troubleshooting.md` |
| Materials are magenta | The asset was made for URP or HDRP | The kit uses the Built-in Render Pipeline only. Tell the agent which asset it is |

## The editor bridge

The editor bridge is the agent's connection to the open Unity editor.

| What you see | Cause | What to do |
|---|---|---|
| The agent has no Unity tools after setup | New connections load only at startup | Restart the agent program |
| A call times out | Usually Unity is busy. A heavy import can block it for about 5 minutes | Look at the Unity window and wait. Do not restart Unity in the middle of an import |
| `install-unity-bridge.py` refuses to run | The project is open | Close Unity, then run it again |
| MCP for Unity: nothing connects | The Unity side is not running a session | The MCP for Unity window in Unity must show "Session Active" |
| MCP for Unity: the server will not start | It was started with `uvx --offline` before the package was downloaded | Let the agent start it once without `--offline` |
| MCP for Unity: scripts the agent sends fail on modern C# | Roslyn is not installed, so an old compiler is used | *Window > MCP for Unity*, install Roslyn. Once per project |
| World build fails after installing Roslyn | Its DLL files are set to "Any Platform" | Ask the agent to mark each DLL in `Assets/Plugins/Roslyn/` as Editor only |
| TunaSync: nothing listens | The one-time consent dialog was not approved | Open the project and approve it |
| TunaSync: unsure what is wrong | | Run `npx -y tunasync-unity-mcp doctor` |
| TunaSync: the server will not start on Windows | The host cannot start `.cmd` files | Use `cmd /c npx -y tunasync-unity-mcp` as the server command |
| Bridge and server disagree, calls are refused | Package and server are on different versions | Ask the agent to update both together |
| Unity stops reacting when you click another window | An unfocused editor idles | Unity *Preferences > General > Interaction Mode*: No Throttling |

## Compile errors

A red `error CS` line in the Unity console blocks play mode and every agent on that editor.

| What you see | Cause | What to do |
|---|---|---|
| The bridge is connected but nothing works | The project has compile errors | Ask the agent to read the console and fix every `error CS` first |
| `error CS` about missing Bakery or Post Processing types after you removed one of them | A stale define symbol, `BAKERY_INCLUDED` or `UNITY_POST_PROCESSING_STACK_V2`, stayed behind | Remove it in *Player > Other Settings > Scripting Define Symbols*. Do not reinstall the package |
| `vrc-get install` prints `error reading directory … (os error 3)` | Harmless on success | Ignore it |
| `vrc-get update` prints `e: fetching remote repo` | A third-party package listing is unreachable | Harmless |

## Generation tools

Ask the agent to run this. Every configured row must say `ok`, `key present` or name a hand-off.

```
python .omp/scripts/tool.py check
```

| The tool ends with | Means | What happens next |
|---|---|---|
| exit 1 | every backend failed | The agent reports why. It must not silently switch tools |
| exit 2 | a mistake in the call or in `local/tools.json` | The agent fixes the call or the config |
| exit 3 | a hand-off | The agent uses one of its own tools, or asks you to make the file by hand |
| exit 4 | the backend spends money | The agent asks you to approve this one generation |

No image tool at all is fine. The kit then uses collages of reference pictures and free texture
sites, and the style is less consistent.

## The agent program

| What you see | Cause | What to do |
|---|---|---|
| The agent stops and names a usage limit | Your plan's usage is used up for now | Wait for the reset. Work area by area on small plans |
| `HTTP 413 request_too_large` | A screenshot was too big in bytes. Shortening the chat does not help | Ask the agent to send smaller images, for example as JPEG |
| The agent does not know the kit | The host was not connected to it | Run the `install.py` command from [Install](install.md#3-connect-the-kit-to-your-agent) again, then restart |
| The agent calls something finished that looks wrong | | Say so with a screenshot. It becomes a tracked finding. See [Talking to the agent](talking-to-the-agent.md#findings) |

## Where the full notes are

The kit holds several hundred single-lesson notes in `knowledge/notes/`, indexed in
`knowledge/INDEX.md`. Odd world behaviour is collected in `skills/vrchat-world-gotchas/SKILL.md`.
Launcher and harness recipes are in `docs/troubleshooting.md`. The agent reads these for you.
