---
title: Home
hide:
  - navigation
  - toc
---

# Agentic VRChat World Development Kit

The kit lets an AI coding agent build a VRChat world in Unity from a conversation.
It is a staged pipeline with review gates, subagents, skills and a Unity Editor tools package.
The instructions are plain Markdown, so any AI coding agent can read them.
You decide the concept and style up front and the final upload; agents build the rest.

<figure markdown="span">
  ![The pipeline: four phases A Concept, B Blueprint, C Build, D Finish, with the six review gates along them](assets/pipeline-overview.svg){ .diagram }
  <figcaption>The whole pipeline. Nothing counts as done until its reviewer returns SHIP IT.</figcaption>
</figure>

## Where to go

<div class="grid cards" markdown>

-   :material-hand-wave-outline: **[I've never used AI before](start/never-used-ai.md)**

    ---

    What an AI coding agent is, and what it does for you in this kit.

-   :material-map-outline: **[How the pipeline works](pipeline/index.md)**

    ---

    The stages and gates in pictures, from the first concept art to the upload.

-   :material-rocket-launch-outline: **[Getting started](start/index.md)**

    ---

    Install the kit, wire your agent, and ask for your first world.

-   :material-account-group-outline: **[Agents and reviewers](agents/index.md)**

    ---

    Who builds, who judges, and what each one hands back.

-   :material-tools: **[Tools and scripts](tools/index.md)**

    ---

    The Unity checks, the gates, the decision database and the findings ledger.

-   :material-gavel: **[Rules and world defaults](rules/index.md)**

    ---

    The 14 hard rules every world follows, each with its reason.

-   :material-image-multiple-outline: **[Showcase](showcase/index.md)**

    ---

    Worlds built with the kit.

</div>

## What you need

| You need | Notes |
|---|---|
| Unity 2022.3.22f1, installed with Unity Hub | The version VRChat supports. Never upgrade it. |
| VRChat Creator Companion (VCC) or ALCOM, and the vrc-get command line tool | They create the world project and install the VRChat Worlds SDK. UdonSharp ships inside the SDK. |
| An AI coding agent with MCP support | Claude Code, Codex, Gemini CLI, Cursor, oh-my-pi and others. MCP is the plug that lets an agent use outside tools. |
| An editor bridge | The agent's connection to the open Unity Editor. MCP for Unity or TunaSync Unity MCP. |
| git and git-lfs, Python 3.10 or newer | Git fetches a Unity package and keeps a local backup of each project. Python runs the kit's scripts. |
| uv, or Node 20.19 or newer | The bridge's server program. MCP for Unity runs on uv, TunaSync Unity MCP on Node. |
| A lightmapper | Bakery (paid) if you own it, else GLIM (free). Unity's Progressive GPU is the last fallback. |
| Blender 4.2 or newer | Custom props and building shells are modelled in it. The kit runs it without a window. |

Worlds are built for PC first, on the Built-in Render Pipeline. An Android and iOS port is optional.
The steps are in [Install](start/install.md).

## Licence and source

The kit is free for personal and other noncommercial use. The kit itself may not be sold.
Worlds and assets you make with it are yours, including for sale. The full terms are in `LICENSE.md`.

The kit is a public repository on GitHub: [Agentic VRChat World Development Kit](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit).
`CHANGELOG.md` lists what changed in each release.
