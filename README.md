# Agentic VRChat World Development Kit (AWDK)

Instructions, skills and tools that let an AI coding agent (Claude Code, Codex and others) build a
complete, polished VRChat world in Unity from a conversation with you.

## Documentation: <https://docs.tsuseki.si/>

**Start here:** [I've never used AI before](https://docs.tsuseki.si/start/never-used-ai/) ·
[Install](https://docs.tsuseki.si/start/install/) ·
[How the pipeline works](https://docs.tsuseki.si/pipeline/) ·
[Worlds built with it](https://docs.tsuseki.si/showcase/)

## How to use it

You don't download or run anything from this page. Open your AI agent in an empty folder and say:

> Set up https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit in this folder and get
> this PC ready to build VRChat worlds.

The agent installs the kit, Unity, Blender and the rest, and asks you only for sign-ins and
choices. Then say "Make me a VRChat world".

**Agents:** you were given this link to set the kit up. Follow [docs/install.md](docs/install.md).

## What it is

A staged pipeline with visual review gates, specialised subagents, skills, a Unity Editor tools
package and several hundred single-lesson notes learned on real worlds. Everything in this
repository is written for the agent, as plain Markdown, so any agent program can use it: Claude
Code, Codex, Gemini CLI, Cursor, oh-my-pi and others.

It targets Unity 2022.3.22f1 with the VRChat Worlds SDK and UdonSharp, PC first, with an optional
Android/iOS port. The agent works in the open Unity editor through
[MCP for Unity](https://github.com/CoplayDev/unity-mcp) or
[TunaSync Unity MCP](https://github.com/TunaSync-Studio/UnityMCP-VCC).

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

## What is inside

This page and the [documentation site](https://docs.tsuseki.si/) are for people. Everything else
here is for the agent to read.

| Part | What it holds |
|---|---|
| **The pipeline** | The step-by-step procedure from your description to an upload-ready world: concept, floor plan, greybox, build-out, lighting, performance, final checks |
| **12 agents** | Specialists the main agent hands work to: an architect, a builder, an asset finder, a Blender modeller and optimizer, a performance optimizer, and six reviewers that must approve the work before it counts as done |
| **22 skills** | How to do each kind of work well: room and furniture layout, sourcing and importing models, image-to-3D props, trees, plushies, materials and shaders, light baking, performance, VRChat scripting and world setup, Quest and mobile versions, multiplayer testing, world thumbnails |
| **Knowledge** | More than 450 short notes from real worlds, each one a problem, its cause and its fix, so the agent doesn't repeat old mistakes |
| **Rules** | The standards every world follows: scale, collision, seats, sound, lighting, and what "done" means |
| **Unity tools** | Checks the agents run inside Unity: floating or sunken props, flickering surfaces, frame rate, a whole-world audit |
| **Templates** | Ready parts for every world: the world brief, your pre-upload test list, jumping, teleport doors, an underwater effect, a mirror fix |

## Licence

Free for personal and other noncommercial use; the kit itself may not be sold. **Worlds and assets
you make with it are yours, including for sale** ([LICENSE.md](LICENSE.md), Output Exception).
Software: PolyForm Noncommercial 1.0.0 ([LICENSE-CODE.md](LICENSE-CODE.md)); everything else:
CC BY-NC-SA 4.0 ([LICENSE-DOCS.txt](LICENSE-DOCS.txt)). Third-party skills keep their own licences.
Source-available, not OSI open source.

## Credits

Every external source is listed in [CREDITS.md](CREDITS.md) and cited where used. The kit's structure
is inspired by [Atelier](https://github.com/Ryan6-VRC/atelier) by Ryan6-VRC.
