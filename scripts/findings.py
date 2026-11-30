#!/usr/bin/env python3
"""Findings ledger: every defect the user points out in a world is a permanent case that each review round re-shoots.

Ledger: <project>/Design/worlds/<World>/FINDINGS.jsonl, one JSON record per line, append-only; written only by this
script. The user's screenshot is copied to <project>/Design/worlds/<World>/findings/<id>_<name>.

Case fields
  id          F-001 ...
  when        "YYYY-MM-DD HH:MM" local
  said        the user's exact words, verbatim
  screenshot  his screenshot (project-relative copy); source = where it was copied from
  pose        {"pos": [x,y,z], "rot": [x,y,z], "fov": f} of the camera that reproduces his view (Unity world position,
              euler degrees, vertical fov), or "unknown" until someone reproduces it
  targets     scene objects the case is about
  area        world area or review scope it belongs to (as named in WORLD.md)
  class       one of CLASSES
  decision    id of the linked decision record (steer.py), if any
  status      open -> fixed-unverified (--note what changed) -> verified (--reviewer, --round; reviewers only)
              fixed-unverified | verified -> reopened (--note what was seen) -> fixed-unverified ...

Commands
  add     --said "..." [--said "..."] [--screenshot p] [--pos x,y,z --rot x,y,z [--fov f]] [--target T ...]
          [--area A] [--class c] [--decision S-0123] [--when "..."]
  list    [--status s] [--open] [--area A] [--class c] [--target T] [--id F-001 ...] [--json]
  set     ID [--status s] [--reviewer r --round N] [--note "..."] [--pos .. --rot .. [--fov f]] [--screenshot p]
          [--target T ...] [--area A] [--class c] [--decision S] [--ref r]
  shots   [filters as list] [--w 1600] [--out file.json]   WorldCapture shots JSON, one shot per case with a pose
  sheet   --now DIR [filters as list] [--out file]         user-vs-now pairs; DIR holds the captures <id>.png
                                                            (PNG pages with Pillow, else one HTML file)
Run from the project folder or pass --project. --world is the folder name under Design/worlds/.
"""
import argparse, datetime, json, math, pathlib, shutil, sys

CLASSES = ["mesh", "model", "contact", "facing", "joint", "particles", "effect", "mover", "lighting", "material",
           "scale", "collider", "interaction", "layout", "audio", "other"]
STATUSES = ["open", "fixed-unverified", "verified", "reopened"]
FROM = {"fixed-unverified": {"open", "reopened"}, "verified": {"fixed-unverified", "verified"},
        "reopened": {"fixed-unverified", "verified"}}
FIELDS = ("status", "pose", "screenshot", "source", "targets", "area", "class", "decision")


def stamp():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def load(f):
    if not f.exists():
        return []
    return [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]


def append(f, rec):
    f.parent.mkdir(parents=True, exist_ok=True)
    with f.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


def merged(recs):
    """Updates fold into their case; every update stays in the case's `history`."""
    by = {r["id"]: dict(r, history=[]) for r in recs if r.get("kind") == "case"}
    for r in recs:
        if r.get("kind") == "update" and r.get("target") in by:
            c = by[r["target"]]
            c.update({k: r[k] for k in FIELDS if k in r})
            c["history"].append({k: v for k, v in r.items() if k not in ("kind", "target")})
    return list(by.values())


def vec(text, what):
    try:
        v = [float(x) for x in text.split(",")]
    except ValueError:
        v = []
    if len(v) != 3:
        sys.exit(f"--{what} must be x,y,z")
    return v


def pose_of(args):
    if args.pos is None and args.rot is None:
        if args.fov is not None:
            sys.exit("--fov needs --pos and --rot")
        return None
    if args.pos is None or args.rot is None:
        sys.exit("a pose needs both --pos and --rot")
    return {"pos": vec(args.pos, "pos"), "rot": vec(args.rot, "rot"), "fov": args.fov or 60.0}


def keep_shot(root, world_dir, cid, src):
    """Copies the user's screenshot next to the ledger; returns (project-relative copy, source as given)."""
    s = pathlib.Path(src)
    s = (s if s.is_absolute() else root / s).resolve()
    if not s.is_file():
        sys.exit(f"screenshot not found: {s}")
    dest = world_dir / "findings"
    if dest.resolve() in s.parents:
        return s.relative_to(root).as_posix(), src
    dest.mkdir(parents=True, exist_ok=True)
    d = dest / f"{cid}_{s.name}"
    shutil.copy2(s, d)
    return d.relative_to(root).as_posix(), src


def has_pose(c):
    return isinstance(c.get("pose"), dict)


def line(c):
    bits = [c.get("class") or "no class", c.get("area") or "no area", "pose ok" if has_pose(c) else "pose unknown"]
    if c.get("decision"):
        bits.append(c["decision"])
    out = [f"{c['id']} [{c['status']}] " + " · ".join(bits)]
    if c.get("targets"):
        out.append("  targets: " + ", ".join(c["targets"]))
    out.append("  said: " + " / ".join(f"“{s}”" for s in c["said"]))
    if c.get("screenshot"):
        out.append("  screenshot: " + c["screenshot"])
    for h in c["history"]:
        if "status" in h or h.get("note"):
            rnd = f" r{h['round']}" if h.get("round") else ""
            who = f" by {h['reviewer']}{rnd}" if h.get("reviewer") else ""
            note = f": {h['note']}" if h.get("note") else ""
            out.append(f"  {h['when']} {h.get('status', 'note')}{who}{note}")
    return "\n".join(out)


def select(cases, args):
    sel = cases
    if args.id:
        unknown = [i for i in args.id if i not in {c["id"] for c in cases}]
        if unknown:
            sys.exit(f"unknown id {unknown}")
        sel = [c for c in sel if c["id"] in args.id]
    if args.status:
        sel = [c for c in sel if c["status"] == args.status]
    if args.open:
        sel = [c for c in sel if c["status"] != "verified"]
    if args.area:
        sel = [c for c in sel if (c.get("area") or "").lower() == args.area.lower()]
    if args.cls:
        sel = [c for c in sel if c.get("class") == args.cls]
    if args.target:
        sel = [c for c in sel if any(args.target.lower() in t.lower() for t in c.get("targets", []))]
    return sel


def shots(cases, root, width):
    """WorldCapture shots: Unity euler (pitch x, yaw y) to a look point 10 m ahead; roll can not be reproduced."""
    out = []
    for c in cases:
        if not has_pose(c):
            print(f"no pose, not shot: {c['id']}", file=sys.stderr)
            continue
        p, (rx, ry, rz), h = c["pose"]["pos"], c["pose"]["rot"], round(width * 9 / 16)
        if abs((rz + 180) % 360 - 180) > 1:
            print(f"{c['id']}: roll {rz:g} deg ignored", file=sys.stderr)
        x, y = math.radians(rx), math.radians(ry)
        fwd = [math.cos(x) * math.sin(y), -math.sin(x), math.cos(x) * math.cos(y)]
        size = image_size(root / c["screenshot"]) if c.get("screenshot") else None
        if size:
            h = round(width * size[1] / size[0])
        out.append({"name": c["id"], "pos": p, "look": [round(p[i] + fwd[i] * 10, 4) for i in range(3)],
                    "fov": c["pose"]["fov"], "w": width, "h": h})
    return out


def image_size(path):
    try:
        from PIL import Image
        with Image.open(path) as im:
            return im.size
    except Exception:
        return None


def caption(c):
    said = " / ".join(c["said"])
    return f"{c['id']} [{c['status']}] {c.get('class') or ''} {c.get('area') or ''}: {said}"


def sheet(cases, root, now, out):
    pairs = [(c, root / c["screenshot"] if c.get("screenshot") else None, now / f"{c['id']}.png") for c in cases]
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        out = out.with_suffix(".html")
        rows = []
        for c, user, cur in pairs:
            cells = "".join(f'<td><img src="{p.resolve().as_uri()}" width="800"></td>' if p and p.is_file()
                            else f"<td>{label}</td>" for p, label in ((user, "no user screenshot"), (cur, "no capture")))
            text = caption(c).replace("&", "&amp;").replace("<", "&lt;")
            rows.append(f"<tr><td colspan=2><b>{text}</b></td></tr><tr>{cells}</tr>")
        out.write_text("<meta charset=utf-8><table><tr><th>user</th><th>now</th></tr>" + "".join(rows) + "</table>",
                       encoding="utf-8")
        return [out]
    W, H, CAP, PER = 800, 450, 44, 4
    files = []
    for page in range(0, len(pairs), PER):
        chunk = pairs[page:page + PER]
        img = Image.new("RGB", (W * 2, (H + CAP) * len(chunk)), (24, 24, 24))
        draw = ImageDraw.Draw(img)
        for i, (c, user, cur) in enumerate(chunk):
            y = i * (H + CAP)
            draw.text((6, y + 4), caption(c)[:250], fill=(255, 255, 255))
            draw.text((6, y + 24), "left: user    right: now", fill=(160, 160, 160))
            for col, (p, label) in enumerate(((user, "no user screenshot"), (cur, "no capture"))):
                if p and p.is_file():
                    with Image.open(p) as im:
                        im = im.convert("RGB")
                        im.thumbnail((W, H))
                        img.paste(im, (col * W + (W - im.width) // 2, y + CAP + (H - im.height) // 2))
                else:
                    draw.text((col * W + 20, y + CAP + 20), label, fill=(255, 120, 120))
        f = out.with_name(f"{out.stem}_p{page // PER + 1:02d}.png")
        img.save(f)
        files.append(f)
    return files


def main():
    ap = argparse.ArgumentParser(description="Findings ledger for one world (see module docstring).")
    ap.add_argument("--project", default=".")
    ap.add_argument("--world", required=True)
    sp = ap.add_subparsers(dest="cmd", required=True)

    def case_args(p):
        p.add_argument("--screenshot"); p.add_argument("--pos"); p.add_argument("--rot"); p.add_argument("--fov", type=float)
        p.add_argument("--target", action="append"); p.add_argument("--area")
        p.add_argument("--class", dest="cls", choices=CLASSES); p.add_argument("--decision")

    def filter_args(p):
        p.add_argument("--status", choices=STATUSES); p.add_argument("--open", action="store_true", help="everything not verified")
        p.add_argument("--area"); p.add_argument("--class", dest="cls", choices=CLASSES); p.add_argument("--target")
        p.add_argument("--id", action="append")

    a = sp.add_parser("add"); case_args(a)
    a.add_argument("--said", action="append", required=True); a.add_argument("--when")
    l = sp.add_parser("list"); filter_args(l); l.add_argument("--json", action="store_true")
    s = sp.add_parser("set"); s.add_argument("id"); case_args(s)
    s.add_argument("--status", choices=STATUSES); s.add_argument("--reviewer"); s.add_argument("--round", type=int)
    s.add_argument("--note"); s.add_argument("--ref", action="append", default=[])
    sh = sp.add_parser("shots"); filter_args(sh); sh.add_argument("--w", type=int, default=1600); sh.add_argument("--out")
    st = sp.add_parser("sheet"); filter_args(st); st.add_argument("--now", required=True); st.add_argument("--out")
    args = ap.parse_args()

    root = pathlib.Path(args.project).resolve()
    world_dir = root / "Design" / "worlds" / args.world
    ledger = world_dir / "FINDINGS.jsonl"
    cases = merged(load(ledger))

    if args.cmd == "add":
        cid = f"F-{len(cases) + 1:03d}"
        rec = {"kind": "case", "id": cid, "when": args.when or stamp(), "said": args.said, "screenshot": "", "source": "",
               "pose": pose_of(args) or "unknown", "targets": args.target or [], "area": args.area or "",
               "class": args.cls or "", "decision": args.decision or "", "status": "open"}
        if args.screenshot:
            rec["screenshot"], rec["source"] = keep_shot(root, world_dir, cid, args.screenshot)
        append(ledger, rec)
        print(cid, "open", "" if has_pose(rec) else "(pose unknown: reproduce the view, then `set --pos --rot`)")
        return
    if args.cmd == "set":
        case = next((c for c in cases if c["id"] == args.id), None)
        if case is None:
            sys.exit(f"unknown id {args.id}")
        up = {"kind": "update", "target": args.id, "when": stamp()}
        if args.status:
            if args.status not in FROM:
                sys.exit("a case is opened by `add`; one that fails again is `reopened`")
            if case["status"] not in FROM[args.status]:
                sys.exit(f"{args.id} is {case['status']}: {args.status} needs {' or '.join(sorted(FROM[args.status]))}")
            if args.status == "verified":
                if not (args.reviewer or "").endswith("-reviewer") or args.round is None:
                    sys.exit("verified needs --reviewer <name>-reviewer and --round N: only a reviewer verifies")
            elif not args.note:
                sys.exit(f"{args.status} needs --note: " + ("what changed" if args.status == "fixed-unverified" else "what was seen"))
            up["status"] = args.status
        if args.reviewer:
            up["reviewer"] = args.reviewer
        if args.round is not None:
            up["round"] = args.round
        if args.note:
            up["note"] = args.note
        if args.ref:
            up["refs"] = args.ref
        pose = pose_of(args)
        if pose:
            up["pose"] = pose
        if args.screenshot:
            up["screenshot"], up["source"] = keep_shot(root, world_dir, args.id, args.screenshot)
        for key, val in (("targets", args.target), ("area", args.area), ("class", args.cls), ("decision", args.decision)):
            if val is not None:
                up[key] = val
        if len(up) == 3:
            sys.exit("set needs something to change")
        append(ledger, up)
        print(args.id, next(c for c in merged(load(ledger)) if c["id"] == args.id)["status"])
        return

    sel = select(cases, args)
    if args.cmd == "list":
        if args.json:
            print(json.dumps(sel, ensure_ascii=False, indent=1))
            return
        for c in sel:
            print(line(c))
        count = {s: sum(1 for c in sel if c["status"] == s) for s in STATUSES}
        print(f"{len(sel)} case(s): " + ", ".join(f"{n} {s}" for s, n in count.items()))
    elif args.cmd == "shots":
        text = json.dumps(shots(sel, root, args.w))
        if args.out:
            pathlib.Path(args.out).write_text(text, encoding="utf-8")
            print(args.out)
        else:
            print(text)
    else:
        now = pathlib.Path(args.now).resolve()
        out = pathlib.Path(args.out).resolve() if args.out else now / "findings_sheet.png"
        for f in sheet(sel, root, now, out):
            print(f)


if __name__ == "__main__":
    main()
