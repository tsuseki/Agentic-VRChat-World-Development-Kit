# .omp/scripts/

Workspace helper scripts: driving a Unity project through the editor bridge (MCP for Unity
or TunaSync Unity MCP; `unity-bridge` in `.omp/local/config.md`, read by `bridge_config.py`)
and maintaining the knowledge base. Python 3.10+; no third-party packages.

## install.py

```
python .omp/scripts/install.py --host claude|agents [--copy] [--dry-run]
```

Wires the kit into a host that does not read `.omp/` itself: links skills (kit and
`.omp/local/skills/`) into `.claude/skills/` or `.agents/skills/`, copies agents to `.claude/agents/`,
and points the host's `CLAUDE.md` / `AGENTS.md` at `.omp/AGENTS.md`. Idempotent. See `docs/hosts.md`.

## tool.py

```
python .omp/scripts/tool.py image-gen|image-edit|image-to-3d|blender|check ...
```

The generation tools the skills call by fixed name; the backends behind each come from
`.omp/local/tools.json` (paid first, free fallbacks). Contract, backends and exit codes:
`docs/tools.md`.

## leak_check.py

```
python .omp/scripts/leak_check.py [--all]
```

The pre-commit hook (`.githooks/pre-commit`; enable with `git -C .omp config core.hooksPath .githooks`).
Refuses staged added lines matching a regex in `.omp/local/banned-terms.txt` (else
`.omp/local.example/banned-terms.txt`); `--all` scans every tracked file.

## check_kit.py

```
python .omp/scripts/check_kit.py
```

Release check over tracked files: skill/agent front matter, relative links, no host-specific URIs
(`xd://`, `skill://`, ...) outside `docs/hosts.md`, valid notes, and `leak_check.py --all`.

## install-unity-bridge.py

```
python .omp/scripts/install-unity-bridge.py PROJECT_ROOT [--bridge mcp-for-unity|tunasync] [--open-ok]
```

Installs the configured bridge's Unity package (`--bridge` overrides the config).

- `mcp-for-unity`: adds the package (pinned git URL in `PACKAGE_URL`) to
  `PROJECT_ROOT/Packages/manifest.json`. Only for a **closed** project: it refuses
  to run if `Temp/UnityLockfile` exists, and does nothing if the dependency is
  already present. The original manifest is saved as `manifest.json.before-mcp`;
  delete it once Unity has resolved and compiled the package. For a project that
  is already open, use Package Manager > *Add package from git URL* with the same URL.
- `tunasync`: adds the TunaSync VPM repository and runs `vrc-get install com.tunasync.unity-mcp`
  in the project (vrc-get on `PATH`). Closed projects by default; `--open-ok` allows an idle
  open editor, which imports the package and reloads the domain on its next refresh.

A manifest entry alone does not prove connectivity — open Unity, check the console, and
confirm the bridge lists the project (TunaSync: approve its one-time consent dialog first).

## unity_mcp.py

```
python unity_mcp.py [--bridge <name>] --list                      # list tools
python unity_mcp.py [--bridge <name>] --schema <tool>             # print one tool's JSON schema
python unity_mcp.py [--bridge <name>] <tool> '<json args>'        # call a tool
python unity_mcp.py [--bridge <name>] <tool> --args-file args.json
```

Minimal stdio MCP client: launches the configured bridge's server
(`uvx --from mcpforunityserver==10.0.0 mcp-for-unity --transport stdio`, pinned to
the same tag as `PACKAGE_URL`, bump both together; or `npx -y tunasync-unity-mcp`), performs
the MCP handshake, calls one tool, prints the result and exits (exit code 1 on a
tool error). Useful when your agent host has no MCP support, or for quick
manual calls. Tool names are the bridge product's own. `--args-file` avoids shell-quoting
problems with C# passed to `eval`.

Requirements: the bridge's Unity package installed in the project and the project open in the
Unity Editor; for `mcp-for-unity`, [uv](https://docs.astral.sh/uv/) with `uvx` on `PATH` and the
server package already in the uv cache (the script runs `uvx --offline` — see the docstring for
the one-time online command, or remove `--offline`); for `tunasync`, Node 20.19+ with `npx`.

## unity-world.gitignore

Template `.gitignore` for a Unity/VRChat world project (GitHub's Unity template plus IDE caches,
agent screenshot folders, and `*.unitypackage` so purchased packs stay out of the repo). Copy it to
the project root as `.gitignore` before the first commit.

## build-knowledge-index.py

```
python .omp/scripts/build-knowledge-index.py
```

Regenerates `.omp/knowledge/INDEX.md` from the note front matter and validates every note in
`.omp/knowledge/notes/` (known `topic`, a `summary`, well-formed `sources`). Exits non-zero and
lists the bad notes on failure. Run it after adding or editing a note.

## bake_fingerprint.py

```
python .omp/scripts/bake_fingerprint.py snapshot <project> <out.json> [--root DIR ...] [--watch CATEGORY=GLOB ...]
python .omp/scripts/bake_fingerprint.py compare <before.json> <after.json> [--scope GLOB ...] [--selected] [--atlas-tol 0.10]
```

What a lighting bake rewrote, from the files alone (no editor; read-only on the project). Part of
the bake loop (`skills/bakery-light-baking/SKILL.md` "Bake loop"): one snapshot before the bake,
one after every post-bake sequence. It locates; the look check decides.

| Category | Default file-name patterns |
|---|---|
| `lightmap` | `*_final.hdr`, `*_final.exr`, `*_dir.tga`, `*_dir.png`, `*_L1[xyz].hdr`, `Lightmap-*_comp_*.exr`, `Lightmap-*_comp_*.png` |
| `bakery_volume` | `*Bakery Volume - *.asset` |
| `lv_atlas` | `LightVolumeAtlas*.asset` (its width × height × depth is read when the asset is text) |
| `light_probes` | `*_probes.asset`, `LightingData.asset` |
| `reflection_probe` | `ReflectionProbe-*.exr` |

`--watch CATEGORY=GLOB` adds a pattern (custom reflection-probe names, another lightmapper's
output); `--root DIR` (repeatable, relative to the project) limits the scan to the world's own
folders, since asset packs ship demo scenes with lightmaps and probes of their own.

| Flag (exit 1 on any) | Raised when |
|---|---|
| `LV_ATLAS_SIZE` | the atlas bytes or dimensions changed by more than `--atlas-tol` (10 %) |
| `VOLUME_CHANGED` | `--selected`: a Bakery volume texture or the atlas changed |
| `PROBES_CHANGED` | `--selected`: the light-probe asset changed |
| `OUT_OF_SCOPE` | `--scope`: a lightmap file not matching the baked groups changed, appeared or vanished |
| `LIGHTMAP_COUNT` | the number of lightmap files changed |
| `REFLECTION_STALE` | a reflection-probe file is older than the newest lightmap |
| `NO_CHANGE` | no lightmap file changed between the snapshots |
| `NO_FILES` | a category has no files: add `--watch` |

## findings.py

```
python .omp/scripts/findings.py --project <project> --world <World> add|list|set|shots|sheet ...
```

Findings ledger of one world: every defect the user points out is a permanent case in
`<project>/Design/worlds/<World>/FINDINGS.jsonl` (append-only; written only by this script).

| Command | Does |
|---|---|
| `add --said "<his words>" [--screenshot p] [--pos x,y,z --rot x,y,z --fov f] [--target T] [--area A] [--class c] [--decision S-0123]` | new case `F-001`, status `open`; the screenshot is copied to `Design/worlds/<World>/findings/`; pose stays `unknown` until given |
| `list [--status s] [--open] [--area A] [--class c] [--target T] [--id F-001] [--json]` | cases with their history; `--open` = everything not `verified` |
| `set F-001 --status fixed-unverified --note "<what changed>"` | from `open` or `reopened` |
| `set F-001 --status verified --reviewer <name>-reviewer --round N` | from `fixed-unverified` or `verified`; refused without a reviewer and a round |
| `set F-001 --status reopened --note "<what was seen>" [--reviewer r --round N]` | from `fixed-unverified` or `verified` |
| `set F-001 --pos x,y,z --rot x,y,z [--fov f]` (also `--screenshot`, `--target`, `--area`, `--class`, `--decision`, `--ref`) | fills in or corrects a case |
| `shots [filters] [--w 1600] [--out shots.json]` | `WorldCapture` shots JSON, one shot named by case id per case with a pose (camera roll is dropped); cases without a pose go to stderr |
| `sheet --now <dir> [filters] [--out file]` | user-vs-now pairs from the screenshots and `<dir>/<id>.png`: PNG pages of 4 pairs with Pillow, one HTML file without it |

Pose = Unity world position, euler rotation in degrees and vertical fov of the camera that reproduces the
user's view. Classes: `mesh, model, contact, facing, joint, particles, effect, mover, lighting, material, scale,
collider, interaction, layout, audio, other`.

## perf_grade.py

```
python .omp/scripts/perf_grade.py --baseline base1.json [--baseline base2.json] [variant.json ...] \
    [--label variant.json=Name] [--static textureVramMB=339] [--sort drawCalls|cameraRenderMs|gpuFrameMs]
```

Grades `PerfSample` JSON against the benchmark bands in `.omp/local/benchmarks/<hostname>.json` (errors
on a host without a profile: the bands are machine-specific) and, given variant runs with one
system disabled each, prints the attribution table: per-system deltas in ms, draw calls, SetPass,
batches and tris, sorted, with deltas inside twice the baseline noise range marked `~`. Variants
are labelled by their `disabledRoots`, or by `--label` for systems toggled by hand.

## vrc_session_perf.py

```
python .omp/scripts/vrc_session_perf.py record [--once]
python .omp/scripts/vrc_session_perf.py analyze <session dir> [<session dir> ...] [--settle 15] [--spot 30]
```

In-game side of the benchmark profile. `record` waits for `VRChat.exe` and captures its frames
with PresentMon (`~/Tools/PresentMon/PresentMon.exe`; no admin needed for "Performance Log Users",
it targets the PID). Each VRChat launch is its own session; it keeps waiting for the next launch
until Ctrl+C (`--once`: one launch). Raw CSVs stay outside git in `~/Tools/PresentMon/sessions/`.
`analyze` takes one or more consecutive session segments and reports **spots only**: the frames
after each F12 screenshot (3 s screenshot stall skipped, up to `--spot` s or the next F12), where the
owner stands still at a view he chose as representative, plus an "all spots" row per world. Reports
FPS, 1% low, frame-time median/p95, CPU/GPU busy, CPU- or GPU-bound and hitches/min. Whole-visit
stats (walking, menus; the last 5 s before a world switch trimmed) stay in `report.json`. Reported
verdicts (what players say about a world: smooth/ok/laggy) go in `~/Tools/PresentMon/sessions/verdicts.json`
keyed by world name; a `<session>/verdicts.json` overrides them.
