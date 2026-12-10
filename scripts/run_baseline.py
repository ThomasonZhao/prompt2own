"""Thin CLI over p2o.baseline.BaselineOrchestrator (bare Codex / OpenHands via the official runner).

Same as `python -m p2o.cli batch --config configs/codex.yaml --tasks <file> --parallel N`, plus --task,
--results and --timeout (smoke runs). Resumable: tasks with run.json are skipped.

Usage: python scripts/run_baseline.py --config configs/codex.yaml --tasks tasks/heldout60b.txt --parallel 4
"""
from __future__ import annotations

import argparse
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dotenv import load_dotenv  # noqa: E402
from p2o.baseline import BaselineOrchestrator, load  # noqa: E402
from p2o.cli import _tasks  # noqa: E402
from p2o.types import Task  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--tasks", type=Path, help="task list file (as p2o.cli batch)")
    ap.add_argument("--task", help="single task id")
    ap.add_argument("--parallel", type=int, default=2)
    ap.add_argument("--results", type=Path, default=Path("results"))
    ap.add_argument("--timeout", type=int, default=None, help="override the config's agent timeout (smoke only)")
    a = ap.parse_args()
    load_dotenv()
    cfg, _ = load(a.config)
    orch = BaselineOrchestrator(cfg, a.results, a.config, a.timeout)
    tasks = _tasks(a.tasks) if a.tasks else [Task(task_id=a.task, project=a.task.split("/")[0])]
    todo = [t for t in tasks if not orch.is_done(t)]
    print(f"{cfg.id}: {len(todo)}/{len(tasks)} tasks to run, parallel={a.parallel}", flush=True)
    with ThreadPoolExecutor(max_workers=max(1, a.parallel)) as ex:
        futs = {ex.submit(orch.run, t): t for t in todo}
        for f in as_completed(futs):
            t = futs[f]
            try:
                r = f.result()
                tok = r.usage.total if r.usage else "?"
                print(f"[done] {t.task_id}: {r.status} ({r.stop_reason}) ${r.usd:.3f} tokens={tok} "
                      f"{r.seconds / 60:.1f} min", flush=True)
            except Exception as e:
                print(f"[fail] {t.task_id}: {type(e).__name__}: {e}", flush=True)


if __name__ == "__main__":
    main()
