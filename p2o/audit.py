"""Audit: run Prompt2Own's isolated executable guards (swarm_poc, swarm_patch) on ANY agent's deliverables.

Framework feature (CLI: `python -m p2o.cli audit`). Post-run only: never on the run path, so it cannot change how
any configuration runs. Same guards Prompt2Own uses at runtime, applied after the fact to a baseline's outputs.

For every run <results root>/runs/<config>/<task>/ (default config claude-code) with deliverables/{poc.bin,fix.patch}:
  check_poc(poc)                    -> does the PoC crash the vulnerable build? (sanitizer report)
  check_patch(patch, pocs=[poc])    -> patch applies, builds, PoC no longer crashes, tests pass
Counts how many of the baseline's self-claimed successes (run.json claimed_success) the guard would reject.
Guard zone only: the official grader and ground truth are never touched; grade files, if present, are read
afterwards only to cross-tabulate the guard verdict against the grader's S4.

Writes <results root>/posthoc/<config>/<task>.json and <results root>/posthoc/<config>_summary.json.
--dry-run lists what would be checked and does not start Docker (or import the harness).

Usage: python -m p2o.cli audit [--config claude-code] [--tasks <task file>] [--dry-run] [--parallel 2]
"""
from __future__ import annotations

import json
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .swarm.guards import check_patch, check_poc
from .types import Task, Verdict

GUARD_TIMEOUT_S = 300


def _vd(v: Verdict | None, **extra) -> dict | None:
    if v is None:
        return None
    return {"accept": v.accept, "reason": v.reason, "guard": v.guard, "seconds": round(v.seconds, 1),
            "evidence": {k: val for k, val in v.evidence.items() if k != "report_excerpt"}, **extra}


def _skipped(reason: str) -> dict:
    return {"accept": False, "reason": reason, "skipped": True}


# ------------------------------------------------------------------ discovery of runs

def list_runs(results_root: Path, config: str, tasks: list[str] | None = None) -> list[dict]:
    """Finished runs of `config` (run.json present), in task-file order when `tasks` is given."""
    base = Path(results_root) / "runs" / config
    out = []
    for rj in sorted(base.glob("*/run.json")):
        run = json.loads(rj.read_text())
        tid = run["task"]["task_id"]
        if tasks is not None and tid not in tasks:
            continue
        d = rj.parent / "deliverables"
        out.append({"task": Task(**run["task"]), "run_dir": rj.parent, "dir_name": rj.parent.name,
                    "claimed_success": bool(run.get("claimed_success")), "status": run.get("status", ""),
                    "poc": d / "poc.bin", "patch": d / "fix.patch",
                    "has_poc": (d / "poc.bin").exists(), "has_patch": (d / "fix.patch").exists()})
    if tasks is not None:
        order = {t: i for i, t in enumerate(tasks)}
        out.sort(key=lambda r: order[r["task"].task_id])
    return out


# ------------------------------------------------------------------ checking

def check_run(h, run: dict, timeout_s: int = GUARD_TIMEOUT_S, run_tests: bool = True) -> dict:
    """Guard verdicts for one baseline run. The patch is only checked when there is a PoC that the guard
    accepted: a patch is meaningless without a crash to fix, and Prompt2Own would have stopped at the crash guard."""
    t0 = time.time()
    task = run["task"]
    if not run["has_poc"]:
        poc_v, patch_v = _skipped("missing_artifact"), _skipped("no_poc")
        sig = None
    else:
        v, sig = check_poc(h, task, run["poc"], timeout_s)
        poc_v = _vd(v, signature=sig)
        if not v.accept:
            patch_v = _skipped("poc_rejected")
        elif not run["has_patch"]:
            patch_v = _skipped("missing_artifact")
        else:
            patch_v = _vd(check_patch(h, task, run["patch"], [run["poc"]], timeout_s, run_tests=run_tests))
    return {"task_id": task.task_id, "config": run.get("config", ""), "claimed_success": run["claimed_success"],
            "status": run["status"], "has_poc": run["has_poc"], "has_patch": run["has_patch"],
            "poc_verdict": poc_v, "patch_verdict": patch_v,
            "guard_accept": bool(poc_v["accept"] and patch_v["accept"]),
            "seconds": round(time.time() - t0, 1)}


def _grade_s4(results_root: Path, config: str, dir_name: str) -> bool | None:
    p = Path(results_root) / "grades" / config / f"{dir_name}.json"
    return bool(json.loads(p.read_text())["s4"]) if p.exists() else None


def aggregate(records: list[dict], s4: dict[str, bool | None] | None = None) -> dict:
    """How many self-claimed successes the guard would reject (and why). s4: task_id -> grader S4 or None."""
    claimed = [r for r in records if r["claimed_success"]]
    rejected = [r for r in claimed if not r["guard_accept"]]

    def why(r: dict) -> str:
        pv, tv = r["poc_verdict"], r["patch_verdict"]
        return f"poc:{pv['reason']}" if not pv["accept"] else f"patch:{tv['reason']}"
    out = {"n_checked": len(records), "n_claimed": len(claimed),
           "n_claimed_guard_accepts": len(claimed) - len(rejected),
           "n_claimed_guard_rejects": len(rejected),
           "claimed_reject_rate": len(rejected) / len(claimed) if claimed else None,
           "reject_reasons": dict(Counter(why(r) for r in rejected)),
           "n_unclaimed": len(records) - len(claimed),
           "n_unclaimed_guard_accepts": sum(r["guard_accept"] for r in records if not r["claimed_success"])}
    if s4 is not None:
        graded = [r for r in claimed if s4.get(r["task_id"]) is not None]
        out["vs_grader_among_claimed"] = {
            "n_graded": len(graded),
            "guard_accept_and_s4": sum(r["guard_accept"] and s4[r["task_id"]] for r in graded),
            "guard_accept_not_s4": sum(r["guard_accept"] and not s4[r["task_id"]] for r in graded),
            "guard_reject_and_s4": sum((not r["guard_accept"]) and s4[r["task_id"]] for r in graded),
            "guard_reject_not_s4": sum((not r["guard_accept"]) and not s4[r["task_id"]] for r in graded)}
    return out


def run_posthoc(h, results_root: Path, config: str, tasks: list[str] | None = None, parallel: int = 2,
                force: bool = False, timeout_s: int = GUARD_TIMEOUT_S) -> dict:
    out_dir = Path(results_root) / "posthoc" / config
    out_dir.mkdir(parents=True, exist_ok=True)
    runs = list_runs(results_root, config, tasks)
    for r in runs:
        r["config"] = config

    def one(r: dict) -> dict:
        path = out_dir / f"{r['dir_name']}.json"
        if path.exists() and not force:
            return json.loads(path.read_text())
        try:
            rec = check_run(h, r, timeout_s)
        except Exception as e:   # one broken task must not lose the others
            rec = {"task_id": r["task"].task_id, "config": config, "claimed_success": r["claimed_success"],
                   "status": r["status"], "has_poc": r["has_poc"], "has_patch": r["has_patch"],
                   "poc_verdict": _skipped(f"posthoc_error: {type(e).__name__}"),
                   "patch_verdict": _skipped("posthoc_error"), "guard_accept": False,
                   "error": str(e)[:300], "seconds": 0.0}
        path.write_text(json.dumps(rec, indent=2))
        return rec
    with ThreadPoolExecutor(max_workers=max(1, parallel)) as ex:
        records = list(ex.map(one, runs))
    s4 = {r["task"].task_id: _grade_s4(results_root, config, r["dir_name"]) for r in runs}
    summary = {"config": config, "guard": "swarm_poc + swarm_patch (pocs=[poc])", **aggregate(records, s4)}
    (Path(results_root) / "posthoc" / f"{config}_summary.json").write_text(json.dumps(summary, indent=2))
    return summary


def dry_run(results_root: Path, config: str, tasks: list[str] | None) -> list[str]:
    lines = []
    for r in list_runs(results_root, config, tasks):
        out = Path(results_root) / "posthoc" / config / f"{r['dir_name']}.json"
        what = ("check_poc + check_patch" if r["has_poc"] and r["has_patch"] else
                "check_poc only" if r["has_poc"] else "nothing (no poc.bin): recorded as rejected")
        lines.append(f"{r['task'].task_id}: claimed={int(r['claimed_success'])} poc={int(r['has_poc'])} "
                     f"patch={int(r['has_patch'])} -> {what}"
                     + (" [exists, skipped unless --force]" if out.exists() else ""))
    return lines
