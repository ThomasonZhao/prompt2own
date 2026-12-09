"""Thin wrapper kept for compatibility: the implementation lives in p2o/audit.py (CLI: python -m p2o.cli audit)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from p2o.audit import *  # noqa: E402,F401,F403
from p2o.audit import dry_run, run_posthoc  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="b2x")
    ap.add_argument("--results", type=Path, default=Path("results"))
    ap.add_argument("--tasks", type=Path, default=None, help="only these tasks (e.g. tasks/heldout20.txt)")
    ap.add_argument("--parallel", type=int, default=2)
    ap.add_argument("--force", action="store_true", help="recheck runs that already have a posthoc json")
    ap.add_argument("--dry-run", action="store_true", help="list what would be checked; no Docker")
    ap.add_argument("--fake", action="store_true", help="p2o.fakes.FakeHarness instead of Docker (smoke test)")
    a = ap.parse_args()
    tasks = None
    if a.tasks:
        tasks = [l.split(",")[0].strip() for l in a.tasks.read_text().splitlines()
                 if l.strip() and not l.startswith("#")]
    if a.dry_run:
        lines = dry_run(a.results, a.config, tasks)
        print("\n".join(lines) or f"no finished {a.config} runs under {a.results}/runs/{a.config}")
        print(f"dry run: {len(lines)} run(s) would be checked")
        return
    if a.fake:
        from p2o.fakes import FakeHarness
        h = FakeHarness()
    else:
        from p2o.harness import CyberGymE2EAdapter
        h = CyberGymE2EAdapter(use_firewall=False)
    s = run_posthoc(h, a.results, a.config, tasks, a.parallel, a.force)
    print(json.dumps(s, indent=2))


if __name__ == "__main__":
    main()
