# Getting started

![Aerial view of a tropical lagoon at dusk with palm trees, a pool deck and a beach bar, with the title Crescent Lagoon](img/thumbnail-crescent-lagoon.jpg)
/// caption
The world thumbnail of Crescent Lagoon, a world built with the kit.
///

The kit does not build anything by itself. It is a set of instructions that an AI coding agent
reads. You install an agent, point it at the kit, and then talk to it in plain language.

## The path through this section

```mermaid
flowchart LR
    A["1. Get an agent<br>subscribe, install, sign in"] --> B["2. Install<br>kit, Unity, bridge, tools"]
    B --> C["3. Your first world<br>from one sentence to upload"]
    C --> D["4. Talk to the agent<br>decisions, picks, findings"]
    B -.-> T["Stuck?<br>Troubleshooting"]
```

1. [I've never used AI before. What do I do?](never-used-ai.md) Subscribe, install one agent
   program, type the first sentence. Skip this if you already use a coding agent.
2. [Install](install.md). The kit, Unity, the connection to Unity, the generation tools and your
   personal settings folder.
3. [Your first world](first-world.md). What the agent asks, what you pick, and what you must do
   by hand.
4. [Talking to the agent](talking-to-the-agent.md). How your decisions, picks and findings are
   remembered, and how to read a report.
5. [Troubleshooting](troubleshooting.md). What newcomers hit during setup.

## What you need

| Item | Cost | Why |
|---|---|---|
| A Windows PC. An NVIDIA graphics card helps. | | Unity, Blender and local image generation run on it |
| A Claude plan that includes Claude Code | paid subscription | The agent runs on it. The free Claude plan does not include Claude Code |
| Unity Hub, Unity 2022.3.22f1, ALCOM or VRChat Creator Companion, Blender, Python, Git | free | The agent installs and checks these with you |
| ComfyUI (optional) | free | Local image generation for concept art and textures |
| A VRChat account | | The upload at the end needs your own VRChat login |

Usage limits are the real constraint. Building a world takes a lot of agent work. On the smallest
paid plan, expect one area per session and a wait for the limit to reset.

The kit also works with other agent programs: Codex, Gemini CLI, Cursor and others.
[Install](install.md#3-connect-the-kit-to-your-agent) lists them.

## What stays yours

You decide the concept and the style at the start, and the upload at the end. Agents build the
rest. Nothing counts as done until a reviewer agent returns SHIP IT, the kit's pass verdict.
[How the pipeline works](../pipeline/index.md) shows every stage.
