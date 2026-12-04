#!/usr/bin/env python3
"""Fingerprint a project's baked lighting files before a bake and compare after it.

    python .omp/scripts/bake_fingerprint.py snapshot <project> <out.json> [--root DIR ...]
                                            [--watch CATEGORY=GLOB ...]
    python .omp/scripts/bake_fingerprint.py compare <before.json> <after.json>
                                            [--scope GLOB ...] [--selected] [--atlas-tol 0.10]

File-only and read-only on the project (no editor). It answers what a bake rewrote: which lightmaps,
the Bakery volume textures, the Light Volume atlas (size and dimensions), the light-probe asset, the
reflection probes. Flags (exit 1 when any is raised; they locate, a look at the frames decides):

    LV_ATLAS_SIZE     atlas bytes or dimensions changed by more than --atlas-tol
    VOLUME_CHANGED    --selected: a Bakery volume texture or the atlas changed (a partial bake must not)
    PROBES_CHANGED    --selected: the light-probe asset changed
    OUT_OF_SCOPE      --scope: a lightmap file outside the baked groups changed, appeared or vanished
    LIGHTMAP_COUNT    the number of lightmap files changed
    REFLECTION_STALE  a reflection-probe file is older than the newest lightmap
    NO_CHANGE         no lightmap file changed: the bake wrote nothing, or it writes somewhere unwatched
    NO_FILES          a category has no files: add --watch CATEGORY=GLOB so the check can see it

Categories and their default file-name patterns are in PATTERNS below; --watch adds a glob (matched
against the file name and against the path relative to the project, case-insensitive). --root limits
the scan to the world's own folders (relative to the project; default Assets): asset packs ship demo
scenes with lightmaps and probes of their own, which otherwise show up as stale reflection probes.
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import re
import sys
from pathlib import Path

PATTERNS: dict[str, list[str]] = {
    "lightmap": ["*_final.hdr", "*_final.exr", "*_dir.tga", "*_dir.png", "*_L1[xyz].hdr",
                 "Lightmap-*_comp_*.exr", "Lightmap-*_comp_*.png"],
    "bakery_volume": ["*Bakery Volume - *.asset"],
    "lv_atlas": ["LightVolumeAtlas*.asset"],
    "light_probes": ["*_probes.asset", "LightingData.asset"],
    "reflection_probe": ["ReflectionProbe-*.exr"],
}
EXCLUDE = ["*/Bakery/examples/*", "*~/*"]
DIM = re.compile(rb"m_(Width|Height|Depth): (\d+)")


def category(rel: str, patterns: dict[str, list[str]]) -> str | None:
    low, name = rel.lower(), rel.rsplit("/", 1)[-1].lower()
    if any(fnmatch.fnmatchcase(low, x.lower()) for x in EXCLUDE):
        return None
    for cat, globs in patterns.items():
        if any(fnmatch.fnmatchcase(name, g.lower()) or fnmatch.fnmatchcase(low, g.lower()) for g in globs):
            return cat
    return None


def fingerprint(path: Path, cat: str) -> dict:
    h = hashlib.blake2b(digest_size=16)
    head = b""
    with path.open("rb") as f:
        while chunk := f.read(1 << 20):
            if not head:
                head = chunk[:65536]
            h.update(chunk)
    st = path.stat()
    rec = {"category": cat, "size": st.st_size, "mtime": st.st_mtime, "hash": h.hexdigest()}
    if cat == "lv_atlas":  # a text-serialized Texture3D carries its dimensions near the top
        dims = {k.decode().lower(): int(v) for k, v in DIM.findall(head)}
        if {"width", "height", "depth"} <= dims.keys():
            rec["dims"] = [dims["width"], dims["height"], dims["depth"]]
    return rec


def snapshot(a: argparse.Namespace) -> int:
    project = Path(a.project).resolve()
    roots = [project / r for r in (a.root or ["Assets"])]
    missing = [str(r) for r in roots if not r.is_dir()]
    if missing:
        print(f"bake_fingerprint: no such folder: {', '.join(missing)}", file=sys.stderr)
        return 2
    patterns = {k: list(v) for k, v in PATTERNS.items()}
    for item in a.watch:
        cat, _, glob = item.partition("=")
        if not glob:
            print(f"bake_fingerprint: --watch wants CATEGORY=GLOB, got {item!r}", file=sys.stderr)
            return 2
        patterns.setdefault(cat, []).append(glob)
    files: dict[str, dict] = {}
    for path in (p for root in roots for p in root.rglob("*")):
        if path.suffix == ".meta" or not path.is_file():
            continue
        rel = path.relative_to(project).as_posix()
        cat = category(rel, patterns)
        if cat:
            files[rel] = fingerprint(path, cat)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps({"project": project.name, "files": files}, indent=1), encoding="utf-8")
    for cat in patterns:
        rows = [r for r in files.values() if r["category"] == cat]
        print(f"{cat}: {len(rows)} files, {sum(r['size'] for r in rows) / 1e6:.1f} MB"
              + ("" if rows else f"  NO_FILES (add --watch {cat}=<glob>)"))
    print(f"SNAPSHOT files={len(files)} -> {a.out}")
    return 0


def mb(n: int) -> str:
    return f"{n / 1e6:.1f} MB"


def compare(a: argparse.Namespace) -> int:
    before = json.loads(Path(a.before).read_text(encoding="utf-8"))["files"]
    after = json.loads(Path(a.after).read_text(encoding="utf-8"))["files"]
    cats = sorted({r["category"] for r in list(before.values()) + list(after.values())} | set(PATTERNS))
    flags: list[str] = []
    diff: dict[str, dict[str, list[str]]] = {}
    for cat in cats:
        b = {p for p, r in before.items() if r["category"] == cat}
        n = {p for p, r in after.items() if r["category"] == cat}
        d = {"added": sorted(n - b), "removed": sorted(b - n),
             "changed": sorted(p for p in b & n if before[p]["hash"] != after[p]["hash"]),
             "same": sorted(p for p in b & n if before[p]["hash"] == after[p]["hash"])}
        diff[cat] = d
        size_b, size_n = sum(before[p]["size"] for p in b), sum(after[p]["size"] for p in n)
        print(f"{cat}: same={len(d['same'])} changed={len(d['changed'])} added={len(d['added'])} "
              f"removed={len(d['removed'])}  {mb(size_b)} -> {mb(size_n)}")
        for kind in ("changed", "added", "removed"):
            for p in d[kind]:
                print(f"  {kind}: {p}")
        if not n and cat in PATTERNS:
            flags.append(f"NO_FILES {cat}: nothing watched, add --watch {cat}=<glob> to both snapshots")

    def touched(cat: str) -> list[str]:
        d = diff[cat]
        return d["changed"] + d["added"] + d["removed"]

    b_atlas = sum(r["size"] for r in before.values() if r["category"] == "lv_atlas")
    n_atlas = sum(r["size"] for r in after.values() if r["category"] == "lv_atlas")
    if b_atlas and abs(n_atlas / b_atlas - 1) > a.atlas_tol:
        flags.append(f"LV_ATLAS_SIZE {mb(b_atlas)} -> {mb(n_atlas)} (x{n_atlas / b_atlas:.2f}): "
                     "name the volumes added, removed or resized, or restore the atlas")
    for p in diff["lv_atlas"]["changed"]:
        db, dn = before[p].get("dims"), after[p].get("dims")
        if db and dn and db != dn:
            vb, vn = db[0] * db[1] * db[2], dn[0] * dn[1] * dn[2]
            if abs(vn / vb - 1) > a.atlas_tol:
                flags.append(f"LV_ATLAS_SIZE {p}: {'x'.join(map(str, db))} -> {'x'.join(map(str, dn))} voxels x{vn / vb:.2f}")
    if a.selected:
        for p in touched("bakery_volume") + touched("lv_atlas"):
            flags.append(f"VOLUME_CHANGED {p}: a partial bake must leave volumes and atlas byte-identical; restore from the last full Render")
        for p in touched("light_probes"):
            flags.append(f"PROBES_CHANGED {p}: restore it, or say that the probes were re-rendered on purpose")
    if a.scope:
        globs = [g.lower() for g in a.scope]
        for p in touched("lightmap"):
            low, name = p.lower(), p.rsplit("/", 1)[-1].lower()
            if not any(fnmatch.fnmatchcase(name, g) or fnmatch.fnmatchcase(low, g) for g in globs):
                flags.append(f"OUT_OF_SCOPE {p}: a lightmap outside the baked groups changed")
    lm = diff["lightmap"]
    if lm["added"] or lm["removed"]:
        flags.append(f"LIGHTMAP_COUNT +{len(lm['added'])} -{len(lm['removed'])}: an atlas appeared or vanished; check the bindings")
    if not touched("lightmap"):
        flags.append("NO_CHANGE lightmap: no lightmap file changed between the snapshots")
    else:
        newest = max(after[p]["mtime"] for p in after if after[p]["category"] == "lightmap")
        for p, r in sorted(after.items()):
            if r["category"] == "reflection_probe" and r["mtime"] < newest:
                flags.append(f"REFLECTION_STALE {p}: older than the newest lightmap")
    for f in flags:
        print("FLAG " + f)
    print(f"BAKEFP lightmaps_changed={len(touched('lightmap'))} volumes_changed={len(touched('bakery_volume'))} "
          f"atlas={mb(b_atlas)}->{mb(n_atlas)} probes_changed={len(touched('light_probes'))} "
          f"FLAGS={len(flags)} COMPLETE")
    return 1 if flags else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("snapshot", help="record the baked lighting files of a project")
    s.add_argument("project")
    s.add_argument("out")
    s.add_argument("--root", action="append", default=[], metavar="DIR",
                   help="folder to scan, relative to the project (repeatable; default Assets)")
    s.add_argument("--watch", action="append", default=[], metavar="CATEGORY=GLOB")
    s.set_defaults(fn=snapshot)
    c = sub.add_parser("compare", help="compare two snapshots and raise flags")
    c.add_argument("before")
    c.add_argument("after")
    c.add_argument("--scope", action="append", default=[], metavar="GLOB",
                   help="lightmap files the bake was meant to rewrite (repeatable)")
    c.add_argument("--selected", action="store_true",
                   help="partial bake: volumes, atlas and light probes must stay byte-identical")
    c.add_argument("--atlas-tol", type=float, default=0.10, help="allowed relative change of the Light Volume atlas")
    c.set_defaults(fn=compare)
    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
