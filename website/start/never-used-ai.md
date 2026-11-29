# I've never used AI before. What do I do?

Three steps: subscribe, install one agent program, give it the link to the kit.

```mermaid
flowchart LR
    A["1. Subscribe<br>to Claude"] --> B["2. Install one<br>agent program"] --> C["3. Sign in, start it,<br>give it the kit's link"] --> D["It installs the kit<br>and the tools"]
```

## What an AI coding agent is

An AI coding agent is a program on your PC. It reads and writes files, runs commands and drives
Unity for you.

You talk to it in plain language, for example "make me a cosy cabin world". It asks when it needs
a decision.

It is not the chat website. The chat website only answers; the agent does the work on your machine.

## Step 1: subscribe to Claude

Open the official plans page: <https://claude.com/pricing>.

- The **Pro**, **Max** and **Ultra** plans list Claude Code. The **Free** plan does not.
- Bigger plans give more usage. Prices change, so read them on that page.
- Building a world uses a lot of usage. On the smallest paid plan, expect one area per session,
  then a wait until the limit resets.

The plan names are as listed on the official page when this page was written.

## Step 2: install one agent program

Pick one. Both run on Windows. omp's documentation lists sign-in with a Claude Pro or Max plan.

| Program | Pick it when | What the kit needs from it |
|---|---|---|
| **Claude Code** | You want the program made by the makers of Claude. The kit's beginner guide uses it. | One extra command links the kit's skills and agents into it. You run it again after a kit update. |
| **omp** (oh-my-pi) | You want no wiring step. | Nothing. It reads the kit's entry file, skills and agents directly. Its `world-decisions` extension hands your recorded decisions to the agent by itself. |

First open a terminal, the window where you type commands. On Windows press `Win + X` and choose
**Windows PowerShell** or **Terminal**.

=== "Claude Code"

    Official page: <https://docs.claude.com/en/docs/claude-code/overview>

    Paste this into PowerShell and press Enter:

    ```powershell
    irm https://claude.ai/install.ps1 | iex
    ```

    The command shows no progress while it downloads. When it finishes, open a new terminal and
    check:

    ```powershell
    claude --version
    ```

    A working install prints a version number. The official page recommends installing
    [Git for Windows](https://git-scm.com/downloads/win) too. The kit needs Git anyway.

    Never typed a command before? The official
    [terminal guide](https://code.claude.com/docs/en/terminal-guide) walks through it. Claude Code
    also exists as a VS Code extension and a desktop app; the same official page lists them.

=== "omp"

    Official page: <https://omp.sh/docs/quickstart>

    Paste this into PowerShell and press Enter:

    ```powershell
    irm https://omp.sh/install.ps1 | iex
    ```

    Then check:

    ```powershell
    omp --version
    ```

    If the terminal cannot find `omp`, follow the PATH instruction the installer printed. Then open
    a new terminal.

## Step 3: sign in, start it, give it the link

You do not download the kit yourself. You give the agent the link and it does the rest.

1. Make a workspace folder for your worlds, for example `C:\VRChatWorlds`.
2. Go to that folder in the terminal and start the agent:

    === "Claude Code"

        ```powershell
        cd C:\VRChatWorlds
        claude
        ```

        Claude Code asks you to log in on first use. Use the account that has your subscription.

    === "omp"

        ```powershell
        cd C:\VRChatWorlds
        omp
        ```

        The first start opens a setup wizard. Choose your provider, sign in through the browser,
        then choose a default model.

3. Paste this as your first message:

    ```text
    Set up https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit in this folder:
    put the kit in a folder named .omp here and read its AGENTS.md. If you are Claude Code,
    run `python .omp/scripts/install.py --host claude`. Then follow .omp/docs/bootstrap.md
    to set up this machine. I'm new to this, explain each step before you do it.
    ```

    The agent downloads the kit and installs Git first if it is missing. After the Claude Code
    wiring step it asks you to restart it once, so it sees the kit's skills and agents.

The agent then walks you through Unity, the VRChat project launcher, Blender, the connection to
Unity and the image tools. It stops only for things you must click or sign in to yourself.

Next: [Install](install.md) shows every step it takes, so you can follow along.

## What it costs and what to expect

!!! note "Costs and expectations"

    - **A subscription.** This is the one thing you must pay for. More usage means less waiting.
    - **Optional paid generation tools.** Images: OpenAI GPT Image, Google Gemini, fal.ai or
      OpenRouter. Image to 3D model: Tripo, Meshy. Light baking: Bakery.
    - **Free replacements for each.** ComfyUI for images, TRELLIS.2 for image to 3D, GLIM for
      light baking, Blender for modelling. The free image and 3D tools need a strong graphics card.
    - **You still decide.** The agent asks you to pick layouts and styles and to approve the
      design once. It asks before a tool spends money, when you set that up.
    - **You upload.** The upload to VRChat is always yours, with your own VRChat login.
