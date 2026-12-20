"""Pre-commit hook for local world repos. Install per repo:
  printf '#!/bin/sh\nexec python ../.omp/scripts/git_size_guard.py\n' > <project>/.git/hooks/pre-commit
First runs prune_reviews.py (sweeps stale _tmp/ and legacy review litter + empty dirs; never blocks).
Blocks staged files > 100 MB outside Assets/; warns when a commit adds > 1 GB (lists the biggest).
"""
import os, subprocess, sys
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "prune_reviews.py")])
LIMIT, WARN = 100 * 2**20, 2**30

def g(*a): return subprocess.run(["git", *a], capture_output=True, check=True).stdout
paths = [p for p in g("diff", "--cached", "--name-only", "-z", "--diff-filter=AM").split(b"\0") if p]
sizes = []
if paths:
    out = subprocess.run(["git", "cat-file", "--batch-check=%(objectsize)"], capture_output=True, check=True,
                         input=b"".join(b":" + p + b"\n" for p in paths)).stdout.split()
    sizes = sorted(((int(n), p.decode("utf-8", "replace")) for n, p in zip(out, paths)), reverse=True)
big = [(n, p) for n, p in sizes if n > LIMIT and not p.startswith("Assets/")]
total = sum(n for n, _ in sizes)
if total > WARN:
    print(f"git_size_guard: this commit adds {total / 2**30:.1f} GB; biggest:", file=sys.stderr)
    for n, p in sizes[:10]: print(f"  {n / 2**20:8.0f} MB  {p}", file=sys.stderr)
if big:
    print("git_size_guard: blocked, files over 100 MB outside Assets/ (ignore them or move them):", file=sys.stderr)
    for n, p in big: print(f"  {n / 2**20:8.0f} MB  {p}", file=sys.stderr)
    sys.exit(1)
