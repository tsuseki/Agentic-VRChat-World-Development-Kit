# Tools

The agents do the work. These tools are what they measure, record and make things with. You never run one yourself, but knowing what they do helps you read a report and know what to ask for.

```mermaid
flowchart LR
    r["Record<br/>your decisions<br/>the defects you report"]
    m["Make<br/>images, 3D models,<br/>Blender models"]
    c["Check<br/>models before import<br/>the scene in Unity<br/>bakes and performance"]
    r --> m --> c
```

## Pages in this section

| Page | Covers |
|---|---|
| [Unity checks](unity-checks.md) | what the agents measure inside Unity: flicker, floating props, holes, glowing props, performance, bakes |
| [Gates](gates.md) | the model gate, the list of reviewed models, and what each reviewer measures before it looks |
| [Decisions](decisions.md) | how your decisions and picked art are recorded and passed to every agent |
| [Findings](findings.md) | how a defect you report becomes a case that every review checks again |
| [Generation](generation.md) | images, image-to-3D and Blender, and how you choose and pay for the services behind them |

## Things that happen in the background

| What | What it does for you |
|---|---|
| Local backups | Each world project is a local git repository. The agent saves a checkpoint after each significant piece of work. Nothing is uploaded anywhere |
| Size guard | Before each checkpoint, old review pictures are cleared out, so only the latest round of each review keeps its images. Very large files outside the Unity assets are refused |
| Picture log | Each world keeps a page of progress pictures you can open in a browser |
| One bake at a time | A lighting bake starts only when the graphics card is free: no other bake running, VRChat closed, no other heavy job on the card |
| Performance grade | Measured frame times are turned into a green, amber or red grade for how the world will feel in VRChat on your machine |

## For the details

Every script, its commands and its files are documented for the agents in the kit repository: [scripts/README.md on GitHub](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit/blob/main/scripts/README.md).
