# I've never used AI before. What do I do?

Subscribe to Claude, install one agent program, then give it the link to the kit.

```mermaid
flowchart LR
    A["1. Subscribe<br>to Claude"] --> B["2. Install one<br>agent program"] --> C["3. Sign in, start it,<br>give it the kit's link"] --> D["It installs the kit<br>and the tools"]
```

## What an AI coding agent is

An AI coding agent is a program on your PC. It reads and writes files, runs commands and drives
Unity for you.

You talk to it in plain language, for example "make me a cosy cabin world". It asks when it needs
a decision.

The Claude chat website only answers. The agent does the work on your machine.

## Step 1: Subscribe to Claude

Open the official plans page: <https://claude.com/pricing>.

- The Pro, Max and Ultra plans list Claude Code. The Free plan does not.
- Bigger plans give more usage. Prices change, so read them on that page.
- Building a world takes a lot of agent work. The kit's beginner guide suggests Pro to try it out
  on one small room and Max for whole worlds.
- On the smallest paid plan, expect one area per session, then a wait until the limit resets.

The plan names are as listed on that page on 2026-12-05.

## Step 2: Install one agent program

Pick one. Both run on Windows. omp's documentation lists sign-in with a Claude Pro or Max plan.

| Program | Pick it when | What the kit needs from it |
|---|---|---|
| Claude Code | You want the program made by the makers of Claude. The kit's beginner guide uses it. | One extra command links the kit's skills and agents into it. You run it again after a kit update. |
| omp (oh-my-pi) | You want no wiring step. | Nothing. It reads the kit's entry file, skills and agents directly. Its `world-decisions` extension hands your recorded decisions to the agent by itself. |

First open a terminal, the window where you type commands. On Windows press `Win + X` and choose
**Windows PowerShell** or **Terminal**.

=== "Claude Code"

    Official page: <https://code.claude.com/docs/en/overview>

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

    If you have never typed a command, the official
    [terminal guide](https://code.claude.com/docs/en/terminal-guide) shows how to open a terminal
    and paste one. Claude Code also exists as a VS Code extension and a desktop app, listed on the
    same official page. The kit's beginner guide calls the VS Code extension the friendliest way in.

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

    If the terminal cannot find `omp`, run the PATH line the installer printed, then open a new
    terminal.

## Step 3: Sign in, start it, give it the link

You give the agent the link and it fetches the kit itself.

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

        The first start opens a setup wizard. Select your subscription as the provider, sign in
        through the browser, confirm the default model, then finish the wizard's remaining steps.

3. Paste this as your first message:

    ```text
    Set up https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit in this folder:
    put the kit in a folder named .omp here and read its AGENTS.md. If you are Claude Code,
    run `python .omp/scripts/install.py --host claude`. Then follow .omp/docs/bootstrap.md
    to set up this machine. I'm new to this, explain each step before you do it.
    ```

The agent fetches the kit, then walks you through Git, Unity, the VRChat project launcher, Blender,
the connection to Unity and the image tools. It stops only for things you must click or sign in to
yourself. Restart the agent program once it says the setup is done. New connections load at startup.

Next: [Install](install.md) shows every step it takes, so you can follow along.

## What it costs and what to expect

| What | Paid | Free |
|---|---|---|
| The agent | a Claude subscription. More usage means less waiting | none |
| Images | OpenAI GPT Image, Google Gemini, fal.ai or OpenRouter | ComfyUI on your own NVIDIA graphics card, 8 GB of memory or more |
| Image to 3D model | Tripo, Meshy | TRELLIS.2 on an NVIDIA card with 24 GB or more. Its makers test it on Linux only |
| Light baking | Bakery | GLIM |
| Modelling | none | Blender |

The subscription is the one thing you must pay for. Without an image tool the kit shows collages of
reference pictures, and without image to 3D it uses free assets and Blender modelling.

The agent asks you to pick layouts and styles and to approve the design once. A paid tool set to
`confirm_spend` makes it ask before each generation. The upload to VRChat is yours, with your own
VRChat login.
