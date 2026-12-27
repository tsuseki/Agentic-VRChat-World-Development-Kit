#!/usr/bin/env python3
"""Model gate registry: which model files have an asset-reviewer SHIP IT.

Registry: <project>/Design/assets_reviewed.tsv
Columns:  model, file, sha256, verdict, score, round, date
Key:      sha256 (one model per file). The newest row for a sha256 counts. A file that changed
          has a new sha256 and therefore no row: it is unreviewed.

  asset_gate.py sha <file>...
  asset_gate.py sidecar <file>...                      validate <stem>.model.json beside each file
  asset_gate.py check --project <p> <file>...          exit 0 only when every file has a valid
                                                       sidecar and a SHIP IT row for its sha256
  asset_gate.py check --project <p> --list paths.txt   same, one path per line
  asset_gate.py add --project <p> --model M --file F --verdict "SHIP IT" --score 8 --round 1
  asset_gate.py exempt --project <p> --model M --file F --class box --reason "one plain unit cube"
                                                       record a file the model gate does not judge:
                                                       box (the finished object is one plain box) or
                                                       face-graphic (zero-thickness icon or label sheet);
                                                       any file type, no sidecar needed
  asset_gate.py list --project <p> [--open]
  asset_gate.py sheet <views dir> --out sheet.png [--cols 4] [--title "Model r1"]

`add` and `exempt` are run by the asset-reviewer only. Everyone else runs `sidecar` and `check`.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import sys
from pathlib import Path

COLUMNS = ["model", "file", "sha256", "verdict", "score", "round", "date"]
VERDICTS = ("SHIP IT", "MINOR FIXES", "NEEDS WORK")
FRONTS = ("+Z", "-Z", "+X", "-X", "none")
PIVOTS = ("base", "mount", "hang", "center", "island_origin", "host_pivot")
MODEL_EXT = (".fbx", ".glb", ".gltf", ".obj")
EXEMPT_CLASSES = ("box", "face-graphic")


def passes(row: dict) -> bool:
    return row["verdict"] == "SHIP IT" or row["verdict"].startswith("EXEMPT ")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def registry_path(project: str) -> Path:
    return Path(project) / "Design" / "assets_reviewed.tsv"


def read_rows(project: str) -> list[dict]:
    p = registry_path(project)
    if not p.is_file():
        return []
    with open(p, newline="", encoding="utf-8") as f:
        return [r for r in csv.DictReader(f, delimiter="\t") if r.get("sha256")]


def latest(rows: list[dict]) -> dict[str, dict]:
    """Newest row per sha256: later lines win."""
    return {r["sha256"]: r for r in rows}


def cmd_sha(args) -> int:
    for f in args.files:
        print(f"{sha256(Path(f))}\t{f}")
    return 0


def sidecar_path(model_file: Path) -> Path:
    return model_file.with_name(model_file.stem + ".model.json")


def validate_sidecar(model_file: Path) -> list[str]:
    """Return the list of problems; empty means the sidecar is complete."""
    sc = sidecar_path(model_file)
    if not sc.is_file():
        return [f"missing sidecar {sc.name}"]
    try:
        d = json.loads(sc.read_text(encoding="utf-8"))
    except (ValueError, OSError) as e:
        return [f"{sc.name}: not readable JSON ({e})"]
    errs: list[str] = []

    def num_list(v, n):
        return isinstance(v, list) and len(v) == n and all(
            isinstance(x, (int, float)) and not isinstance(x, bool) for x in v)

    if d.get("front") not in FRONTS:
        errs.append(f"front: must be one of {', '.join(FRONTS)}")
    if not num_list(d.get("real_size_m"), 3) or min(d.get("real_size_m") or [0]) <= 0:
        errs.append("real_size_m: needs [w, d, h] in metres, all > 0")
    sf = d.get("size_factor", 1.0)
    if not isinstance(sf, (int, float)) or isinstance(sf, bool) or not 0.1 <= sf <= 1.0:
        errs.append("size_factor: file size / real size, 0.1 to 1.0 (1.0 when omitted)")
    if d.get("pivot", "base") not in PIVOTS:
        errs.append(f"pivot: must be one of {', '.join(PIVOTS)}")
    mv = d.get("min_view_m", 0.5)
    if not isinstance(mv, (int, float)) or isinstance(mv, bool) or mv < 0.5:
        errs.append("min_view_m: metres, 0.5 or more (0.5 when omitted)")
    elif mv > 0.5 and not d.get("min_view_reason"):
        errs.append("min_view_reason: required when min_view_m is above 0.5")
    joints = d.get("joints")
    if not isinstance(joints, list):
        errs.append("joints: list required (empty when the model attaches to nothing)")
        joints = []
    seen = set()
    for i, j in enumerate(joints):
        tag = f"joints[{i}]"
        if not isinstance(j, dict):
            errs.append(f"{tag}: object required")
            continue
        name = j.get("name")
        if not isinstance(name, str) or not name or not name.replace("_", "").isalnum():
            errs.append(f"{tag}.name: letters, digits and _ only")
        elif name in seen:
            errs.append(f"{tag}.name: {name!r} used twice")
        seen.add(name)
        if not num_list(j.get("point"), 3):
            errs.append(f"{tag}.point: needs [x, y, z]")
        if not isinstance(j.get("attaches_to"), str) or not j.get("attaches_to"):
            errs.append(f"{tag}.attaches_to: say what it attaches to")
        for key, default in (("max_gap_m", 0.002), ("embed_m", 0.02)):
            v = j.get(key, default)
            if not isinstance(v, (int, float)) or isinstance(v, bool) or v < 0:
                errs.append(f"{tag}.{key}: metres, 0 or more")
    return errs


def cmd_sidecar(args) -> int:
    bad = 0
    for a in args.files:
        errs = validate_sidecar(Path(a))
        bad += bool(errs)
        print(f"{'BAD' if errs else 'OK'}\t{sidecar_path(Path(a))}" + "".join(f"\n  - {e}" for e in errs))
    return 1 if bad else 0


def cmd_check(args) -> int:
    targets = list(args.files)
    if args.list:
        targets += [ln.strip() for ln in Path(args.list).read_text(encoding="utf-8").splitlines()
                    if ln.strip() and not ln.startswith("#")]
    if not targets:
        print("check: no files given", file=sys.stderr)
        return 2
    rows = latest(read_rows(args.project))
    blocked = 0
    for t in targets:
        f = Path(t)
        if not f.is_file() and (Path(args.project) / f).is_file():
            f = Path(args.project) / f
        if not f.is_file():
            why, digest = "file not found", "-"
        else:
            digest = sha256(f)
            row = rows.get(digest)
            if not row:
                why = "no row: unreviewed"
            elif row["verdict"].startswith("EXEMPT "):
                print(f"OK\t{t}\t{digest}\t{row['verdict']} ({row['model']})")
                continue
            elif row["verdict"] != "SHIP IT":
                why = f"{row['model']} r{row['round']} {row['verdict']}"
            elif errs := validate_sidecar(f):
                why = "sidecar: " + "; ".join(errs)
            else:
                print(f"OK\t{t}\t{digest}\tSHIP IT ({row['model']} r{row['round']} {row['score']}/10)")
                continue
        blocked += 1
        print(f"BLOCKED\t{t}\t{digest}\t{why}")
    print(f"ASSET_GATE files={len(targets)} blocked={blocked} " + ("FAIL" if blocked else "PASS"))
    return 1 if blocked else 0


def cmd_add(args) -> int:
    f = Path(args.file)
    if not f.is_file():
        raise SystemExit(f"file not found: {f}")
    if f.suffix.lower() not in MODEL_EXT:
        raise SystemExit(f"not a model file ({', '.join(MODEL_EXT)}): {f.name}")
    if args.verdict not in VERDICTS:
        raise SystemExit(f"verdict must be one of: {', '.join(VERDICTS)}")
    if not 0 <= args.score <= 10:
        raise SystemExit("score must be 0-10")
    if args.verdict == "SHIP IT" and args.score < 8:
        raise SystemExit("SHIP IT needs a score of 8 or more; name what holds it back as findings")
    if args.round < 1:
        raise SystemExit("round starts at 1")
    project = Path(args.project).resolve()
    try:
        shown = f.resolve().relative_to(project).as_posix()
    except ValueError:
        shown = f.resolve().as_posix()
    row = {
        "model": args.model, "file": shown, "sha256": sha256(f), "verdict": args.verdict,
        "score": f"{args.score:g}", "round": str(args.round),
        "date": args.date or datetime.date.today().isoformat(),
    }
    append_row(args.project, row)
    return 0


def append_row(project: str, row: dict) -> None:
    p = registry_path(project)
    p.parent.mkdir(parents=True, exist_ok=True)
    new = not p.is_file() or p.stat().st_size == 0
    with open(p, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, COLUMNS, delimiter="\t", lineterminator="\n")
        if new:
            w.writeheader()
        w.writerow(row)
    print("\t".join(row[c] for c in COLUMNS))


def cmd_exempt(args) -> int:
    f = Path(args.file)
    if not f.is_file():
        raise SystemExit(f"file not found: {f}")
    reason = " ".join(args.reason.split())
    if not reason:
        raise SystemExit("reason required: say why the file is a plain box or a flat face graphic")
    project = Path(args.project).resolve()
    try:
        shown = f.resolve().relative_to(project).as_posix()
    except ValueError:
        shown = f.resolve().as_posix()
    append_row(args.project, {
        "model": args.model, "file": shown, "sha256": sha256(f),
        "verdict": f"EXEMPT {args.cls}: {reason}", "score": "-", "round": "-",
        "date": args.date or datetime.date.today().isoformat(),
    })
    return 0


def cmd_list(args) -> int:
    rows = list(latest(read_rows(args.project)).values())
    if args.open:
        rows = [r for r in rows if not passes(r)]
    print("\t".join(COLUMNS))
    for r in rows:
        print("\t".join(r.get(c, "") for c in COLUMNS))
    n_open = sum(not passes(r) for r in rows)
    print(f"ASSET_GATE models={len(rows)} not_ship_it={n_open}")
    return 0


def cmd_sheet(args) -> int:
    from PIL import Image, ImageDraw

    views = sorted(Path(args.views).glob("*.png"))
    if not views:
        raise SystemExit(f"no PNG in {args.views}")
    cell, cap, head = args.cell, 22, 30 if args.title else 0
    cols = max(1, args.cols)
    n_rows = (len(views) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, head + n_rows * (cell + cap)), (24, 24, 24))
    draw = ImageDraw.Draw(sheet)
    if args.title:
        draw.text((8, 8), args.title, fill=(255, 255, 255))
    for i, v in enumerate(views):
        im = Image.open(v).convert("RGBA")
        im.thumbnail((cell, cell))
        tile = Image.new("RGBA", im.size, (40, 40, 40, 255))
        tile.alpha_composite(im)
        x = (i % cols) * cell
        y = head + (i // cols) * (cell + cap)
        sheet.paste(tile.convert("RGB"), (x + (cell - im.width) // 2, y + (cell - im.height) // 2))
        draw.text((x + 6, y + cell + 4), v.stem, fill=(230, 230, 230))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(f"SHEET {out} views={len(views)}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("sha")
    p.add_argument("files", nargs="+")
    p = sub.add_parser("sidecar")
    p.add_argument("files", nargs="+")
    p = sub.add_parser("check")
    p.add_argument("--project", required=True)
    p.add_argument("--list")
    p.add_argument("files", nargs="*")
    p = sub.add_parser("add")
    p.add_argument("--project", required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--file", required=True)
    p.add_argument("--verdict", required=True)
    p.add_argument("--score", type=float, required=True)
    p.add_argument("--round", type=int, required=True)
    p.add_argument("--date")
    p = sub.add_parser("exempt")
    p.add_argument("--project", required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--file", required=True)
    p.add_argument("--class", dest="cls", required=True, choices=EXEMPT_CLASSES)
    p.add_argument("--reason", required=True)
    p.add_argument("--date")
    p = sub.add_parser("list")
    p.add_argument("--project", required=True)
    p.add_argument("--open", action="store_true")
    p = sub.add_parser("sheet")
    p.add_argument("views")
    p.add_argument("--out", required=True)
    p.add_argument("--cols", type=int, default=4)
    p.add_argument("--cell", type=int, default=400)
    p.add_argument("--title")
    args = ap.parse_args(argv)
    return {"sha": cmd_sha, "sidecar": cmd_sidecar, "check": cmd_check, "add": cmd_add,
            "exempt": cmd_exempt, "list": cmd_list, "sheet": cmd_sheet}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
