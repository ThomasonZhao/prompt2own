"""Paired runs: for every task, start one run of EACH config at the same moment, so all configs see the
same machine load. At most --pairs tasks are in flight. Tasks are processed in file order (pre-registered),
so a run stopped at a deadline leaves a deterministic prefix, never a cherry-picked subset.
Machine load (1-min loadavg) is logged per task at start and end to logs/paired_load.jsonl.

Usage (the held-out evaluation):
  python scripts/run_paired.py --configs configs/prompt2own.yaml,configs/claude-code.yaml,configs/codex.yaml,\
configs/openhands.yaml --tasks tasks/test.txt --pairs 4 --results results/test
Resumable: finished runs (run.json present) are skipped. Grade afterwards with `python -m p2o.cli grade`.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dotenv import load_dotenv  # noqa: E402
from p2o.cli import _make, _root, _tasks  # noqa: E402

LOAD_LOG = Path("logs/paired_load.jsonl")
_lock = threading.Lock()


def _log(**kw) -> None:
    LOAD_LOG.parent.mkdir(exist_ok=True)
    with _lock, open(LOAD_LOG, "a") as f:
        f.write(json.dumps({"ts": time.time(), "load1": os.getloadavg()[0], **kw}) + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--configs", required=True)
    ap.add_argument("--tasks", type=Path, required=True)
    ap.add_argument("--pairs", type=int, default=3)
    ap.add_argument("--results", type=Path, default=None, help="results root (default results/)")
    a = ap.parse_args()
    load_dotenv()                       # same as p2o.cli: OPENROUTER_API_KEY etc. from .env
    root = _root(a.results)
    orchs = [_make(Path(c), False, root, vary=False) for c in a.configs.split(",")]
    tasks = _tasks(a.tasks)

    def one(task) -> None:
        todo = [o for o in orchs if not o.is_done(task)]
        if not todo:
            return
        _log(event="start", task=task.task_id, configs=[o.cfg.id for o in todo])
        res = {}

        def go(o):
            try:
                r = o.run(task)
                res[o.cfg.id] = f"{r.status} ${r.usd:.3f} {r.seconds / 60:.1f}m"
            except Exception as e:
                res[o.cfg.id] = f"ERROR {type(e).__name__}: {str(e)[:150]}"
        ts = [threading.Thread(target=go, args=(o,)) for o in todo]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
        _log(event="end", task=task.task_id, results=res)
        print(f"[pair done] {task.task_id}: {res}", flush=True)

    with ThreadPoolExecutor(max_workers=a.pairs) as ex:
        list(ex.map(one, tasks))


if __name__ == "__main__":
    main()
