"""Delete superseded review rounds' images; keep the latest round of every review.

Runs from a world repo's git pre-commit hook (cwd = project root) or by hand:
  python .omp/scripts/prune_reviews.py [--project <dir>] [--dry-run]

Scope: <project>/Design/reviews and <project>/Design/_reviews, recursively. At every folder level,
sibling entries whose names differ only by a round suffix form one review: `_r2` / `-r2` / `_R2`
on folders and files, `-02` (dash, two digits) on folders only, so numbered shots (`view_01.png`)
are never read as rounds. Every entry but the highest round loses its images
(png/jpg/jpeg/webp/exr/bmp/tga/mp4).
Never deleted: reports and data (.md/.json/.tsv/...), the latest round, images that a findings
ledger (Design/worlds/*/FINDINGS.jsonl) points to. Always exits 0 so it never blocks a commit.
"""
import argparse, glob, os, re, sys

IMG = {".png", ".jpg", ".jpeg", ".webp", ".exr", ".bmp", ".tga", ".mp4"}
ROUND_DIR = re.compile(r"^(?P<stem>.+?)(?:[_-][rR](?P<r>\d{1,2})|-(?P<d>\d{2}))$")
ROUND_FILE = re.compile(r"^(?P<stem>.+?)[_-][rR](?P<r>\d{1,2})$")
REF = re.compile(r'[^"\s\\]*(?:\\\\[^"\s\\]*)*\.(?:png|jpe?g|webp)', re.I)


def protected_images(project):
    keep = set()
    for led in glob.glob(os.path.join(project, "Design", "worlds", "*", "FINDINGS.jsonl")):
        with open(led, encoding="utf-8", errors="ignore") as f:
            text = f.read()
        for ref in REF.findall(text):
            ref = ref.replace("\\\\", "/")
            path = ref if os.path.isabs(ref) else os.path.join(project, ref)
            for p in glob.glob(path) if "*" in path else [path]:
                keep.add(os.path.normcase(os.path.abspath(p)))
    return keep


def round_key(name, is_dir):
    stem, ext = (name, "/") if is_dir else os.path.splitext(name)
    m = (ROUND_DIR if is_dir else ROUND_FILE).match(stem)
    return ((m["stem"], ext.lower()), int(m["r"] or m["d"])) if m else (None, None)


def superseded(folder):
    """Entries of `folder` that belong to an older round of a review."""
    groups = {}
    with os.scandir(folder) as it:
        for e in it:
            key, n = round_key(e.name, e.is_dir())
            if key:
                groups.setdefault(key, []).append((n, e))
    for members in groups.values():
        if len(members) > 1:
            members.sort(key=lambda t: t[0])
            yield from (e for _, e in members[:-1])


def images_under(entry):
    if entry.is_file():
        if os.path.splitext(entry.name)[1].lower() in IMG:
            yield entry.path
        return
    for dp, _, files in os.walk(entry.path):
        for f in files:
            if os.path.splitext(f)[1].lower() in IMG:
                yield os.path.join(dp, f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=".")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    project = os.path.abspath(a.project)
    keep = protected_images(project)
    n = size = 0
    for root in ("Design/reviews", "Design/_reviews"):
        base = os.path.join(project, root)
        if not os.path.isdir(base):
            continue
        for dp, dirs, _ in os.walk(base):
            old = list(superseded(dp))
            old_dirs = {e.name for e in old if e.is_dir()}
            dirs[:] = [d for d in dirs if d not in old_dirs]  # already handled whole
            for e in old:
                for p in images_under(e):
                    if os.path.normcase(os.path.abspath(p)) in keep:
                        continue
                    size += os.path.getsize(p)
                    n += 1
                    if not a.dry_run:
                        os.remove(p)
    if n:
        verb = "would delete" if a.dry_run else "deleted"
        print(f"prune_reviews: {verb} {n} superseded review images ({size / 2**30:.2f} GB)", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # a failed prune must never block a commit
        print(f"prune_reviews: skipped ({e})", file=sys.stderr)
    sys.exit(0)
