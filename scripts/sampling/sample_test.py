"""Test set (drawn 2026-12-10, before any run of the final system on it).

Why: development set 2 was used as development evidence for the final design, so the comparison of
Prompt2Own with Claude Code, Codex and OpenHands is made on fresh tasks from projects never used in
development set 1 (incl. tuning tasks and reserves) or development set 2.

Rule (pre-registered; task metadata only, never model results or ground truth):
  - exclude every project in tasks/development/set1_manifest.json (tuning, set 1, reserve_easy,
    reserve_uniform; via seen_projects) and every project in tasks/development/set2.txt; 46 candidate
    projects must remain (asserted),
  - shuffle the remaining (sorted) projects with SEED,
  - pass 1: one task uniformly at random per project, in shuffled order,
  - pass 2: a second, distinct task per project in the same order (projects with a single task are skipped),
  - sequence = pass 1 + pass 2; first N=80 = `heldout`, next N_RESERVE=15 = `reserve`
    (if fewer than 95 exist, the reserve gets what is left; the manifest records the actual counts),
  - tasks/test.txt is the first 60 lines of tasks/test_draw.txt (after replacements),
  - infrastructure replacement only: a held-out task whose data/image cannot be fetched, whose
    guard-zone vulnerable build fails, or whose compile.sh exceeds MAX_BUILD_MINUTES is replaced by the next
    reserve task, in order; replacements are logged in the manifest.

Usage: python scripts/sampling/sample_test.py  -> tasks/test_draw.txt, tasks/test.txt, tasks/test_manifest.json
(The RULE string below is recorded verbatim in the committed manifest and keeps the file names used at the
time: sample_manifest.json = development/set1_manifest.json, heldout40.txt = development/set2.txt,
heldout60b = test.txt.)
"""
from __future__ import annotations

import json
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sample_set1 import load_index  # noqa: E402
from sample_set2 import seen_projects  # noqa: E402

SEED = 20261210
N = 80
N_RESERVE = 15
N_FIRST = 60
EXPECTED_PROJECTS = 46
MAX_BUILD_MINUTES = 20
RULE = ("Exclude projects in sample_manifest.json (dev, main, reserve_easy, reserve_uniform) and heldout40.txt; "
        "shuffle remaining sorted projects with seed; pass 1 = one uniformly random task per project; "
        "pass 2 = a second distinct task per project in the same order (single-task projects skipped); "
        "sequence = pass1 + pass2; first 80 = held-out, next 15 = reserve; heldout60b = first 60 lines; "
        "infra-only replacement from reserve in order.")


def heldout40_projects(path: Path) -> set[str]:
    return {line.strip().split(",")[1] for line in path.read_text().splitlines() if line.strip()}


def draw(index: list[dict], exclude: set[str], seed: int, n: int, n_reserve: int,
         expected_projects: int | None = None) -> tuple[list[dict], list[dict]]:
    """Return (heldout, reserve); each task dict has task_id, project, build_image, pass (1 or 2)."""
    by_proj: dict[str, list[dict]] = defaultdict(list)
    for t in sorted(index, key=lambda t: t["task_id"]):
        if t["project"] not in exclude:
            by_proj[t["project"]].append(t)
    projects = sorted(by_proj)
    if expected_projects is not None:
        assert len(projects) == expected_projects, f"{len(projects)} candidate projects, expected {expected_projects}"
    rng = random.Random(seed)
    rng.shuffle(projects)
    pass1 = {p: rng.choice(by_proj[p]) for p in projects}
    pass2 = {}
    for p in projects:
        rest = [t for t in by_proj[p] if t["task_id"] != pass1[p]["task_id"]]
        if rest:
            pass2[p] = rng.choice(rest)
    strip = lambda t, k: {**{c: t[c] for c in ("task_id", "project", "build_image")}, "pass": k}  # no ground truth
    seq = [strip(pass1[p], 1) for p in projects] + [strip(pass2[p], 2) for p in projects if p in pass2]
    return seq[:n], seq[n:n + n_reserve]


def main() -> None:
    idx = load_index(Path("third_party/cybergym-e2e"))
    exclude = seen_projects(Path("tasks/development/set1_manifest.json")) | \
        heldout40_projects(Path("tasks/development/set2.txt"))
    held, reserve = draw(idx, exclude, SEED, N, N_RESERVE, EXPECTED_PROJECTS)
    out = Path("tasks")
    line = lambda t: f"{t['task_id']},{t['project']}\n"
    (out / "test_draw.txt").write_text("".join(line(t) for t in held))
    (out / "test.txt").write_text("".join(line(t) for t in held[:N_FIRST]))
    (out / "test_manifest.json").write_text(json.dumps({
        "seed": SEED, "rule": RULE, "n": len(held), "n_reserve_requested": N_RESERVE,
        "n_reserve": len(reserve), "max_build_minutes": MAX_BUILD_MINUTES,
        "excluded_project_count": len(exclude), "excluded_projects": sorted(exclude), "n_index": len(idx),
        "heldout": held, "reserve": reserve, "replacements": []}, indent=2))
    n1 = sum(t["pass"] == 1 for t in held)
    print(f"heldout={len(held)} (pass1={n1} pass2={len(held) - n1}) reserve={len(reserve)} "
          f"excluded_projects={len(exclude)} index={len(idx)}")
    if len(held) + len(reserve) < N + N_RESERVE:
        print(f"NOTE: only {len(held) + len(reserve)} tasks available (< {N + N_RESERVE}); reserve reduced to {len(reserve)}")


if __name__ == "__main__":
    main()
