# Agentic VRChat World Development Kit (AWDK)

A kit that lets a coding agent build a polished **VRChat world** in Unity from a conversation:
a staged pipeline with visual review gates, specialised subagents, skills, a Unity Editor tools
package and several hundred single-lesson notes learned on real worlds. Everything is plain Markdown
with YAML front matter, so any agent host can use it: Claude Code, Codex, Gemini CLI, Cursor,
oh-my-pi and others.

Stack: Unity 2022.3.22f1, VRChat Worlds SDK (VCC / ALCOM / vrc-get), UdonSharp, Built-in Render
Pipeline, PC first (optional Android/iOS port). Optional: Bakery, Blender. The agent drives the open
Editor through an editor bridge: [MCP for Unity](https://github.com/CoplayDev/unity-mcp) or
[TunaSync Unity MCP](https://github.com/TunaSync-Studio/UnityMCP-VCC).

**Documentation:** <https://docs.tsuseki.si/> (illustrated pipeline guide, getting started, agents,
tools, rules, worlds built with the kit). Its source is `website/`, built with MkDocs Material
(`pip install -r website/requirements.txt`, then `python -m mkdocs build --strict`).

## Pipeline

![AWDK pipeline: four phases (Concept, Blueprint, Build, Finish) and the six review gates](docs/images/pipeline.png)

You decide the concept and style up front and the final upload; agents build the rest. Nothing
counts as done until its reviewer agent returns SHIP IT, and performance is held to measured
budgets. Details: [skills/world-pipeline/SKILL.md](skills/world-pipeline/SKILL.md).

| Gate | Reviewer | Judges |
|---|---|---|
| Structure | `layout-reviewer` | shell layouts, zoning plans, greybox variants |
| Model | `asset-reviewer` | every model alone, from its file, before it is imported or placed |
| Placement | `dressing-reviewer` | what each build pass placed: contact, facing, joints, scale, style match |
| Runtime | `playtest-reviewer` | everything that runs, in play mode; writes your Build and Test list |
| Surface | `material-reviewer` | materials, shaders and textures in the scene's light, before and after the bake |
| Final | `final-reviewer` | lighting, bake quality, final polish; the visual sign-off |

A world is ready for your upload when the final and runtime gates both pass on the same commit.

## Quick start

**Shortest way:** start your agent in the folder that holds your Unity projects and tell it:
"Set up https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit in this folder as `.omp`
and follow its docs/bootstrap.md." It does the steps below itself. Never used an agent? Read
[I've never used AI before](https://docs.tsuseki.si/start/never-used-ai/).

1. Clone this repo as `.omp/` inside the folder that holds your Unity projects:
   `git clone https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit.git <workspace>/.omp`
2. Copy `local.example/` to `local/` and fill in `local/config.md` (your paths and GPU). `local/` is
   ignored by git; your personal setup never ends up in the repo.
3. Wire your agent host ([docs/hosts.md](docs/hosts.md)):
   - oh-my-pi: nothing to do, it reads `.omp/` directly.
   - Claude Code: `python .omp/scripts/install.py --host claude`
   - Codex, Gemini CLI and other `AGENTS.md` / `.agents/skills` hosts: `python .omp/scripts/install.py --host agents`
4. Set up Unity, the VRChat SDK, the editor bridge, the tools package, the lightmapper and your
   generation tools (paid services first, free local fallbacks; [docs/tools.md](docs/tools.md)):
   point your agent at [docs/bootstrap.md](docs/bootstrap.md).
5. Tell your agent: **"Make me a world."**

## Layout

```
AGENTS.md          entry point: world standards, the review gates, routing table
RULES.md           the hard rules, short
skills/            world-pipeline plus Unity / VRChat / Udon / lighting / optimisation / asset skills
agents/            subagent prompts: world-architect, world-builder, asset-finder, blender-modeler,
                   blender-optimizer, perf-optimizer and the six reviewers (layout, asset, dressing,
                   playtest, material, final)
knowledge/         single-lesson notes (symptom -> cause -> fix -> verify) + INDEX.md
docs/              bootstrap, hosts, new world, Unity tools, troubleshooting
website/           source of the documentation site (MkDocs Material)
templates/         WORLD.template.md (the per-world brief), BUILD_AND_TEST.template.md (your
                   pre-upload checklist), udon/ (jumping, teleport doors), underwater/ (local
                   underwater effect + installer)
unity-package/     com.awdk.agenttools: z-fight scan, captures, perf sampling, world audit,
                   PropGate (measured prop checks)
scripts/           host installer, editor-bridge helpers, decision database, findings ledger,
                   perf grading, kit checks
local.example/     template for your personal layer (local/, never committed)
```

## Updating and contributing

Pull to update. If you change the kit, enable the leak check once
(`git -C .omp config core.hooksPath .githooks`): commits that add a term from your
`local/banned-terms.txt` are refused. `python .omp/scripts/check_kit.py` checks links, front matter
and host-neutral syntax.

**Versions.** The kit uses semantic versioning: the current version is in `VERSION`, every release
is a git tag `vX.Y.Z`, and [CHANGELOG.md](CHANGELOG.md) lists what changed. Before 1.0, a minor bump
(0.x.0) may change pipeline rules or agent briefs, and a patch bump (0.x.y) only fixes things. The
Unity package `com.awdk.agenttools` keeps its own version in its `package.json`.

## Licence

Free for personal and other noncommercial use; the kit itself may not be sold. **Worlds and assets
you make with it are yours, including for sale** ([LICENSE.md](LICENSE.md), Output Exception).
Software: PolyForm Noncommercial 1.0.0 ([LICENSE-CODE.md](LICENSE-CODE.md)); everything else:
CC BY-NC-SA 4.0 ([LICENSE-DOCS.txt](LICENSE-DOCS.txt)). Third-party skills keep their own licences.
Source-available, not OSI open source.

## Credits

Every external source is listed in [CREDITS.md](CREDITS.md) and cited where used. The kit's structure
is inspired by [Atelier](https://github.com/Ryan6-VRC/atelier) by Ryan6-VRC.
