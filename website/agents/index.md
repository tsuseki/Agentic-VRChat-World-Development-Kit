# Agents and reviewers

The kit ships twelve subagents. A subagent is a helper the main agent starts for one job, with its own instructions.

```mermaid
flowchart LR
    owner([You, the owner]) -- brief, picks, findings --> orch[Orchestrator<br/>the main agent you talk to]
    orch --> arch[world-architect]
    orch --> find[asset-finder]
    orch --> model[blender-modeler]
    orch --> opt[blender-optimizer]
    orch --> build[world-builder]
    orch --> perf[perf-optimizer]
    arch -- layouts, greybox --> lay{{layout-reviewer}}
    find -- model files --> asset{{asset-reviewer}}
    model -- model files --> asset
    opt -- model files --> asset
    asset -- SHIP IT row --> build
    build -- placed things --> dress{{dressing-reviewer}}
    build -- running things --> play{{playtest-reviewer}}
    build -- surfaces --> mat{{material-reviewer}}
    mat -- M2 report --> fin{{final-reviewer}}
    perf -- changed pixels --> fin
```

Rectangles are makers. Hexagons are reviewers. An arrow shows whose work goes where.

The orchestrator briefs every agent, reviewers included. Every reviewer returns its verdict and score to the orchestrator, which reports to you.

## How work moves

- You talk only to the orchestrator. You give the brief, pick the look and the layout, and report what you find in the world.
- The orchestrator plans, writes every brief, and acts on every verdict. It never accepts its own screenshots as a review.
- Makers build one thing and return it with evidence.
- Reviewers judge and never fix what they find.
- A maker's work is done when the matching reviewer returns SHIP IT.

## The twelve agents

Stage letters: A is concept, B is structure, C is build, D is lighting, performance and upload. See [how the pipeline works](../pipeline/index.md).

| Agent | Kind | Stage | Makes or judges |
|---|---|---|---|
| [world-architect](world-architect.md) | maker | A.3, B.1, B.2 | concept art, shell-layout blockouts, the zoning plan, greybox variants |
| [layout-reviewer](layout-reviewer.md) | reviewer | A.3, B.1, B.2 | structure: shell layouts, zoning plans, greybox variants in 3D, world size limits |
| [asset-finder](asset-finder.md) | maker | on demand from a C.1 pass | finds existing models, textures, materials and HDRIs |
| [blender-modeler](blender-modeler.md) | maker | on demand from a C.1 pass | models hard-surface props and building shells, simulates draped cloth |
| [blender-optimizer](blender-optimizer.md) | maker | when a rigid model is too heavy | makes an existing model cheaper with no visible change |
| [asset-reviewer](asset-reviewer.md) | reviewer | before every import or placement | model: each model alone, from its file |
| [world-builder](world-builder.md) | maker | C.1, C.2, D.1, fixes that loop back from D to C | one build pass: build-out, interactions, or the lighting bake |
| [dressing-reviewer](dressing-reviewer.md) | reviewer | C.1, C.2 | placement: what each pass put in the scene, and how |
| [playtest-reviewer](playtest-reviewer.md) | reviewer | C.2, D.3 (upload gate) | runtime: everything that runs, from its own play-mode walk |
| [material-reviewer](material-reviewer.md) | reviewer | D.1: M1 before the bake, DRAFT on the QUICK bake, M2 after the normal bake and probes | surface: every surface in the scene's own light |
| [final-reviewer](final-reviewer.md) | reviewer | D.1 (DRAFT on the QUICK bake, FINAL after the normal bake), D.2, D.3 | final: lighting, bake quality, final polish, visual losses after performance work |
| [perf-optimizer](perf-optimizer.md) | maker | D.2 | measures frame cost, then applies reversible fixes |

## One gate per defect

Each reviewer judges only its own row. A defect that belongs to another gate is routed there, never scored twice.

The order around the build:

```mermaid
flowchart TB
    subgraph s1[Before anything is placed]
        direction LR
        m[model delivered] --> ar{{asset-reviewer}} --> wb[import and place]
    end
    subgraph s2[Build]
        direction LR
        dr{{dressing-reviewer}} --> pr{{playtest-reviewer}} --> m1{{material-reviewer M1}}
    end
    subgraph s3[Light]
        direction LR
        quick[QUICK bake and probes] --> draft{{material-reviewer DRAFT<br/>final-reviewer DRAFT}} --> bake[normal bake and probes] --> m2{{material-reviewer M2}} --> fr{{final-reviewer FINAL}}
    end
    subgraph s4[Performance and upload]
        direction LR
        perf[performance] --> fr2{{final-reviewer<br/>regression}} --> up{{playtest-reviewer<br/>upload gate}} --> you([your Build and Test list])
    end
    s1 --> s2 --> s3 --> s4
```

## The verdict every reviewer gives

| Verdict | When |
|---|---|
| **SHIP IT** | no blocker and no should-fix finding for this stage, and a score of 8 or more out of 10 |
| **MINOR FIXES** | should-fix findings only |
| **NEEDS WORK** | at least one blocker |
| **RANKED** | variants are compared: every option gets a score out of 10, best first |
| **DRAFT OK**, **DRAFT NEEDS WORK** | the DRAFT rounds of the material-reviewer and the final-reviewer on a QUICK bake. The normal bake waits for DRAFT OK from both |

- A finding has a severity: blocker, should-fix or nit.
- The score never overrides findings. A 9/10 with a should-fix is MINOR FIXES.
- The dressing-reviewer gives two scores, Style and Build, each out of 10.
- A verdict covers only the stage, the commit and the scene roots named in the report. Anything changed afterwards is unreviewed again.
- MINOR FIXES and NEEDS WORK are the next task list.
- Whatever has no SHIP IT on its current state is named as unreviewed in every report. Each world keeps a review ledger with the last change and last verdict of every area.
- A world is ready for your upload only with the final-reviewer's FINAL SHIP IT and the playtest-reviewer's UPLOAD GATE SHIP IT on the same commit, no findings case open, and the Build and Test list handed to you.

## You never call them yourself

You talk to the orchestrator in plain words. It decides which agent does what and briefs it. To steer a helper, tell the orchestrator:

```text
Have the dressing reviewer look at the beach bar again. I think the stools float.
```

Each agent's full instructions are in the kit repository: [the agents folder on GitHub](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit/tree/main/agents). The rules every reviewer shares are in [the review protocol](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit/blob/main/skills/world-pipeline/references/review-protocol.md).
