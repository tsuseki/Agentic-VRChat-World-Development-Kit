# Decisions

Every decision you make about a world is recorded, in your exact words, and given to the agents that need it. That is what stops a picked image or an earlier "no" from being forgotten.

```mermaid
flowchart LR
    you([You decide, pick or reject]) --> orch[Orchestrator]
    orch -- records your words --> db[(The world's<br/>decision log)]
    orch -- copies the image --> picks[Picked art folder]
    db -- the decisions a task needs --> brief[Every helper agent's brief]
```

## What gets recorded

| You say or do | What the agent records |
|---|---|
| "Make the canal wider" | a decision, in your words, with what it means for the build |
| "I like this one" about an image | a pick. The image is copied to the world's picked art |
| "I don't like this" about an image | a rejection. The image is kept apart so nobody repeats it |
| a correction such as "needs more machinery" | a decision, not a pick |
| nothing about an image | nothing. An image you did not comment on is no signal |

Each record notes where in the world it applies (a floor, a room, an area), what kind of thing it is about (size, layout, style, lighting, sound and so on), and the objects it governs. When you change your mind, the newest decision on that subject holds.

## What the agents do with it

1. **Record first, then act.** A decision that lives only in the chat is lost when the agent's memory of the chat is shortened.
2. **One subject per decision.** A canal's width and its depth are two decisions, so changing one never erases the other.
3. **Check before asking.** The orchestrator looks up what you already decided, so you are not asked the same question twice.
4. **Pass it on.** Every helper agent's brief carries the decisions its task depends on, under "User decisions (binding)".
5. **Your decision beats the defaults.** A recorded decision outranks the kit's defaults and any brief. A task that would contradict one stops and comes back to you.

## Looking at your decisions

The world folder holds a readable summary of what holds now: picked art, rejected art, the design lock, and the decisions per part of the world. Ask the agent at any time:

```text
What have I decided about the lounge so far?
```

```text
Show me the art I picked for the beach bar.
```

On the oh-my-pi agent program, the kit also feeds the relevant decisions to the agent automatically, on every message and every helper brief. On other programs the orchestrator looks them up itself.

## For the details

The decision log, its fields and its commands are documented for the agents in the kit repository: [AGENTS.md on GitHub](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit/blob/main/AGENTS.md), section "User decisions and picked art".
