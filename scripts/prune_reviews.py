"""Sweep disposable agent scratch, review captures, logs, reports and empty dirs.

Runs automatically from a world repo's git pre-commit hook (cwd = project root) or by hand:
  python .omp/scripts/prune_reviews.py [--project <dir>] [--dry-run]
  python .omp/scripts/prune_reviews.py --project <dir> --purge [--max-age-hours 24] [--include-dumps] [--dry-run]

Rules:
- Default (pre-commit hook):
  1. Sweeps `<project>/_tmp/` files untouched for > 24 h (configurable via `--tmp-age-hours`), then
     removes empty folders.
  2. Sweeps legacy `<project>/Design/reviews/` and `<project>/Design/_reviews/`:
     - superseded round siblings (`_r1` next to `_r2`, `-01` next to `-02`) lose all disposable files
       immediately;
     - remaining disposable files untouched for > 72 h (`--legacy-age-hours`) are also removed;
     - empty folders are removed bottom-up.
- `--purge`:
  Sweeps `_tmp/`, `Design/reviews/`, `Design/_reviews/`, `Captures/`, `E2E/`, `BlenderLogs/`,
  `Recordings/`, `Design/_scratch*` for disposable files older than `--max-age-hours` (default 24).
  With `--include-dumps`, also strips disposable validation pics/logs/TSVs/reports from
  `Design/world/`, `Design/worlds/`, `Source/_LODs/qa/`, and dated validation dump subfolders of
  `SourceAssets/` (e.g. `Perf*`, `Bake*`, `BakeryRebake*`, `GlimTrial*`, `Fixes*`, `Overnight*`,
  `BuildSize*`, `OliveLV*`) while leaving all real source assets untouched.

Never deleted:
- Permanent records: `WORLD.md`, `AGENTS.md`, `DESIGN.md`, `TASKS.md`, `CREDITS.*`, `STEER.*`,
  `DECISIONS.*`, `BUILD_AND_TEST.md`, `FINDINGS.jsonl`, `assets_reviewed.tsv`, `lock.json`.
- Any file referenced by `Design/worlds/*/FINDINGS.jsonl` or `STEER.jsonl`.
- Protected trees: `00_Deliverables/`, `Pictures/`, `Booth/`, `LATEST/`, `Share/`, `Design/picks/`,
  `Design/lock/`, `Design/promo/`, `Design/store/`, `Design/world_thumbs/`, `Design/plans/`,
  `Design/layout/`, `Design/concepts/`, `Assets/`, `Packages/`, `ProjectSettings/`, `Library/`, `.git/`.
- Real source assets (`.blend`, `.fbx`, `.glb`, `.gltf`, `.obj`, `.spp`, `.psd`, `.unitypackage`,
  `.zip`, `.7z`, `.rar`, `.wav`, `.ogg`, `.mp3`, `.cs`, `.shader`, `.hlsl`, `.cginc`, `.py`).
Always exits 0 in default hook mode so a prune error never blocks a commit.
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import sys
import time

DISPOSABLE_EXTS = {
    ".png", ".jpg", ".jpeg", ".webp", ".exr", ".bmp", ".tga", ".mp4", ".mov", ".webm",
    ".log", ".tsv", ".csv", ".json", ".txt", ".md", ".html", ".backup", ".tmp",
}
SOURCE_EXTS = {
    ".blend", ".blend1", ".fbx", ".glb", ".gltf", ".obj", ".spp", ".psd", ".ai", ".svg",
    ".unitypackage", ".zip", ".7z", ".rar", ".wav", ".ogg", ".mp3", ".flac",
    ".cs", ".shader", ".hlsl", ".cginc", ".py", ".ps1", ".sh", ".mat", ".prefab", ".unity",
    ".anim", ".controller", ".asset", ".meta",
}
PROTECTED_NAMES = {
    "world.md", "agents.md", "design.md", "tasks.md", "credits.md", "credits.txt",
    "build_and_test.md", "findings.jsonl", "assets_reviewed.tsv", "lock.json",
    "steer.jsonl", "steer.md", "decisions.md", "decisions.json", "steer_parts.txt",
    "readme.md", "readme.txt", ".gitignore",
}
PROTECTED_DIRS = {
    "00_deliverables", "pictures", "booth", "latest", "share", "assets", "packages",
    "projectsettings", "library", "temp", ".git", "usersettings", "clientsimstorage",
}
PROTECTED_DESIGN_DIRS = {
    "picks", "lock", "promo", "store", "world_thumbs", "plans", "layout", "concepts",
    "booth_upload", "steer_refs", "refs",
}
DUMP_DIR_RE = re.compile(
    r"^(?:Perf|Bake|Bakery|Glim|Fixes|Overnight|BuildSize|OliveLV|Suites10|Christmas12|Screenshots|Review|Audit|Probe|Verify|Captures|Pass\d)",
    re.I,
)
ROUND_DIR = re.compile(r"^(?P<stem>.+?)(?:[_-][rR](?P<r>\d{1,2})|-(?P<d>\d{2}))$")
ROUND_FILE = re.compile(r"^(?P<stem>.+?)[_-][rR](?P<r>\d{1,2})$")
REF = re.compile(r'[^"\s\\<>|]*(?:\\\\[^"\s\\<>|]*)*\.(?:png|jpe?g|webp|exr|gif)', re.I)


def norm(p: str) -> str:
    return os.path.normcase(os.path.abspath(p))


def protected_files(project: str) -> set[str]:
    keep: set[str] = set()
    ledgers = list(glob.glob(os.path.join(project, "Design", "worlds", "*", "FINDINGS.jsonl")))
    steer = os.path.join(project, "STEER.jsonl")
    if os.path.isfile(steer):
        ledgers.append(steer)
    proj_name = os.path.basename(project)
    for led in ledgers:
        try:
            with open(led, encoding="utf-8", errors="ignore") as f:
                text = f.read()
        except OSError:
            continue
        for raw in REF.findall(text):
            ref = raw.replace("\\\\", "/").replace("\\", "/")
            if not ref:
                continue
            candidates = []
            if os.path.isabs(ref):
                candidates.append(ref)
            else:
                candidates.append(os.path.join(project, ref))
                # Handle occasional duplicated project prefix (e.g. BoothAssets/Design/...)
                if ref.lower().startswith(proj_name.lower() + "/"):
                    candidates.append(os.path.join(project, ref[len(proj_name) + 1:]))
            for path in candidates:
                for p in (glob.glob(path) if "*" in path else [path]):
                    keep.add(norm(p))
    return keep


def is_protected_file(path: str, keep: set[str]) -> bool:
    name = os.path.basename(path).lower()
    if name in PROTECTED_NAMES:
        return True
    ext = os.path.splitext(name)[1]
    if ext in SOURCE_EXTS:
        return True
    if norm(path) in keep:
        return True
    return False


def is_protected_subdir(rel_parts: tuple[str, ...]) -> bool:
    if not rel_parts:
        return False
    first = rel_parts[0].lower()
    if first in PROTECTED_DIRS:
        return True
    if first == "design" and len(rel_parts) >= 2 and rel_parts[1].lower() in PROTECTED_DESIGN_DIRS:
        return True
    return False


def round_key(name: str, is_dir: bool):
    stem, ext = (name, "/") if is_dir else os.path.splitext(name)
    m = (ROUND_DIR if is_dir else ROUND_FILE).match(stem)
    return ((m["stem"], ext.lower()), int(m["r"] or m["d"])) if m else (None, None)


def superseded(folder: str):
    groups: dict = {}
    try:
        with os.scandir(folder) as it:
            for e in it:
                key, n = round_key(e.name, e.is_dir(follow_symlinks=False))
                if key:
                    groups.setdefault(key, []).append((n, e))
    except OSError:
        return
    for members in groups.values():
        if len(members) > 1:
            members.sort(key=lambda t: t[0])
            yield from (e for _, e in members[:-1])


def sweep_dir(
    project: str,
    root_dir: str,
    keep: set[str],
    cutoff: float,
    dry_run: bool,
    only_disposable: bool = True,
) -> tuple[int, int, int]:
    """Delete matching files under root_dir older than cutoff, then prune empty dirs.

    Returns (files_deleted, bytes_deleted, dirs_deleted).
    """
    if not os.path.isdir(root_dir):
        return (0, 0, 0)
    n_files = n_bytes = n_dirs = 0
    for dp, dirs, files in os.walk(root_dir, topdown=False):
        rel = os.path.relpath(dp, project)
        parts = () if rel == "." else tuple(rel.split(os.sep))
        if is_protected_subdir(parts):
            continue
        for fn in files:
            fp = os.path.join(dp, fn)
            if is_protected_file(fp, keep):
                continue
            ext = os.path.splitext(fn)[1].lower()
            if only_disposable and ext not in DISPOSABLE_EXTS:
                continue
            try:
                st = os.stat(fp, follow_symlinks=False)
            except OSError:
                continue
            if st.st_mtime > cutoff:
                continue
            n_files += 1
            n_bytes += st.st_size
            if not dry_run:
                try:
                    os.remove(fp)
                except OSError:
                    n_files -= 1
                    n_bytes -= st.st_size
        # Prune empty directories (never remove project root itself)
        if dp != project:
            try:
                if not dry_run:
                    if not os.listdir(dp):
                        os.rmdir(dp)
                        n_dirs += 1
                else:
                    # Estimate empty dir in dry-run if no remaining children
                    pass
            except OSError:
                pass
    return (n_files, n_bytes, n_dirs)


def prune_empty_dirs(root_dir: str, dry_run: bool) -> int:
    if not os.path.isdir(root_dir):
        return 0
    removed = 0
    for dp, _, _ in os.walk(root_dir, topdown=False):
        try:
            if not os.listdir(dp):
                if not dry_run:
                    os.rmdir(dp)
                removed += 1
        except OSError:
            pass
    return removed


def sweep_legacy_superseded(project: str, base: str, keep: set[str], dry_run: bool) -> tuple[int, int]:
    """Immediately delete disposable files from superseded round folders/files under base."""
    if not os.path.isdir(base):
        return (0, 0)
    n_files = n_bytes = 0
    for dp, dirs, _ in os.walk(base):
        old = list(superseded(dp))
        old_dirs = {e.name for e in old if e.is_dir(follow_symlinks=False)}
        dirs[:] = [d for d in dirs if d not in old_dirs]
        for e in old:
            targets = []
            if e.is_file(follow_symlinks=False):
                targets.append(e.path)
            else:
                for sub_dp, _, sub_files in os.walk(e.path):
                    for f in sub_files:
                        targets.append(os.path.join(sub_dp, f))
            for fp in targets:
                if is_protected_file(fp, keep):
                    continue
                if os.path.splitext(fp)[1].lower() not in DISPOSABLE_EXTS:
                    continue
                try:
                    sz = os.path.getsize(fp)
                except OSError:
                    continue
                n_files += 1
                n_bytes += sz
                if not dry_run:
                    try:
                        os.remove(fp)
                    except OSError:
                        n_files -= 1
                        n_bytes -= sz
    return (n_files, n_bytes)


def run_project(
    project: str,
    *,
    purge: bool,
    include_dumps: bool,
    tmp_age_hours: float,
    legacy_age_hours: float,
    dry_run: bool,
) -> tuple[int, int, int]:
    project = os.path.abspath(project)
    keep = protected_files(project)
    now = time.time()
    total_f = total_b = total_d = 0

    # 1. Always sweep <project>/_tmp/ (disposable scratch root; all non-protected files older than cutoff)
    tmp_dir = os.path.join(project, "_tmp")
    if os.path.isdir(tmp_dir):
        f, b, d = sweep_dir(
            project, tmp_dir, keep, now - tmp_age_hours * 3600.0, dry_run, only_disposable=False
        )
        total_f += f; total_b += b; total_d += d

    # 2. Legacy Design/reviews and Design/_reviews
    legacy_cutoff = now - (tmp_age_hours if purge else legacy_age_hours) * 3600.0
    for rel in ("Design/reviews", "Design/_reviews"):
        base = os.path.join(project, rel)
        if not os.path.isdir(base):
            continue
        if not purge:
            sf, sb = sweep_legacy_superseded(project, base, keep, dry_run)
            total_f += sf; total_b += sb
        f, b, d = sweep_dir(project, base, keep, legacy_cutoff, dry_run, only_disposable=True)
        total_f += f; total_b += b; total_d += d
        total_d += prune_empty_dirs(base, dry_run)

    # 3. Purge mode: also sweep Captures, E2E, BlenderLogs, Recordings, Design/_scratch*
    if purge:
        purge_cutoff = now - tmp_age_hours * 3600.0
        extra_roots = [
            os.path.join(project, "Captures"),
            os.path.join(project, "E2E"),
            os.path.join(project, "BlenderLogs"),
            os.path.join(project, "Recordings"),
            *glob.glob(os.path.join(project, "Design", "_scratch*")),
        ]
        for r in extra_roots:
            if os.path.isdir(r):
                f, b, d = sweep_dir(project, r, keep, purge_cutoff, dry_run, only_disposable=True)
                total_f += f; total_b += b; total_d += d
                total_d += prune_empty_dirs(r, dry_run)

    # 4. --include-dumps: strip validation pics/logs/TSVs/reports from known legacy dump trees
    if purge and include_dumps:
        purge_cutoff = now - tmp_age_hours * 3600.0
        dump_roots = [
            os.path.join(project, "Design", "world"),
            os.path.join(project, "Design", "worlds"),
            os.path.join(project, "Source", "_LODs", "qa"),
        ]
        sa = os.path.join(project, "SourceAssets")
        if os.path.isdir(sa):
            for e in os.scandir(sa):
                if e.is_dir(follow_symlinks=False) and DUMP_DIR_RE.match(e.name):
                    dump_roots.append(e.path)
        for r in dump_roots:
            if os.path.isdir(r):
                f, b, d = sweep_dir(project, r, keep, purge_cutoff, dry_run, only_disposable=True)
                total_f += f; total_b += b; total_d += d
                total_d += prune_empty_dirs(r, dry_run)

    return (total_f, total_b, total_d)


def main() -> int:
    ap = argparse.ArgumentParser(description="Sweep disposable agent scratch, reviews and empty dirs.")
    ap.add_argument("--project", default=".", help="Unity project directory (default: cwd)")
    ap.add_argument("--purge", action="store_true", help="Full purge across scratch/review/capture dirs")
    ap.add_argument("--include-dumps", action="store_true", help="With --purge, also clean legacy validation dump trees")
    ap.add_argument("--max-age-hours", type=float, default=None, help="Override age cutoff in hours (default: 24 for _tmp/purge)")
    ap.add_argument("--tmp-age-hours", type=float, default=24.0, help="Delete _tmp/ files older than N hours (default: 24)")
    ap.add_argument("--legacy-age-hours", type=float, default=72.0, help="In hook mode, delete legacy Design/reviews files older than N hours (default: 72)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    tmp_age = a.max_age_hours if a.max_age_hours is not None else a.tmp_age_hours
    f, b, d = run_project(
        a.project,
        purge=a.purge,
        include_dumps=a.include_dumps,
        tmp_age_hours=tmp_age,
        legacy_age_hours=a.legacy_age_hours,
        dry_run=a.dry_run,
    )
    if f or d:
        verb = "would delete" if a.dry_run else "deleted"
        print(
            f"prune_reviews: {verb} {f} files ({b / 2**30:.2f} GB) and {d} empty dirs in {os.path.basename(os.path.abspath(a.project))}",
            file=sys.stderr,
        )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # a failed prune must never block a commit
        print(f"prune_reviews: skipped ({e})", file=sys.stderr)
        sys.exit(0)
