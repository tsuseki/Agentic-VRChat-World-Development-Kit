# Contributing to the kit

Pull to update. If you change the kit, enable the leak check once
(`git -C .omp config core.hooksPath .githooks`): commits that add a term from your
`local/banned-terms.txt` are refused. `python .omp/scripts/check_kit.py` checks links, front matter
and host-neutral syntax.

**Versions.** The kit uses semantic versioning: the current version is in `VERSION`, every release
is a git tag `vX.Y.Z`, and [CHANGELOG.md](../CHANGELOG.md) lists what changed. Before 1.0, a minor bump
(0.x.0) may change pipeline rules or agent briefs, and a patch bump (0.x.y) only fixes things. The
Unity package `com.awdk.agenttools` keeps its own version in its `package.json`.

**Documentation site.** <https://docs.tsuseki.si/> is for people and carries no commands;
agent-facing material stays in the repository. Its source is `website/`, built with MkDocs Material
(`pip install -r website/requirements.txt`, then `python -m mkdocs build --strict`).
