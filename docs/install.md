# Install: for the agent that was given this repository's link

The user wants this kit installed and their machine made ready to build VRChat worlds. Do every
step yourself; ask the user only for sign-ins, purchases, dialogs they must click and choices
between services. Explain each step in plain words when they say they are new.

1. **Find the workspace.** It is the folder that holds (or will hold) the user's Unity projects:
   the folder you were started in, unless the user names another. Never put the kit inside a Unity
   project.
2. **Put the kit there as `.omp`.** Install Git first when it is missing.
   `git clone https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit.git <workspace>/.omp`
   **`.omp` is only a folder name; the user does not need oh-my-pi (omp).** Step 4 wires the kit
   into whichever agent program they use. Don't rename the folder and don't offer to: every
   `.omp/...` path in the kit resolves from the workspace. If
   `.omp` already holds the kit, `git -C .omp pull` instead.
3. **Make the personal layer.** Copy `.omp/local.example/` to `.omp/local/` unless it exists. It is
   git-ignored; everything about this user and machine goes there.
4. **Wire the kit into your own harness**, from the workspace folder (needs Python 3.10+):

   | You are running in | Run | Result to verify |
   |---|---|---|
   | Claude Code (terminal, VS Code extension, desktop app, or inside Orca) | `python .omp/scripts/install.py --host claude` | `.claude/skills/<name>/SKILL.md` for every folder in `.omp/skills/`, every `.omp/agents/*.md` in `.claude/agents/`, and `@.omp/AGENTS.md` in `CLAUDE.md` |
   | Codex, Gemini CLI, or another host that reads `AGENTS.md` and `.agents/skills/` | `python .omp/scripts/install.py --host agents` | `.agents/skills/<name>/SKILL.md` for every skill, and the pointer line in the workspace `AGENTS.md` |
   | oh-my-pi | nothing | it reads `.omp/AGENTS.md`, `.omp/skills/` and `.omp/agents/` directly when started in the workspace |
   | Cursor | write `.cursor/rules/vrchat-world.mdc`, always applied: read `.omp/AGENTS.md` and load skills from `.omp/skills/` by its routing table | the rule is listed as always applied |
   | anything else | make the host read `.omp/AGENTS.md` at session start and find `.omp/skills/*/SKILL.md` | [docs/hosts.md](hosts.md) |

   `--dry-run` shows what `install.py` would do; `--copy` copies skills when linking fails. Hosts
   with no subagent registry (the `agents` row, Cursor) run each `.omp/agents/<name>.md` as its own
   session, builder and reviewer kept separate. Details per host: [docs/hosts.md](hosts.md).
5. **Read `.omp/AGENTS.md`** (and `.omp/local/AGENTS.local.md`). It is the kit's entry point and
   applies from now on.
6. **Set up the machine** by following [docs/bootstrap.md](bootstrap.md): Unity Hub and Unity
   2022.3.22f1, ALCOM or VCC, Blender, the editor bridge and its MCP server in your harness, the
   kit's Unity package, a lightmapper, and the generation tools the user has
   ([docs/tools.md](tools.md): ask which image, image-to-3D and baking services they own,
   paid first, free fallbacks). Run its verification.
7. **Tell the user to restart the agent program**, since skills, subagents and MCP servers load at
   startup. After the restart, confirm the kit's skills and agents are listed before starting work.
8. On "make me a world", load `.omp/skills/world-pipeline/SKILL.md` and act as the orchestrator.

After a later `git -C .omp pull`, run step 4 again.
