# Install

You do this once per PC, and the agent does it for you. Your part is signing in, clicking
installers through and choosing which optional services to connect.

If you have no agent yet, start at [I've never used AI before](never-used-ai.md).

## Start the setup

Open your worlds folder in the agent and say:

```text
Set up https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit in this folder
and get this PC ready to build VRChat worlds. I'm new to this, explain each step.
```

```mermaid
flowchart LR
    A["You paste<br>the link"] --> B["The agent installs<br>the kit and the programs"]
    B --> C["You sign in<br>where it asks"]
    C --> D["It asks which optional<br>services you have"]
    D --> E["It tests everything,<br>you restart the app"]
```

## What the agent installs

All of these are free. You don't need to fetch any of them yourself.

| Program | What it is for | What you do |
|---|---|---|
| Unity Hub and Unity 2022.3.22f1 | The editor VRChat worlds are made in | Sign in to Unity Hub and activate the free personal licence |
| ALCOM or VRChat Creator Companion | Creates the world project and its VRChat packages | Nothing |
| Blender | Custom props and buildings | Nothing |
| The connection to Unity | Lets the agent work in the open Unity editor | Approve a dialog in Unity if one appears |
| Git, Python and a few helpers | Backups of your project and the kit's own tools | Nothing |

Unity stays on version 2022.3.22f1, the one VRChat supports. Never accept a Unity upgrade.

## What you need yourself

| Thing | Where | Cost |
|---|---|---|
| A VRChat account that may upload worlds | <https://vrchat.com/> | free |
| Your Claude or ChatGPT subscription | [Step 1](never-used-ai.md#step-1-get-a-subscription) | paid |

VRChat lets an account upload once it reaches the "New User" trust rank, which comes from spending
some time in VRChat. The upload at the end is always yours, with your own login.

## Optional services

The kit works without any of these. Each one makes the result better or the work faster. During
setup the agent asks which ones you have. To add one later, say for example
"I have a Tripo account now, connect it".

| For | Paid, better | Free | Without it |
|---|---|---|---|
| Concept art and textures (image generation) | [OpenAI GPT Image](https://platform.openai.com/api-keys), [Google Gemini](https://aistudio.google.com/apikey), [fal.ai](https://fal.ai/), [OpenRouter](https://openrouter.ai/) | [ComfyUI](https://www.comfy.org/download) on your own NVIDIA card with 8 GB of memory or more | The agent shows collages of reference pictures instead of concept art |
| Turning a picture into a 3D model | [Tripo](https://www.tripo3d.ai/), [Meshy](https://www.meshy.ai/) | TRELLIS.2 on an NVIDIA card with 24 GB or more | Props come from free asset libraries and Blender modelling |
| Baking the lighting | [Bakery](https://assetstore.unity.com/packages/tools/level-design/bakery-gpu-lightmapper-122218) | [GLIM](https://github.com/z3y/glim), or Unity's built-in baker | Nothing is missing. The free bakers work |
| Furniture, props and materials | Packs you own from [BOOTH](https://booth.pm/) or the [Unity Asset Store](https://assetstore.unity.com/) | [Poly Haven](https://polyhaven.com/), [ambientCG](https://ambientcg.com/). The agent searches these itself | The agent uses the free libraries |

How connecting works:

- **A service with an account or key** (OpenAI, Gemini, Tripo, Meshy): sign up on its site, then
  tell the agent you have it. The agent shows you where to save the key. Never paste a key into
  the chat.
- **A program on your PC** (ComfyUI, Bakery, asset packs): tell the agent you have it, or ask it
  to install it. For packs you own, tell it the folder they are in.
- **Spending:** paid services charge per image or model. Ask the agent to check with you before
  each paid generation if you want to see every cost first.

When several services are connected for the same job, the agent uses the best one and falls back
to the next when one is down or out of credit.

## When it is done

The agent tests each part and shows you the result: Unity answers, the project has no errors, and
every connected service responds. Then restart VS Code or Orca once, because new connections load
at startup.

Now say "Make me a VRChat world" and continue at [Your first world](first-world.md).

## Keeping it up to date

Say "update the kit" or "update the VRChat SDK" and the agent does it, with a backup first. The one
thing never to update is Unity itself.

## For the curious

Everything the agent reads and runs is in the
[GitHub repository](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit): the setup
procedure, the scripts, the skills and the agents. You never need to open it.
