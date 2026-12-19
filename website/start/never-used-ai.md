# I've never used AI before. What do I do?

Install one app, sign in with your Claude or ChatGPT subscription, and give the agent the kit's
link. After that you never type a command. You just talk to it.

```mermaid
flowchart LR
    A["1. Get a Claude or<br>ChatGPT subscription"] --> B["2. Install VS Code<br>or Orca"] --> C["3. Sign in and<br>give it the link"] --> D["It sets up<br>everything else"]
```

## What an AI coding agent is

An AI coding agent is a program on your PC. It reads and writes files, installs software and drives
Unity for you. You talk to it in plain language, for example "make me a cosy cabin world", and it
asks when it needs a decision.

The Claude or ChatGPT chat website only answers. The agent does the work on your machine.

## Step 1: Get a subscription

Either one works. Claude is what the kit is built and tested with.

| Subscription | Agent it gives you | Plans |
|---|---|---|
| Claude Pro or Max | Claude Code | <https://claude.com/pricing> |
| ChatGPT Plus or Pro | Codex | <https://chatgpt.com/pricing> |

Building a world takes a lot of agent work. The smallest paid plan is enough to try one small room.
For whole worlds, a bigger plan means less waiting for the usage limit to reset.

## Step 2: Install VS Code or Orca

Pick one. Both are free.

=== "VS Code"

    1. Download and install VS Code: <https://code.visualstudio.com/>
    2. Open the **Extensions** panel on the left, search for **Claude Code** (or **Codex** for
       ChatGPT) and press **Install**.
    3. Click the new icon in the sidebar and sign in with the account that has your subscription.

=== "Orca"

    Orca runs several agents side by side.

    1. Download and install Orca: <https://orca.dev/download>
    2. In **Settings → Agents**, pick Claude Code or Codex and sign in. If Orca says the agent is
       not installed yet, follow the install link it shows.

## Step 3: Give it the link

1. Make an empty folder for your worlds, for example `C:\VRChatWorlds`, and open it in the app
   (*File → Open Folder* in VS Code, *Add project* in Orca).
2. Start a chat with the agent and paste:

    ```text
    Set up https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit in this folder
    and get this PC ready to build VRChat worlds. I'm new to this, explain each step.
    ```

That's it. The agent installs Unity, Blender and the rest, and asks you only when it needs a click,
a sign-in or a choice. Next: [Install](install.md) lists what it sets up and which optional
services you can connect.
