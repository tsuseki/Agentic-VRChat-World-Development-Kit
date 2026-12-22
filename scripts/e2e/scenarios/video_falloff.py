"""Does a video player fade with distance, and does it always sound again after its switch, in the REAL client?

Records the test client's own sound (proc_audio.py) with every other world sound off:
  1. join: seconds until the player next to the arrival is heard;
  2. fade: per waypoint, short takes between two takes at the reference spot next to the screen, so the music's own level
     cancels out; a take counts only when the reference was heard before and after it;
  3. cycles: each player's real switch off, then on, waiting for sound. A cycle fails when nothing is heard in WAIT s.
On every unexpected silence the player of another area is listened to: silent as well = the client probably has no sound
output at all (Windows audio device change, see the client log), which says nothing about the video player.

Config <project>/E2E/video_areas.json, besides the keys of video_isolation.py:
  "fade": {"ref": "Bar", "points": [{"wp": "D60", "gain": 0.96}, {"wp": "D119", "gain": 0.0}]}
gain = the AudioSource's custom rolloff at that distance (0..1).

  cd <project>; python ../.omp/scripts/e2e/scenarios/video_falloff.py --vrcw <path> --out _tmp/fade [--cycles 9]
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import vrc_e2e as v
from proc_audio import record, rms_db

HEARD, SILENT = -100.0, -110.0  # dBFS RMS; digital silence is -140, a quiet intro through the spatializer reaches about -95
WAIT = 60       # s until a player switched on must be heard (URL reload, rate limit, quiet intro)
TAKES, TAKE_S = 4, 4
TRIES = 14       # takes per waypoint until TAKES of them count
TOLERANCE = 5.0  # dB, music varies between takes


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--vrcw", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cycles", type=int, default=9)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    man, cfg = v.load_manifest("."), json.loads(Path("E2E/video_areas.json").read_text(encoding="utf-8"))
    rows, bad = [], []
    c = v.launch(Path(a.vrcw), 1, [0])[0]
    try:
        c.find_log()
        c.wait_for(r"\[E2E\] ready", 240)
        time.sleep(75)  # URL loads are rate limited and the idle playlist starts after the join
        c.cmd(22, 1)

        def level(wp: str) -> float:
            c.tp(wp, man)
            time.sleep(1.5)
            return rms_db(record(c.pid, TAKE_S))

        def active(p: int) -> bool:
            for left in (2, 1, 0):  # an OSC command is lost now and then
                c.read_new()
                c.cmd(23)
                try:
                    line = c.wait_for(r"\[E2E\] speakers", 10)
                    break
                except TimeoutError:
                    if not left:
                        raise
            return re.search(rf"\| {cfg['speakers'][p]} .*? active=(\w+)", line)[1] == "True"

        def wait_sound() -> float | None:
            t = time.time()
            while time.time() - t < WAIT:
                if rms_db(record(c.pid, 2)) > HEARD:
                    return time.time() - t
            return None

        def diagnose(p: int) -> str:
            q = (p + 1) % len(cfg["players"])
            if q == p:
                return "nothing heard; no second player to compare with"
            c.tp(home(q), man)
            time.sleep(2)
            db = rms_db(record(c.pid, 8))
            c.tp(home(p), man)
            time.sleep(2)
            return f"player {q} in its own area right after {db:.0f} dB: " + (
                f"player {p} is silent" if db > SILENT else "probably no sound output in the client, not a player fault")

        def result(label: str, ok: bool, text: str, **data) -> None:
            rows.append({"case": label, "ok": bool(ok), "text": text, **data})
            if not ok:
                bad.append(label)
            print(f"{'ok  ' if ok else 'FAIL'} {label}: {text}", flush=True)

        def home(p: int) -> str:
            return next(q["wp"] for q in cfg["places"] if q["own"] == p and q["wp"] != "Spawn")

        for p in range(len(cfg["players"])):  # a saved setting may have a player switched off
            if not active(p):
                c.interact(cfg["players"][p], man)
                time.sleep(6)

        fade = cfg["fade"]
        c.tp(fade["ref"], man)
        t = wait_sound()
        result("join", t is not None, f"heard after {t:.1f} s" if t is not None else diagnose(0))
        for pt in fade["points"]:
            takes, near = [], level(fade["ref"])
            for _ in range(TRIES):
                far, after = level(pt["wp"]), level(fade["ref"])
                if min(near, after) > -90:
                    takes.append((round(float((near + after) / 2), 1), round(float(far), 1)))
                near = after
                if len(takes) == TAKES:
                    break
            if len(takes) < TAKES:
                result(f"fade {pt['wp']}", False, f"not measured, reference spot silent; {diagnose(0)}", takes=takes)
                continue
            drops = sorted(far - ref for ref, far in takes)
            drop = (drops[1] + drops[2]) / 2
            if pt["gain"] <= 0.001:
                ok, want = max(far for _, far in takes) < SILENT, "silent"
            else:
                e = 20 * math.log10(pt["gain"])
                ok, want = abs(drop - e) <= TOLERANCE, f"{e:.1f} dB"
            result(f"fade {pt['wp']}", ok, f"drop {drop:.1f} dB, want {want}; (screen, here) {takes}", takes=takes)

        for p in range(len(cfg["players"])):
            c.tp(home(p), man)
            time.sleep(2)
            for k in range(a.cycles):
                c.interact(cfg["players"][p], man)
                time.sleep(2)
                off = rms_db(record(c.pid, 2))
                c.read_new()
                c.interact(cfg["players"][p], man)
                t = wait_sound()
                log = [ln for ln in c.read_new() if re.search(r"video|avpro|vvmw|vizvid|url", ln, re.I)]
                ok = t is not None and off < SILENT
                result(f"player {p} cycle {k}", ok, f"off {off:.0f} dB, " + (f"heard after {t:.1f} s" if t is not None else diagnose(p)))
                if not ok:
                    print("    " + "\n    ".join(x[:260] for x in log[-25:]), flush=True)
                time.sleep(3)
        c.cmd(22, 2)
    finally:
        print("killed", v.kill_all())
        (out / "falloff.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    print("RESULT", "FAIL " + "; ".join(bad) if bad else "PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
