"""Check a model's texture maps against references/texture-specs.md before import.

Usage: python texture_specs.py <model.fbx> [<model.fbx> ...]
Reads every image in the model's folder and its textures/ subfolder, plus <stem>.model.json.
Exit 1 when any map is a blocker.
"""
import json
import math
import re
import sys
from pathlib import Path

from PIL import Image

IMG = {".png", ".jpg", ".jpeg", ".tga", ".tif", ".tiff", ".psd", ".exr", ".hdr", ".bmp"}
KINDS = [  # first match wins; tested on the lower-case stem
    ("normal", re.compile(r"(^|[_\-. ])(n|nrm|nor|norm|normal|normalgl|nor_gl|normal_gl|nor_dx|normal_dx)($|[_\-. \d])|normal")),
    ("metal", re.compile(r"metal|metallic|(^|[_\-. ])(ms|mt|msk|mask|mrao|orm|arm|rma)($|[_\-. \d])")),
    ("ao", re.compile(r"(^|[_\-. ])(ao|occlusion|ambientocclusion)($|[_\-. \d])|occlusion")),
    ("unused", re.compile(r"height|disp|displacement|bump|(^|[_\-. ])(rough|roughness|spec|specular|gloss)($|[_\-. \d])|roughness|specular")),
    ("emission", re.compile(r"emiss|emit|(^|[_\-. ])(e|em)($|[_\-. \d])")),
]


def kind_of(stem: str) -> str:
    s = stem.lower()
    for k, rx in KINDS:
        if rx.search(s):
            return k
    return "albedo"


def vram_mb(w: int, h: int, kind: str) -> float:
    bpp = 1.0 if kind in ("normal", "metal") else 0.5  # BC5/BC7-class vs DXT1-class, rough
    return w * h * bpp * 4 / 3 / 2**20  # + mips


def check(model: Path) -> int:
    sc_path = model.with_name(model.stem + ".model.json")
    sc = json.loads(sc_path.read_text(encoding="utf-8")) if sc_path.is_file() else {}
    size = sc.get("real_size_m") or [1, 1, 1]
    largest = max(size)  # real size in metres
    min_view = float(sc.get("min_view_m", 0.5))
    metal_ok = bool(sc.get("metal_parts", False))
    exceptions = sc.get("texture_exceptions", {}) or {}
    need_ppm = 940.0 / min_view
    files = []
    for d in (model.parent, model.parent / "textures", model.parent / "Textures"):
        if d.is_dir():
            files += [p for p in d.iterdir() if p.suffix.lower() in IMG]
    files = sorted(set(files))
    print(f"\n{model.name}: largest side {largest:.2f} m, closest view {min_view:.2f} m, "
          f"needs ~{need_ppm:.0f} px/m, metal_parts={metal_ok}, sidecar={'yes' if sc else 'MISSING'}")
    if not files:
        print("  no texture files found next to the model")
    blockers = 0
    total = 0.0
    for p in files:
        try:
            with Image.open(p) as im:
                w, h = im.size
        except Exception as e:  # unreadable image is itself a finding
            print(f"  BLOCKER  {p.name}: unreadable ({e})")
            blockers += 1
            continue
        k = kind_of(p.stem)
        mb = vram_mb(w, h, k)
        total += mb
        side = max(w, h)
        issues, should = [], []
        exc = exceptions.get(p.name)
        if side > 2048 and not exc:
            issues.append(f"{side} px > 2048 (add a texture_exceptions reason only for a readable print)")
        if k == "normal" and side > 1024 and largest < 2.0:
            issues.append(f"normal {side} px on a {largest:.2f} m model (max 1024; 512 for small props)")
        if k == "metal" and not metal_ok:
            issues.append("metal/smoothness/mask map on a model without metal_parts: use scalar values, drop the map")
        if k == "unused":
            issues.append("height/roughness/specular map: not used by Built-in Standard, drop it")
        if k == "ao":
            should.append("separate AO map: bake into albedo or drop")
        if k == "albedo":
            ideal = 2 ** math.ceil(math.log2(max(64.0, need_ppm * largest)))
            if side > 2 * ideal:
                should.append(f"albedo {side} px > 2x the ~{ideal} px the closest view needs")
        verdict = "BLOCKER " if issues else ("SHOULD  " if should else "ok      ")
        if exc and side > 2048:
            should.append(f"exception: {exc}")
        print(f"  {verdict}{p.name}: {k} {w}x{h} ~{mb:.1f} MB" + "".join(f"\n           - {m}" for m in issues + should))
        blockers += bool(issues)
    print(f"  total ~{total:.1f} MB VRAM, {blockers} blocker(s)")
    return blockers


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    bad = sum(check(Path(a)) for a in argv)
    print(f"\nTEXTURE_SPECS {'BLOCKED' if bad else 'PASS'} ({bad} blocker(s))")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
