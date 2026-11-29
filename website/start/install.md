# Install

You do this once per machine. Most steps are done by the agent; you sign in, click and approve.

```mermaid
flowchart TB
    A["1. Put the kit in your workspace<br>as the folder .omp"] --> B["2. Make your personal layer<br>copy local.example to local"]
    B --> C["3. Connect the kit to your agent<br>install.py, or nothing for omp"]
    C --> D["4. Hand the machine setup to the agent<br>docs/bootstrap.md"]
    D --> E["Unity, project launcher, Blender"]
    D --> F["Editor bridge<br>the agent's connection to Unity"]
    D --> G["Generation tools<br>paid first, free as fallback"]
    E --> H["5. Verify, then restart the agent"]
    F --> H
    G --> H
```

No agent program yet? Start at [I've never used AI before](never-used-ai.md).

## 1. Put the kit in your workspace

The **workspace** is the folder that holds your Unity projects. The kit lives inside it as a
folder named `.omp`. Every `.omp/...` path in the kit starts from the workspace.

```
git clone https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit.git .omp
```

Run it inside the workspace folder. Without Git, download the ZIP from the kit's GitHub page and
unpack it as `.omp`. Or let your agent do it: start it in the workspace folder and give it the
repository link, as on [I've never used AI before](never-used-ai.md).

## 2. Make your personal layer

Copy the folder `.omp/local.example/` to `.omp/local/`. Everything about you and your machine
goes there. Git ignores `local/`, so it never reaches the public repository.

| File in `local/` | Holds |
|---|---|
| `config.md` | paths, hardware, asset library, lightmapper, which editor bridge |
| `tools.json` | which services run behind the generation tools |
| `AGENTS.local.md` | your projects, priorities and preferences. It overrides kit defaults |
| `banned-terms.txt` | words a commit to the kit must never contain |
| `benchmarks/<hostname>.json` | your machine's performance bands |
| `skills/`, `notes/` | personal skills and notes |

You do not have to fill these by hand. The agent fills them with you in step 4.

## 3. Connect the kit to your agent

An **agent host** is the program the agent runs in. Each host must read `.omp/AGENTS.md` at the
start, find the kit's skills, and register the kit's agents as subagents where it can.

| Host | What you run | Notes |
|---|---|---|
| oh-my-pi | nothing | It reads `.omp/AGENTS.md`, `.omp/skills/` and `.omp/agents/` directly |
| Claude Code | `python .omp/scripts/install.py --host claude` | Links skills, copies agents, adds `@.omp/AGENTS.md` to `CLAUDE.md` |
| Codex, Gemini CLI and other `AGENTS.md` hosts | `python .omp/scripts/install.py --host agents` | Links skills into `.agents/skills/`. No subagent list: each agent file runs as its own session |
| Cursor | an always-applied project rule, `.cursor/rules/vrchat-world.mdc` | The rule says to read `.omp/AGENTS.md`. Reviewers run as separate chats |
| A host without MCP support | `.omp/scripts/unity_mcp.py` | A small client the agent calls from a shell |

Run `install.py` from the workspace folder. Run it again after a kit update that adds skills or
changes agents. `--dry-run` shows what it would do.

## 4. Hand the machine setup to the agent

Open the workspace folder in your agent and say:

```text
Read .omp/AGENTS.md, run `python .omp/scripts/install.py --host claude`, then set up this
machine by following .omp/docs/bootstrap.md. I'm new to this, explain each step before you do it.
```

On oh-my-pi leave out the `install.py` part. The agent then works through `docs/bootstrap.md`.
It asks you only for licence sign-ins, purchases and paths to your own assets.

### What it installs

| Thing | Notes |
|---|---|
| Git and git-lfs | Unity fetches one package through Git |
| Unity Hub and **Unity 2022.3.22f1** | The version VRChat supports. Never upgrade it. Sign in and activate a free personal licence first |
| ALCOM or VRChat Creator Companion, plus the `vrc-get` command | They create the world project and manage its packages |
| Python 3.10 or newer, and `uv` | The kit's scripts, and the bridge server |
| Blender 4.2 or newer | Custom props. The kit runs it without a window |
| A lightmapper | Bakery if you own it (paid), else GLIM (free), else Unity's Progressive GPU |

It then creates a world project from the *Unity 2022 World* template and gives it a local Git
backup.

### The editor bridge

The **editor bridge** is the agent's connection to the open Unity editor. The agent changes the
scene through it, never by editing scene files on disk. Pick one of two. Both are free.

| Bridge | Name in `local/config.md` | Needs | What you do by hand |
|---|---|---|---|
| MCP for Unity | `mcp-for-unity` | `uv` | In Unity: *Window > MCP for Unity > Configure*. Install Roslyn from the same window, once per project |
| TunaSync Unity MCP | `tunasync` | Node 20.19 or newer | Approve a one-time consent dialog in Unity |

The Unity side is installed with the project **closed**:

```
python .omp/scripts/install-unity-bridge.py <project>
```

The agent side is a small server program your host starts:

```
uvx --from mcpforunityserver==10.0.0 mcp-for-unity --transport stdio
```

```
npx -y tunasync-unity-mcp
```

In Claude Code the agent registers it with `claude mcp add unity-bridge -- <the bridge server command>`.
The server and the Unity package must be the same version. The pinned version is in
`docs/hosts.md`; do not update the bridge from Unity's Package Manager.

`npx -y tunasync-unity-mcp doctor` checks the TunaSync setup without an agent session.

### The kit's Unity tools

The agent adds one line to the project's `Packages/manifest.json`. It points at the package inside
the kit, `com.awdk.agenttools`: the checks, captures and performance sampling the agents use.

```json
"com.awdk.agenttools": "file:<workspace>/.omp/unity-package/com.awdk.agenttools"
```

### The generation tools

The kit never names a product. It calls four fixed tool names, and you choose what runs behind
each one in `local/tools.json`.

| Tool name | Does | Paid, better | Free fallback |
|---|---|---|---|
| `image-gen` | text to image: concept art, textures | OpenAI GPT Image, Google Gemini, fal.ai or OpenRouter through MCP for Unity | ComfyUI with Qwen-Image-2512 |
| `image-edit` | text plus reference images to image | OpenAI GPT Image, Google Gemini | ComfyUI with Qwen-Image-Edit-2511 |
| `image-to-3d` | picture to 3D model | Tripo, Meshy, a web studio by hand | TRELLIS.2 on your own graphics card |
| `blender` | runs a script in Blender | none | Blender 4.2 or newer |

- The agent asks which of these you have or will pay for, one question per tool.
- Each tool takes a list. The first backend that works is used, so work continues when a key runs out.
- Keys go in environment variables: `OPENAI_API_KEY`, `GEMINI_API_KEY`, `TRIPO_API_KEY`,
  `MESHY_API_KEY`. Never paste a key into the chat.
- `confirm_spend: true` on a backend makes the agent ask you before each paid generation.
- A tool with no backend still works out: style rounds show reference collages, and props come
  from asset libraries or Blender.

The agent checks the result with:

```
python .omp/scripts/tool.py check
```

Full reference: [Generation tools](../tools/generation.md).

??? note "Images for free: which local model fits your graphics card"

    Install ComfyUI Desktop from <https://www.comfy.org/download>. Pick a model by your graphics
    card's memory (VRAM). The agent can check it for you.

    | VRAM | Model | Notes |
    |---|---|---|
    | under 8 GB, or no NVIDIA card | none | go without generated images |
    | 8 to 12 GB | FLUX.2 [klein] 4B | fast. Check the licence on its model page |
    | 12 to 16 GB | Qwen-Image-Edit-2511, GGUF Q4 build | Apache-2.0 |
    | 24 GB | Qwen-Image-2512 and Qwen-Image-Edit-2511, FP8 | best local quality, Apache-2.0 |

    Avoid Qwen-Image 2.1: its licence allows non-commercial research use only.

## 5. Verify, then restart

The setup is done when all of these hold. The agent runs them and shows you the results.

- The Unity console has zero `error CS` lines. A connected bridge over compile errors is not working.
- Unity reports version `2022.3.22f1` through the bridge.
- The kit's world audit returns a report, so the tools package compiled.
- The chosen lightmapper shows up in Unity.
- `python .omp/scripts/tool.py check` passes.

Then **restart your agent program**. New connections load at startup.

Now say: "Make me a VRChat world." Continue at [Your first world](first-world.md).

## Keeping it up to date

| What | How |
|---|---|
| Unity | Stays on 2022.3.22f1. Never accept a Unity upgrade |
| VRChat SDK and other packages | Update in ALCOM, *Manage Project*, between work sessions. Ask the agent to commit a backup first and to check the console after |
| The editor bridge | Package and server stay on matching versions. Ask the agent to update both together |
| ALCOM itself | Update whenever it offers to |
| The kit | `git -C .omp pull`, then run `install.py` again and restart the agent |
