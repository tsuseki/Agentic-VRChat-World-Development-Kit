# Rules

The agents follow written rules. Some hold everywhere. Some are starting values you can change for
one world. This section shows both, with the reasons the kit gives.

<div class="grid cards" markdown>

-   **[Hard rules](hard-rules.md)**

    ---

    The 14 rules that hold in every world, with their reasons. Same numbers as the kit's rule file.

-   **[World defaults](world-defaults.md)**

    ---

    Scale, collision, seats, pickups, jumping, sound, taps and showers, water, saved options,
    lighting, performance budgets and clip planes. Which of them you can change.

-   **[Review gates](review-gates.md)**

    ---

    What SHIP IT, MINOR FIXES and NEEDS WORK mean, the score rule, the review ledger and the fix loop.

</div>

## Hard rule or default

```mermaid
flowchart LR
    Q{Is it one of the 14 hard rules?} -->|Yes| H[Hard rule: holds in every world]
    Q -->|No| D[Default: holds until you decide otherwise]
    D --> Y[You tell the agent what you want]
    Y --> R[The agent records your words in the world's decision database]
    R --> A[Every agent follows the recorded decision]
```

| | Hard rule | World default |
|---|---|---|
| Where it lives | The kit's rule file, 14 numbered rules | The instructions for the agent that does that stage |
| Scope | Every world, the whole session | Every world, until you change it for one |
| How to change it | Not per world. It changes only when the kit itself changes | Tell the agent. It records your words for that world |
| Examples | No seats unless asked, scale, reviewers as the gate, working taps and showers | Lighting standard, performance budgets, clip planes, pickup settings |

Hard rule 12 makes your recorded decisions binding. A recorded decision beats the kit's defaults
and any instruction one agent gives another.

## Changing a default

Tell the agent in plain words. It records them for that world, and every agent follows them from then on.

```text
In this world the plushies have no gravity.
```

```text
Let the lounge be brighter than the default night interior.
```

These pages explain the rules to people. The agents follow the written rules in the kit repository: [RULES.md on GitHub](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit/blob/main/RULES.md), with the details in [AGENTS.md](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit/blob/main/AGENTS.md).
