#!/usr/bin/env python3
"""Wire the AWDK kit into an agent host that does not read `.omp/` by itself.

    python .omp/scripts/install.py --host claude|agents|antigravity [--copy] [--dry-run]

The kit lives in <workspace>/.omp/; the workspace is its parent folder.
- claude: Claude Code. Skills -> <workspace>/.claude/skills/<name>, agents -> <workspace>/.claude/agents/<name>.md,
  and <workspace>/CLAUDE.md imports .omp/AGENTS.md.
- agents: hosts that read the shared `.agents/skills/` folder and a root AGENTS.md (Codex, Gemini CLI and
  others). Skills -> <workspace>/.agents/skills/<name>; <workspace>/AGENTS.md points at .omp/AGENTS.md.
  These hosts have no subagent registry: run an agent file from .omp/agents/ as its own session.
- antigravity: Google Antigravity (App and `agy` CLI), with <workspace> opened as the workspace folder.
  Discovery manifests in <workspace>/.agents/ point at the kit, so nothing is linked or copied except
  generated files under <workspace>/.agents/awdk/: .omp/AGENTS.md split into always-on rule files
  (Antigravity truncates a rule at 24,000 bytes), .omp/RULES.md as one rule, and every agent converted
  to an Antigravity custom subagent. <workspace>/.mcp.json servers are converted into
  <workspace>/.agents/mcp_config.json. No root AGENTS.md is written (oh-my-pi would load it twice).
oh-my-pi needs no install: it reads .omp/ directly (add .omp/local/skills via skills.customDirectories).

Skills from .omp/local/skills/ (personal, when present) are installed too. Skill folders are linked
(a junction on Windows, a symlink elsewhere) so kit updates apply at once; --copy copies instead and
must be re-run after updates. Agent files are always copied. Idempotent.
"""
from __future__ import annotations

import argparse
import filecmp
import json
import re
import os
import shutil
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
WORKSPACE = KIT.parent
HOSTS = {
    "claude": {"skills": ".claude/skills", "agents": ".claude/agents", "entry": "CLAUDE.md",
               "line": "@.omp/AGENTS.md"},
    "agents": {"skills": ".agents/skills", "agents": None, "entry": "AGENTS.md",
               "line": "Read `.omp/AGENTS.md` first and follow it; it is the entry point of the AWDK kit."},
}


def is_link(path: Path) -> bool:
    if path.is_symlink() or (getattr(path, "is_junction", None) and path.is_junction()):
        return True
    if os.name == "nt" and path.exists():
        try:
            return bool(os.readlink(path))
        except OSError:
            return False
    return False


def link_target(path: Path) -> Path:
    target = os.readlink(path)
    return Path(target[4:] if target.startswith("\\\\?\\") else target).resolve()


def remove(path: Path) -> None:
    if is_link(path):
        os.rmdir(path) if os.name == "nt" and path.is_dir() else path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)
    elif path.exists():
        path.unlink()


def make_link(src: Path, dst: Path) -> None:
    if os.name == "nt":
        subprocess.run(["cmd", "/c", "mklink", "/J", str(dst), str(src)], check=True, stdout=subprocess.DEVNULL)
    else:
        dst.symlink_to(src, target_is_directory=True)


def same_tree(a: Path, b: Path) -> bool:
    cmp = filecmp.dircmp(a, b, ignore=["__pycache__"])
    if cmp.left_only or cmp.right_only or cmp.diff_files or cmp.funny_files:
        return False
    return all(same_tree(a / d, b / d) for d in cmp.common_dirs)


def install_skill(src: Path, dst: Path, copy: bool, dry: bool) -> str:
    if not copy:
        if is_link(dst) and link_target(dst) == src.resolve():
            return "ok"
        action = "relinked" if dst.exists() or is_link(dst) else "linked"
        if not dry:
            remove(dst)
            make_link(src, dst)
        return action
    if dst.is_dir() and not is_link(dst) and same_tree(src, dst):
        return "ok"
    action = "updated" if dst.exists() or is_link(dst) else "copied"
    if not dry:
        remove(dst)
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    return action


def install_agent(src: Path, dst: Path, dry: bool) -> str:
    text = src.read_text(encoding="utf-8")
    if dst.is_file() and dst.read_text(encoding="utf-8") == text:
        return "ok"
    action = "updated" if dst.exists() else "copied"
    if not dry:
        dst.write_text(text, encoding="utf-8", newline="\n")
    return action


def ensure_entry(path: Path, line: str, dry: bool) -> str:
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    if line in text:
        return "ok"
    if not dry:
        path.write_text((text.rstrip("\n") + "\n\n" if text else "") + line + "\n", encoding="utf-8", newline="\n")
    return "appended" if text else "created"


RULE_LIMIT = 24_000  # Antigravity truncates a rule file above this many bytes


def write_if_changed(path: Path, text: str, dry: bool) -> str:
    if path.is_file() and path.read_text(encoding="utf-8") == text:
        return "ok"
    action = "updated" if path.exists() else "created"
    if not dry:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    return action


def split_front_matter(text: str) -> tuple[dict[str, str], str]:
    """Top-level keys of a simple YAML front matter (plain or `>-` block scalars) and the body."""
    if not text.startswith("---\n"):
        return {}, text
    end = text.index("\n---\n", 4)
    meta: dict[str, str] = {}
    key = None
    for line in text[4:end].splitlines():
        m = re.match(r"^([A-Za-z][\w-]*):\s*(.*)$", line)
        if m:
            key, value = m.group(1), m.group(2).strip()
            meta[key] = "" if value in (">-", ">", "|", "|-") else value.strip("'\"")
        elif key and line.startswith((" ", "\t")):
            meta[key] = (meta[key] + " " + line.strip()).strip()
    return meta, text[end + 5:]


def block_scalar(key: str, value: str) -> str:
    words, lines, cur = value.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > 98:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}" if cur else w
    lines.append(cur)
    return f"{key}: >-\n" + "".join(f"  {ln}\n" for ln in lines)


def rule_chunks(title: str, body: str) -> list[str]:
    """Split a section body so that each rule file stays under RULE_LIMIT."""
    if len(body.encode("utf-8")) <= RULE_LIMIT - 1_000:
        return [body]
    chunks, cur = [], ""
    for para in re.split(r"(?<=\n)(?=\n)", body):
        if cur and len((cur + para).encode("utf-8")) > RULE_LIMIT - 1_000:
            chunks.append(cur)
            cur = ""
        cur += para
    chunks.append(cur)
    return chunks


def rule_file(description: str, body: str) -> str:
    return "---\ntrigger: always_on\n" + block_scalar("description", description) + "---\n\n" + body.strip("\n") + "\n"


def antigravity_rules(out: Path, dry: bool) -> list[str]:
    """.omp/RULES.md and .omp/AGENTS.md as always-on rules, one file per AGENTS.md section."""
    note = "Generated by `.omp/scripts/install.py --host antigravity` from `{src}`; edit the source and re-run.\n\n"
    files: dict[str, str] = {}
    rules = (KIT / "RULES.md").read_text(encoding="utf-8")
    files["00-rules.md"] = rule_file("AWDK hard rules for the Unity workspace (.omp/RULES.md)",
                                     note.format(src=".omp/RULES.md") + rules)
    agents = (KIT / "AGENTS.md").read_text(encoding="utf-8")
    sections = re.split(r"(?m)^(?=## )", agents)
    n = 1
    for sec in sections:
        title = sec.splitlines()[0].lstrip("# ").strip() if sec.startswith("## ") else "Entry point"
        slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:40]
        chunks = rule_chunks(title, sec)
        for i, chunk in enumerate(chunks):
            part = f" (part {i + 1}/{len(chunks)})" if len(chunks) > 1 else ""
            name = f"{n:02d}-agents-{slug}{'-' + str(i + 1) if len(chunks) > 1 else ''}.md"
            files[name] = rule_file(f"AWDK workspace guidance: {title}{part} (.omp/AGENTS.md)",
                                    note.format(src=".omp/AGENTS.md") + chunk)
            n += 1
    report = []
    for name, text in files.items():
        if len(text.encode("utf-8")) > RULE_LIMIT:
            print(f"warning: rule {name} is {len(text.encode('utf-8'))} bytes, over Antigravity's limit",
                  file=sys.stderr)
        report.append(f"rule {name}: {write_if_changed(out / name, text, dry)}")
    stale = [p for p in out.glob("*.md") if p.name not in files] if out.is_dir() else []
    for p in stale:
        report.append(f"rule {p.name}: removed")
        if not dry:
            p.unlink()
    return report


def antigravity_agent(src: Path) -> str:
    meta, body = split_front_matter(src.read_text(encoding="utf-8"))
    head = (f"---\nname: {meta.get('name', src.stem)}\n" + block_scalar("description", meta.get("description", src.stem))
            + "subagent: true\nmainAgent: false\nmodel: inherit\n---\n")
    note = (f"<!-- Generated by `.omp/scripts/install.py --host antigravity` from `.omp/agents/{src.name}`; "
            "edit the source and re-run. Tool names in this prompt are oh-my-pi's: read = read_file, "
            "write = write_file, edit = edit_file, bash = run_command, task = invoke_subagent, "
            "ask = ask_question, web_search = search_web; MCP tools go through call_mcp_tool. -->\n")
    return head + note + body


def antigravity_mcp(dry: bool) -> str:
    src = WORKSPACE / ".mcp.json"
    if not src.is_file():
        return "no <workspace>/.mcp.json: add the bridge server to .agents/mcp_config.json by hand (docs/hosts.md)"
    servers = {}
    for name, s in json.loads(src.read_text(encoding="utf-8")).get("mcpServers", {}).items():
        entry = {}
        if "command" in s:
            entry["command"] = s["command"]
            if s.get("args"):
                entry["args"] = s["args"]
            if s.get("env"):
                entry["env"] = s["env"]
        elif s.get("url") or s.get("httpUrl"):
            entry["serverUrl"] = s.get("url") or s.get("httpUrl")
            if s.get("headers"):
                entry["headers"] = s["headers"]
        else:
            continue
        entry["timeoutSeconds"] = 600
        servers[name] = entry
    return write_if_changed(WORKSPACE / ".agents" / "mcp_config.json",
                            json.dumps({"mcpServers": servers}, indent=2) + "\n", dry)


def install_antigravity(dry: bool) -> int:
    dot = WORKSPACE / ".agents"
    skill_roots = [p for p in (KIT / "skills", KIT / "local" / "skills") if p.is_dir()]
    manifests = {
        "skills.json": {"entries": [{"path": p.relative_to(WORKSPACE).as_posix()} for p in skill_roots]},
        "agents.json": {"entries": [{"path": ".agents/awdk/agents"}]},
        "rules.json": {"entries": [{"path": ".agents/awdk/rules"}]},
    }
    for name, data in manifests.items():
        print(f"{name}: {write_if_changed(dot / name, json.dumps(data, indent=2) + chr(10), dry)}")
    for line in antigravity_rules(dot / "awdk" / "rules", dry):
        print(line)
    agents_out = dot / "awdk" / "agents"
    sources = sorted((KIT / "agents").glob("*.md"))
    for agent in sources:
        print(f"agent {agent.stem}: {write_if_changed(agents_out / agent.name, antigravity_agent(agent), dry)}")
    for p in (agents_out.glob("*.md") if agents_out.is_dir() else []):
        if p.name not in {a.name for a in sources}:
            print(f"agent {p.stem}: removed")
            if not dry:
                p.unlink()
    print(f"mcp_config.json: {antigravity_mcp(dry)}")
    print("\nOpen the workspace folder itself in Antigravity (not a project subfolder: discovery stops at a\n"
          "project's own git root) and trust it, or its MCP servers stay blocked. Re-run after kit updates.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--host", required=True, choices=sorted([*HOSTS, "antigravity"]))
    ap.add_argument("--copy", action="store_true", help="copy skill folders instead of linking them")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if KIT.name != ".omp":
        print(f"warning: the kit folder is {KIT.name!r}; its docs assume <workspace>/.omp/", file=sys.stderr)
    if a.host == "antigravity":
        return install_antigravity(a.dry_run)
    host = HOSTS[a.host]

    skills_dir = WORKSPACE / host["skills"]
    if not a.dry_run:
        skills_dir.mkdir(parents=True, exist_ok=True)
    roots = [KIT / "skills", KIT / "local" / "skills"]
    for skill in sorted((p for r in roots if r.is_dir() for p in r.iterdir() if (p / "SKILL.md").is_file()),
                        key=lambda p: p.name):
        print(f"skill {skill.name}: {install_skill(skill, skills_dir / skill.name, a.copy, a.dry_run)}")

    if host["agents"]:
        agents_dir = WORKSPACE / host["agents"]
        if not a.dry_run:
            agents_dir.mkdir(parents=True, exist_ok=True)
        for agent in sorted((KIT / "agents").glob("*.md")):
            print(f"agent {agent.stem}: {install_agent(agent, agents_dir / agent.name, a.dry_run)}")
    else:
        print("agents: this host has no subagent registry; run .omp/agents/<name>.md as its own session")

    entry = WORKSPACE / host["entry"]
    print(f"{host['entry']}: {ensure_entry(entry, host['line'], a.dry_run)}")
    print("\nNext: connect MCP for Unity (and Blender MCP) in the host, see .omp/docs/hosts.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
