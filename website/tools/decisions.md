# Decisions

Every decision you make about a world is recorded, in your exact words, and fed to the agents that need it. That is what stops a picked image or an earlier "no" from being forgotten.

```mermaid
flowchart LR
    you([You decide, pick or reject]) --> orch[Orchestrator]
    orch -- "steer.py add / pick" --> db[(STEER.jsonl)]
    db -- generated on every write --> views[DECISIONS.md<br/>DECISIONS.json<br/>STEER.md]
    orch -- "pick copies the image" --> picks[Design/picks/]
    views -- "User decisions (binding)" --> brief[Every subagent brief]
```

## The files

Each world project keeps one decision database.

| File | Holds |
|---|---|
| `<project>/STEER.jsonl` | every decision, steer, pick and rejection, one record per line, append-only. Written only through `steer.py` |
| `<project>/DECISIONS.md` | what holds now: picked art, rejected art, the design lock, decisions by world part. The digest agents read |
| `<project>/DECISIONS.json` | the same, in machine form |
| `<project>/STEER.md` | the full history, grouped by world part |
| `<project>/Design/picks/` | every image you liked, copied there by `steer.py pick` |
| `<project>/Design/picks/rejected/` | art you rejected |
| `<project>/steer_parts.txt` | this project's list of world parts: floors, rooms, areas. Created from the kit template on first use |
| `<project>/STEER.emb.npz` | the soft search's cache of record embeddings |

The three generated files are rewritten on every write. Nobody edits them by hand.

## What a record holds

| Field | Meaning |
|---|---|
| `affects` | where: world parts from the project's `steer_parts.txt` |
| `aspect` | what kind: `size`, `layout`, `design`, `style`, `materials`, `lighting`, `behaviour`, `audio`, `script`, `performance`, `process` |
| `targets` | the concrete things it governs: object names, scene paths, scripts, assets. Patterns such as `Fumo_*` work |
| `aliases` | other words people use for the subject |
| `topic` | a stable key for the subject. The latest record on a topic holds |
| `said` | your exact words |
| `images` | the images you picked or pointed at |
| `pick` | `liked` or `rejected`, for art picks |
| `decision` | what it means for the build, in one or two sentences |
| `status` | `pending`, `in progress`, `done` or `applied` |

## The commands

```
python .omp/scripts/steer.py --project <project> add|pick|tag|status|find|current|topics|render|serve ...
```

| Command | Does |
|---|---|
| `add --affects a,b --aspect x,y --topic t --said "..." --decision "..."` | records a decision. Optional: `--target`, `--alias`, `--stage`, `--image`, `--status`, `--when`, `--ref`, `--supersedes` |
| `pick --image p --affects a --aspect style --topic t --said "..." --decision "..."` | records an art pick and copies the image into `Design/picks/`. `--reject` marks art you rejected. `--feel` says what to take from the image |
| `tag <id>` | adds labels to a record: `--aspect`, `--affects`, `--target`, `--alias` |
| `status <id> --status s` | appends a status update. It never edits the record |
| `find` | searches: `--affects`, `--aspect`, `--target`, `--topic`, `--text`, `--image`, `--since`. `--all` includes superseded records |
| `find --like "<free text>"` | soft match: ranks records by words, meaning and aliases. `--limit` caps the list |
| `current` | what holds now, filtered by `--affects`, `--aspect` or `--target` |
| `topics` | every topic with its latest record and count |
| `render` | rewrites `STEER.md`, `DECISIONS.md` and `DECISIONS.json` |
| `serve` | the ranking server the extension below talks to |

Run it from the project folder, or pass `--project`.

`find --like` ranks by meaning with a small local model (`pip install fastembed`). Without it the ranking uses words, aliases and targets only.

## The rules the agents follow

1. **Record on the spot, before acting.** A decision that lives only in the chat is lost the next time the agent's context is compacted.
2. **One topic per facet.** A canal's width and depth are two topics, `canal-width` and `canal-depth`. The newest record on a topic holds.
3. **Only an explicit like is a pick.** Only an explicit dislike is a rejection. An image you did not comment on is no signal. Criticism that asks for a change, such as "needs more machinery", is a decision.
4. **The orchestrator holds the decisions.** It checks them before it decides, builds or asks you anything, so a question you already answered is not asked again. Every subagent brief carries the ones its task depends on, under "User decisions (binding)".
5. **Decisions beat defaults.** A recorded decision outranks kit defaults, skill defaults and briefs. A task that would contradict one stops for you.

## The extension that feeds decisions to agents

On the oh-my-pi host, the `world-decisions` extension does the feeding mechanically, in the main session. It lives in `extensions/world-decisions/` and loads when the host starts in the workspace folder.

| When | It injects |
|---|---|
| the session first touches a project | the rules, the picked and rejected art, the decisions most relevant to the request |
| each later prompt | the relevant decisions not shown recently, and new records as they are added |
| each subagent brief | the decisions relevant to that brief, appended to it |
| a tool call that names a record's `targets` or `aliases` | that record, as a reminder |

Ranking runs in one `steer.py serve` process per session.

Other hosts do not run the extension. There the orchestrator does the same by hand with `steer.py find --like` and quotes the records in each brief.

The full text is in `AGENTS.md`, section "User decisions and picked art".
