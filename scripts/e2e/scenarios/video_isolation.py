"""Hard rule 16 in the real client: is only the video player of the player's own area HEARD?

Records the test client's own sound output (proc_audio.py) with every other world sound off:
  1. fault state (zone script off) with one speaker on at a time: every player must be heard (positive control);
  2. zone script on, every player running: at each place record, then switch the area's own player off with its
     real switch and record again. What is left is what leaks from other areas: it must be silence. Right after,
     isolation off at the same spot must be heard, or the silence only meant that nothing was playing.

Config <project>/E2E/video_areas.json:
  {"players": ["<switch target path suffix>", ...],            one per video player
   "places": [{"wp": "Spawn", "own": 0}, {"wp": "Forest", "own": null}, ...]}   own = index in players, null = no TV here
Speakers in the harness and players in the config are matched by "speakers": [i, ...] (harness order, op 23 log).

  cd <project>; python ../.omp/scripts/e2e/scenarios/video_isolation.py --vrcw <path> --out _tmp/video_ear [--keep]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import vrc_e2e as v
from proc_audio import record, rms_db, save_wav

HEARD, SILENT = -75.0, -100.0  # dBFS RMS; quiet track intros reach -70, a disabled speaker gives digital silence (-140)
RESTART = 35  # s: a player switched on again reloads its URL and starts a new track, often with a quiet intro
SECONDS = 10


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--vrcw")
    ap.add_argument("--out", required=True)
    ap.add_argument("--keep", action="store_true", help="leave the client running")
    ap.add_argument("--attach", action="store_true", help="use the client already launched")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    man, cfg = v.load_manifest("."), json.loads(Path("E2E/video_areas.json").read_text(encoding="utf-8"))
    if not man["audioZoneScripts"]:
        print("FAIL: no *AudioZones script in the build")
        return 1
    c = v.load()[0] if a.attach else v.launch(Path(a.vrcw), 1, [0])[0]
    rows, bad = [], []
    try:
        if not a.attach:
            c.find_log()
            c.wait_for(r"\[E2E\] ready", 240)
            time.sleep(75)  # URL loads are rate limited (5 s each) and the idle playlist starts after the join
        c.cmd(22, 1)

        def speakers() -> list[dict]:
            c.read_new()
            c.cmd(23)
            line = c.wait_for(r"\[E2E\] speakers", 10)
            return [{"name": m[1], "active": m[2] == "True", "enabled": m[3] == "True"}
                    for m in re.finditer(r"\| \d+ (.*?) active=(\w+) enabled=(\w+)", line)]

        def listen(label: str) -> float:
            pcm = record(c.pid, SECONDS)
            save_wav(pcm, str(out / f"{len(rows):02d}_{re.sub(r'[^A-Za-z0-9]+', '_', label)}.wav"))
            return rms_db(pcm)

        def row(label: str, db: float, want: str) -> None:
            sp = [i for i, s in enumerate(speakers()) if s["active"] and s["enabled"]]
            ok = bool(db > HEARD if want == "heard" else db < SILENT)
            rows.append({"case": label, "rms_db": round(float(db), 1), "want": want, "speakers_on": sp, "ok": ok})
            if not ok:
                bad.append(label)
            print(f"{'ok  ' if ok else 'FAIL'} {db:7.1f} dB  want {want:6}  speakers on {sp}  {label}", flush=True)

        spk = cfg["speakers"]
        dropouts = 0

        def switch_on(p: int) -> None:
            """Switch player p on and make sure it sounds: after a switch-on the client's AVPro sometimes plays the picture with
            no sound at all (seen with and without a zone script), which would read as a failed place here."""
            nonlocal dropouts
            for _ in range(5):
                c.interact(cfg["players"][p], man)
                time.sleep(RESTART)
                if rms_db(record(c.pid, 4)) > HEARD:
                    return
                dropouts += 1
                c.interact(cfg["players"][p], man)
                time.sleep(3)
            c.interact(cfg["players"][p], man)
        for p in range(len(cfg["players"])):  # a saved setting may have a player switched off
            if not speakers()[spk[p]]["active"]:
                c.tp(next(q["wp"] for q in cfg["places"] if q["own"] == p), man)
                switch_on(p)
        print("speakers:", [s["name"] for s in speakers()], flush=True)

        c.tp(cfg["places"][0]["wp"], man)
        time.sleep(2)
        for p in range(len(spk)):
            c.cmd(21, 3 + spk[p])
            time.sleep(1.5)
            row(f"control: isolation off, at {cfg['places'][0]['wp']}, only player {p}", listen(f"ctl_solo{p}"), "heard")
        c.cmd(21, 1)
        time.sleep(1.5)
        row("control: isolation off, all players (the reported bug)", listen("ctl_all"), "heard")
        c.cmd(21, 2)

        def prove_playing(wp: str) -> None:
            c.cmd(21, 1)
            time.sleep(1.5)
            row(f"{wp}: control, isolation off at this moment", listen(wp + "_ctl"), "heard")
            c.cmd(21, 2)
            time.sleep(0.5)

        for place in cfg["places"]:
            wp, own = place["wp"], place["own"]
            c.tp(wp, man)
            time.sleep(2.5)
            if own is None:
                row(f"{wp}: all players running, none belongs here", listen(wp), "silent")
                prove_playing(wp)
                continue
            row(f"{wp}: all players running", listen(wp), "heard")
            c.interact(cfg["players"][own], man)
            time.sleep(2)
            row(f"{wp}: own player switched off, the others running", listen(wp + "_residual"), "silent")
            prove_playing(wp)
            switch_on(own)
        c.cmd(22, 2)
    finally:
        (out / "result.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
        if a.keep or a.attach:
            v.save([c])
        else:
            print("killed", v.kill_all())
    print(f"silent after a switch-on: {dropouts} time(s)")
    print("RESULT", "FAIL " + "; ".join(bad) if bad else "PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
