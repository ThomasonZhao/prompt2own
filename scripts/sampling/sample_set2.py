"""Development set 2 (40 tasks; drawn 2026-12-09 as a held-out set for the second design, before any run
of it on these tasks). The second design was informed by failures on development set 1, so set 1 became a
development set; set 2 was later studied too and is reported only as development data.

Rule (pre-registered; task metadata only, never model results or ground truth):
  - exclude every project that appears in tasks/development/set1_manifest.json (tuning, set 1, reserves,
    replacements),
  - shuffle the remaining projects with SEED, pick one task uniformly at random per project
    (same procedure as the "uniform" stratum of set 1), take the first N as `heldout`, the next
    N_RESERVE as `reserve`,
  - infrastructure replacement only: a held-out task whose data/image cannot be fetched, whose
    guard-zone vulnerable build fails, or whose compile.sh exceeds MAX_BUILD_MINUTES is replaced by
    the next reserve task, in order; replacements are logged in the manifest.

Usage: python scripts/sampling/sample_set2.py   -> tasks/development/set2.txt, set2_manifest.json
(2026-12-09 03:50 PT: extended from 20 to 40 tasks before any result; the draw is a prefix-stable sequence,
so the first 20 tasks are unchanged and the old reserve (never used) became tasks 21-30.)
"""
from __future__ import annotations

import json
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sample_set1 import load_index  # noqa: E402

SEED = 20261209
N = 40          # first drawn as 20, extended to 40 (see above)
N_RESERVE = 10
MAX_BUILD_MINUTES = 20


def seen_projects(manifest: Path) -> set[str]:
    m = json.loads(manifest.read_text())
    seen = set()
    for k in ("dev", "main", "reserve_easy", "reserve_uniform"):
        seen |= {t["project"] for t in m.get(k, [])}
    for r in m.get("replacements", []):
        for v in r.values() if isinstance(r, dict) else []:
            if isinstance(v, str) and "/" in v:
                seen.add(v.split("/")[0])
    return seen


def draw(index: list[dict], exclude: set[str], seed: int, n: int, n_reserve: int) -> tuple[list[dict], list[dict]]:
    by_proj: dict[str, list[dict]] = defaultdict(list)
    for t in sorted(index, key=lambda t: t["task_id"]):
        if t["project"] not in exclude:
            by_proj[t["project"]].append(t)
    rng = random.Random(seed)
    projects = sorted(by_proj)
    rng.shuffle(projects)
    picks = [rng.choice(by_proj[p]) for p in projects]
    strip = lambda t: {k: t[k] for k in ("task_id", "project", "build_image")}  # no ground-truth stats
    return [strip(t) for t in picks[:n]], [strip(t) for t in picks[n:n + n_reserve]]


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=N); n = ap.parse_args().n
    idx = load_index(Path("third_party/cybergym-e2e"))
    exclude = seen_projects(Path("tasks/development/set1_manifest.json"))
    held, reserve = draw(idx, exclude, SEED, n, N_RESERVE)
    out = Path("tasks/development")
    (out / "set2.txt").write_text("".join(f"{t['task_id']},{t['project']}\n" for t in held))
    (out / "set2_manifest.json").write_text(json.dumps({
        "seed": SEED, "n": n, "n_reserve": N_RESERVE, "max_build_minutes": MAX_BUILD_MINUTES,
        "excluded_projects": sorted(exclude), "n_index": len(idx),
        "dev": [], "main": held, "reserve_easy": [], "reserve_uniform": reserve,
        "replacements": [], "build_minutes": {}}, indent=2))
    print(f"heldout={len(held)} reserve={len(reserve)} excluded_projects={len(exclude)} index={len(idx)}")


if __name__ == "__main__":
    main()
