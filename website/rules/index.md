# Rules

The agents follow written rules. Some hold everywhere. Some are starting values you can change for
one world. This section shows both, with the reasons the kit gives.

<div class="grid cards" markdown>

-   **[Hard rules](hard-rules.md)**

    ---

    The 14 rules that hold in every world, with their reasons. Same numbers as the kit's `RULES.md`.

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
    Q{Is it in RULES.md?} -->|Yes| H[Hard rule: holds in every world]
    Q -->|No| D[Default: holds until you decide otherwise]
    D --> Y[You tell the agent what you want]
    Y --> R[The agent records your words in the world's decision database]
    R --> A[Every agent follows the recorded decision]
```

| | Hard rule | World default |
|---|---|---|
| Where it lives | `RULES.md`, 14 numbered rules | The agent or skill that does that stage |
| Scope | Every world, the whole session | Every world, until you change it for one |
| How to change it | Not per world. It changes only when the kit's `RULES.md` changes | Tell the agent. It records your words for that world |
| Examples | No seats unless asked, scale, reviewers as the gate, working taps and showers | Lighting standard, performance budgets, clip planes, pickup settings |

Hard rule 12 makes your recorded decisions binding. A recorded decision beats workspace defaults,
skill defaults and briefs.

## Where the agents read them

| File in the kit | Holds |
|---|---|
| `RULES.md` | The 14 hard rules |
| `AGENTS.md` | Details, numbers and procedures behind the rules |
| `skills/world-pipeline/references/review-protocol.md` | How every reviewer works and reports |
| `skills/bakery-light-baking/SKILL.md` | The lighting standard and the baking rules |
| `agents/perf-optimizer.md` | The default performance budgets |
| `skills/spatial-design/` | Scale and dimensions |
| `skills/clip-planes/SKILL.md` | Clip planes, fog and world size |
| `templates/mirror-far-clip/`, `templates/underwater/` | The mirror far clip sheet and the underwater effect |

These pages explain the rules to people. The files above stay the source the agents follow.
