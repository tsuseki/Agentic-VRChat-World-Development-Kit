# Troubleshooting

Tell the agent what you see, in your own words, with a screenshot if you have one. It checks the
kit's notes before guessing.

```mermaid
flowchart TB
    Q{"Where does it stop?"}
    Q -- "Unity will not open,<br>or sits loading" --> U["Unity and the launcher"]
    Q -- "The agent cannot<br>reach Unity" --> B["The editor bridge"]
    Q -- "Red errors in<br>the Unity console" --> C["Compile errors"]
    Q -- "No images<br>or models" --> T["Generation tools"]
    Q -- "A bake will<br>not start" --> L["Lighting bakes"]
    Q -- "The agent itself<br>stops or errors" --> A["The agent program"]
    Q -- "The world behaves<br>unlike you expect" --> W["The world itself"]
```

## Unity and the launcher

| What you see | Cause | What to do |
|---|---|---|
| First launch sits on "loading" forever | A licence window is waiting behind it | Sign in to Unity Hub and activate a free personal licence first |
| The agent reports `Daemon start request timed out` | The launcher did not start Unity for it | Press **OPEN UNITY** in ALCOM or the Creator Companion yourself. A launcher failure does not mean Unity is broken |
| In a new project the import finishes, but the agent still cannot connect | A window *Scene(s) Have Been Modified* is waiting for an answer | If it names only `Untitled`, press *Don't Save*. The bridge starts after that |
| Unity offers an upgrade | VRChat supports only 2022.3.22f1 | Never accept it |
| Newly added packages are silently ignored | Unity was started from a script with an incomplete environment | Tell the agent. The launch recipe is in `.omp/docs/troubleshooting.md` |
| Materials are magenta | The asset was made for URP or HDRP | The kit uses the Built-in Render Pipeline only. Tell the agent which asset it is |

## The editor bridge

The editor bridge is the agent's connection to the open Unity editor.

### Either bridge

| What you see | Cause | What to do |
|---|---|---|
| The agent has no Unity tools after setup | New connections load only at startup | Restart the agent program |
| A call times out | Usually Unity is busy. A heavy import can block it for about 5 minutes, a script reload for about 10 seconds | Look at the Unity window and wait. Do not restart Unity in the middle of an import |
| `install-unity-bridge.py` refuses to run | The project is open | Close Unity, then run it again. For TunaSync, `--open-ok` allows an open editor |
| Bridge and server disagree, calls are refused | Package and server are on different versions | Ask the agent to update both together |
| Unity stops reacting when you click another window | An unfocused editor idles | Set Unity *Preferences > General > Interaction Mode* to No Throttling |

### MCP for Unity

| What you see | Cause | What to do |
|---|---|---|
| Nothing connects | The Unity side is not running a session | The MCP for Unity window in Unity must show "Session Active" |
| The server will not start | It was started with `uvx --offline` before the package was downloaded | Let the agent start it once without `--offline` |
| Scripts the agent sends fail on modern C# | Roslyn is not installed, so an old compiler is used | *Window > MCP for Unity*, install Roslyn. Once per project |
| World build fails after installing Roslyn | Its DLL files are set to "Any Platform" | Ask the agent to mark each DLL in `Assets/Plugins/Roslyn/` as Editor only |

### TunaSync Unity MCP

| What you see | Cause | What to do |
|---|---|---|
| Nothing listens while the editor is open | The project has no consent record, or a recorded decline | Ask the agent to enable it. It writes the project's consent record or runs the menu item *Tools > TunaSync Unity MCP > Enable For This Project*. If Unity shows a consent dialog, approve it |
| The agent reports `BUSY_MODAL` | A dialog in Unity is waiting for an answer, or Unity is busy | Answer the dialog, or tell the agent which button to press. It does not answer dialogs without your word |
| The agent reports `LEASE_HELD` | Another agent session used this editor less than 120 seconds ago | Wait. If that session has ended, tell the agent so it can take the editor over |
| You cannot tell what is wrong | | Run `npx -y tunasync-unity-mcp doctor` |
| The server will not start on Windows | The host cannot start `.cmd` files | Use `cmd /c npx -y tunasync-unity-mcp` as the server command |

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
| exit 2 | a mistake in the call or in `.omp/local/tools.json` | The agent fixes the call or the config |
| exit 3 | a hand-off | The agent uses one of its own tools, or asks you to make the file by hand |
| exit 4 | the backend spends money | The agent asks you to approve this one generation |

A Tripo or Meshy task that timed out is not lost. Its task id was printed when it was submitted,
and the agent downloads the result with `--resume` instead of paying again.

No image tool at all is fine. The kit then uses collages of reference pictures and free texture
sites, and the style is less consistent.

## Lighting bakes

| What you see | Cause | What to do |
|---|---|---|
| The agent will not start a bake and reports the GPU busy | One bake runs on the machine at a time. The gate also reads busy while VRChat is running, at 60 % GPU load or more, or with half the graphics memory in use | Close VRChat or the other GPU job, or let the agent retry later |
| A test bake is cancelled after 10 minutes | Test bakes use the QUICK preset and may not run longer | Nothing. The agent shrinks the scope and bakes again. Only the final bake you ask for may be slow |
| Shiny surfaces show an old reflection after a bake | A lightmap bake invalidates the reflection probes | Ask the agent to bake the reflection probes again. The kit's rule is to bake them after every lighting bake |

## The agent program

| What you see | Cause | What to do |
|---|---|---|
| The agent stops and names a usage limit | Your plan's usage is used up for now | Wait for the reset. Work area by area on small plans |
| `HTTP 413 request_too_large` | A screenshot was too big in bytes. Shortening the chat does not help | Ask the agent to send smaller images, for example as JPEG |
| The agent does not know the kit | The host was not connected to it, or oh-my-pi was started outside the workspace folder | Run the `install.py` command from [Install](install.md#3-connect-the-kit-to-your-agent) again, then restart. Start oh-my-pi in the workspace folder |
| Pictures from an earlier review round are gone | Review captures are throwaway. On every project commit only the latest round of each review keeps its images | Nothing. Reports, your picks, the lock images and pictures made for you are kept |

## The world itself

| What you see | Cause | What to do |
|---|---|---|
| The agent calls something finished that looks wrong | | Say so with a screenshot. It becomes a tracked finding. See [Talking to the agent](talking-to-the-agent.md#findings) |
| You cannot sit on chairs or sofas | The kit adds a seat only when you ask for one | Ask for seats on the furniture you name |
| You walk through chairs, stools and small tables | Hard rule 2 gives small furniture no collider. Big tables, counters, cabinets and walls are solid | Nothing |
| You cannot jump | The world lacks the jump script, `PlayerMovementSettings`. VRChat's own default is no jumping | Tell the agent. The kit's world audit reports it as `NO_JUMPING` |
| A mirror shows players or rooms that distance should hide | Mirrors ignore the far clip when seen at an angle | Ask the agent to install the kit's `.omp/templates/mirror-far-clip/` and to test the mirror tilted |

## Where the full notes are

The kit holds several hundred single-lesson notes in `.omp/knowledge/notes/`, indexed in
`.omp/knowledge/INDEX.md`. Odd world behaviour is collected in
`.omp/skills/vrchat-world-gotchas/SKILL.md`. Launcher recipes and the fix for oversized screenshots
are in `.omp/docs/troubleshooting.md`. The agent reads these for you.
