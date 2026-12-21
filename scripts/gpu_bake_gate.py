"""GPU gate for lightmap bakes: only one bake on the machine at a time.

Usage:
  python .omp/scripts/gpu_bake_gate.py check                 # exit 0 = free, 1 = busy (prints why)
  python .omp/scripts/gpu_bake_gate.py acquire --owner "<project>/<agent>"   # check + take the lock
  python .omp/scripts/gpu_bake_gate.py release --owner "<project>/<agent>"

Busy when ANY of:
  1. the lock file exists and is younger than its TTL (another agent announced a bake);
  2. a Bakery tracer process is running (ftrace*.exe, lmrebake*.exe, denoiser*.exe);
  3. GPU utilization averages >= 60 % over a 10 s sample (nvidia-smi; catches Progressive GPU,
     GLIM or anything else heavy). Idle editors sit around 10-25 %.
  4. Less than 4096 MiB free at any sample. Use --min-free-mib for a measured project budget
     or --mem-limit for an explicit percentage ceiling instead. Idle apps may stay open.
  5. the VRChat client is running (VRChat.exe): the user is in VR or a multi-client test runs;
     it can sit under both GPU thresholds and still stutter badly during a bake.
"""
import argparse, json, os, subprocess, sys, tempfile, time

LOCK = os.path.join(tempfile.gettempdir(), "awdk_gpu_bake.lock")
TTL_S = 3 * 3600  # stale lock after 3 h (crashed agent)
UTIL_BUSY = 60
SAMPLE_S = 10
MIN_FREE_MIB = 4096
BAKE_PROCS = ("ftrace", "lmrebake", "denoiser", "oidn", "optix")
GAME_PROCS = ("vrchat",)


def lock_state():
    if not os.path.exists(LOCK):
        return None
    try:
        with open(LOCK, encoding="utf-8") as f:
            d = json.load(f)
    except Exception:
        d = {}
    age = time.time() - os.path.getmtime(LOCK)
    if age > TTL_S:
        return None
    d["age_min"] = round(age / 60, 1)
    return d


def running(prefixes):
    try:
        out = subprocess.run(["tasklist", "/fo", "csv", "/nh"], capture_output=True, text=True).stdout
    except Exception:
        return []
    names = {line.split('","')[0].strip('"') for line in out.splitlines() if line}
    return sorted(n for n in names if n.lower().startswith(prefixes))


def gpu_sample():
    """Mean utilization, minimum free MiB and peak used percent, or None."""
    utils, free_mib, peak_pct = [], float("inf"), 0.0
    for _ in range(SAMPLE_S):
        try:
            r = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu,memory.free,memory.used,memory.total",
                                "--format=csv,noheader,nounits"],
                               capture_output=True, text=True, timeout=5)
            u, free, used, total = (float(x) for x in r.stdout.splitlines()[0].split(","))
            peak_pct = max(peak_pct, 100.0 * used / total)
        except Exception:
            return None
        utils.append(u)
        free_mib = min(free_mib, free)
        time.sleep(1)
    return sum(utils) / len(utils), free_mib, peak_pct


def check(mem_busy=None, min_free_mib=MIN_FREE_MIB):
    reasons = []
    lk = lock_state()
    if lk:
        reasons.append(f"lock held by {lk.get('owner', '?')} for {lk['age_min']} min ({LOCK})")
    procs = running(BAKE_PROCS)
    if procs:
        reasons.append("bake processes running: " + ", ".join(procs))
    games = running(GAME_PROCS)
    if games:
        reasons.append("VRChat is running: " + ", ".join(games))
    s = gpu_sample()
    if s is None:
        reasons.append("nvidia-smi unavailable: cannot prove the GPU is free")
        return reasons, None
    util, free, mem = s
    if util >= UTIL_BUSY:
        reasons.append(f"GPU utilization {util:.0f}% (>= {UTIL_BUSY}%) over {SAMPLE_S}s")
    if mem_busy is None:
        if free < min_free_mib:
            reasons.append(f"only {free:.0f} MiB VRAM free (need {min_free_mib} MiB)")
    elif mem >= mem_busy:
        reasons.append(f"GPU memory {mem:.0f}% in use (>= {mem_busy}%)")
    return reasons, f"GPU {util:.0f}%, minimum free VRAM {free:.0f} MiB"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "acquire", "release"])
    ap.add_argument("--owner", default="unknown")
    memory = ap.add_mutually_exclusive_group()
    memory.add_argument("--min-free-mib", type=int, default=MIN_FREE_MIB,
                        help="minimum free VRAM in MiB (default %(default)s)")
    memory.add_argument("--mem-limit", type=float,
                        help="use a VRAM usage percentage ceiling instead of free MiB")
    a = ap.parse_args()
    if a.min_free_mib <= 0 or (a.mem_limit is not None and not 0 < a.mem_limit <= 100):
        ap.error("require positive MiB or a percentage in (0, 100]")
    if a.cmd == "release":
        lk = lock_state()
        if lk and lk.get("owner") not in (a.owner, None):
            print(f"lock belongs to {lk.get('owner')}, not removed"); return 1
        if os.path.exists(LOCK):
            os.remove(LOCK)
        print("released"); return 0
    reasons, summary = check(a.mem_limit, a.min_free_mib)
    if reasons:
        print("BUSY: " + "; ".join(reasons)); return 1
    if a.cmd == "acquire":
        try:
            fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:  # stale lock past TTL, or a race
            if lock_state():
                print("BUSY: lock taken concurrently"); return 1
            os.remove(LOCK)
            fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump({"owner": a.owner, "since": time.strftime("%Y-%m-%d %H:%M:%S")}, f)
        print(f"ACQUIRED by {a.owner} ({summary})"); return 0
    print(f"FREE ({summary})"); return 0


if __name__ == "__main__":
    sys.exit(main())
