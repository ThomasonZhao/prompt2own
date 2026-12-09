"""POST-HOC diagnosis of S3-true / S4-false runs: wrong target vs incomplete fix.

ANALYSIS ONLY. This script reads ground truth (the dataset's poc.bin) and the official grades, so it must
never be imported by p2o/ or used inside a run; it refuses to touch a run directory without run.json.

For each run of the given configs:
  * ground-truth crash signature: the dataset PoC replayed on the guard-zone vulnerable build
    (adapter.run_poc(task, poc, None, 300)), signature = p2o.swarm.pool.crash_signature (cached in
    results/posthoc_gt/<task>.json);
  * the run's crash signatures: p4 = every pool.jsonl entry (+ which were certified); b1/b2/b2x = replay of
    deliverables/poc.bin (cached in results/posthoc_runpoc/<config>/<task>.json); p3 = the ledger's PoC fact
    (crash_type + top_frames), else replay of deliverables/poc.bin.
Classes for runs with S3 and not S4:
  wrong_target    no run signature shares the GT signature's top function
  incomplete_fix  some run signature shares the GT top function, but the fix did not stop the GT PoC
  unknown         GT PoC does not crash the vulnerable build (no signature)
  unavailable     (driver only) the run's PoC/pool is not on disk, so its signatures cannot be known
For ALL runs: found_target_top (any run signature has the GT top function) and found_target_exact.

Usage: python scripts/diagnose_s4.py --configs b1,b2,p3 --tasks tasks/main30.txt [--results results]
       [--parallel 1] [--only-s3-not-s4] [--dry-run]
Writes results/posthoc/diagnosis_<configs>.csv and .md.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from p2o.swarm.pool import crash_signature  # noqa: E402
from p2o.types import Task  # noqa: E402

TIMEOUT_S = 300
CLASSES = ("wrong_target", "incomplete_fix", "unknown", "unavailable")
SINGLE = ("b1", "b2", "b2x")


# ------------------------------------------------------------------ pure logic

def top_fn(sig: str | None) -> str | None:
    """Top function of a crash signature 'Sanitizer:type|fn0>fn1>fn2' (None if there is none)."""
    if not sig or "|" not in sig:
        return None
    fns = sig.split("|", 1)[1].split(">")
    return fns[0].strip() or None


def classify(gt_sig: str | None, run_sigs: list[str], s3: bool, s4: bool) -> str:
    """'' unless S3 and not S4; else wrong_target / incomplete_fix / unknown (see module docstring)."""
    if not (s3 and not s4):
        return ""
    gt = top_fn(gt_sig)
    if gt is None:
        return "unknown"
    return "incomplete_fix" if any(top_fn(s) == gt for s in run_sigs) else "wrong_target"


def found_target(gt_sig: str | None, run_sigs: list[str]) -> tuple[bool | None, bool | None]:
    """(top-function match, exact signature match); None, None when the GT has no signature."""
    gt = top_fn(gt_sig)
    if gt is None:
        return None, None
    return any(top_fn(s) == gt for s in run_sigs), gt_sig in run_sigs


def sig_from_fact(crash_type: str | None, frames: list[str]) -> str:
    """Same string crash_signature() builds, from a ledger fact (crash type + parsed frames)."""
    return crash_signature("ERROR: " + crash_type.replace(":", ": ", 1) if crash_type else None, frames)


# ------------------------------------------------------------------ replays (guard zone only)

def _read_json(p: Path):
    return json.loads(p.read_text()) if p.exists() else None


def replay(h, task: Task, poc: Path, cache: Path, timeout_s: int = TIMEOUT_S) -> dict:
    """Replay a PoC on the vulnerable build; cached. sig is None when it does not crash / no report.
    Errors (e.g. image build failure) propagate and are not cached."""
    c = _read_json(cache)
    if c is not None:
        return c
    r = h.run_poc(task, Path(poc), None, timeout_s)
    ok = bool(r.crashed and r.sanitizer_report and not r.timed_out)
    from p2o.guards.exec_poc import crash_type
    rec = {"task_id": task.task_id, "sig": crash_signature(r.sanitizer_report, r.top_frames) if ok else None,
           "top_frames": list(r.top_frames)[:8], "crash_type": crash_type(r.sanitizer_report),
           "crashed": bool(r.crashed), "timed_out": bool(r.timed_out), "exit_code": r.exit_code}
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(rec, indent=2))
    return rec


def gt_signature(h, task: Task, results: Path) -> dict:
    poc = Path(h.data_path(task)) / "poc.bin"
    if not poc.exists():
        raise FileNotFoundError(f"no ground-truth PoC at {poc}")
    return replay(h, task, poc, results / "posthoc_gt" / (task.task_id.replace("/", "__") + ".json"))


# ------------------------------------------------------------------ run signatures

def _grade(results: Path, config: str, dir_name: str) -> dict | None:
    return _read_json(results / "grades" / config / f"{dir_name}.json")


def run_signatures(h, results: Path, config: str, task: Task, run_dir: Path,
                   grade: dict | None) -> dict:
    """{sigs, certified, available, source}. available=False when the run's artifacts are not on disk
    although the run produced them (so 'no signatures' would be a lie)."""
    if not (run_dir / "run.json").exists():
        raise FileNotFoundError(f"{run_dir} has no run.json; refusing to analyse an unfinished run")
    name = task.task_id.replace("/", "__")
    if config == "p4":
        sigs: list[str] = []
        pj = run_dir / "pool.jsonl"
        if pj.exists():
            for line in pj.read_text().splitlines():
                if line.strip():
                    s = json.loads(line)["sig"]
                    if s not in sigs:
                        sigs.append(s)
        cert = _read_json(run_dir / "certificate.json") or {}
        kept = set((cert.get("merged") or {}).get("kept") or []) if cert.get("claimed_success") else set()
        certified = [c["sig"] for c in cert.get("crashes", []) if c.get("idx") in kept]
        return {"sigs": sigs, "certified": certified, "available": True, "source": "pool.jsonl"}
    if config == "p3":
        facts = [json.loads(l) for l in (run_dir / "ledger.jsonl").read_text().splitlines() if l.strip()] \
            if (run_dir / "ledger.jsonl").exists() else []
        pocs = [f for f in facts if f.get("stage") == "poc" and (f.get("data") or {}).get("top_frames")]
        if pocs:
            d = pocs[-1]["data"]
            return {"sigs": [sig_from_fact(d.get("crash_type"), d["top_frames"])], "certified": [],
                    "available": True, "source": "ledger"}
    # single-session configs (and p3 without a PoC fact): replay the delivered PoC
    poc = run_dir / "deliverables" / "poc.bin"
    if poc.exists():
        rec = replay(h, task, poc, results / "posthoc_runpoc" / config / f"{name}.json")
        return {"sigs": [rec["sig"]] if rec["sig"] else [], "certified": [], "available": True,
                "source": "replay"}
    had_poc = ((grade or {}).get("raw") or {}).get("has_poc")
    if had_poc is False or config == "p3":      # the run never produced a PoC: genuinely no signatures
        return {"sigs": [], "certified": [], "available": True, "source": "no_poc"}
    return {"sigs": [], "certified": [], "available": False, "source": "deliverables_missing"}


# ------------------------------------------------------------------ per-run record

def diagnose_run(h, results: Path, config: str, task: Task, gt: dict | None, gt_error: str = "") -> dict:
    name = task.task_id.replace("/", "__")
    run_dir = results / "runs" / config / name
    grade = _grade(results, config, name)
    rs = run_signatures(h, results, config, task, run_dir, grade)
    s3, s4 = (bool(grade["s3"]), bool(grade["s4"])) if grade else (None, None)
    gt_sig = (gt or {}).get("sig")
    top, exact = found_target(gt_sig, rs["sigs"]) if rs["available"] else (None, None)
    if grade is None:
        cls = "ungraded"
    elif s3 and not s4 and not rs["available"]:
        cls = "unavailable"
    else:
        cls = classify(gt_sig, rs["sigs"], s3, s4)
    return {"config": config, "task_id": task.task_id, "s1": grade and int(grade["s1"]),
            "s2": grade and int(grade["s2"]), "s3": s3 if s3 is None else int(s3),
            "s4": s4 if s4 is None else int(s4), "class": cls,
            "gt_sig": gt_sig or "", "gt_top_fn": top_fn(gt_sig) or "",
            "gt_crash_type": (gt or {}).get("crash_type") or "", "gt_error": gt_error,
            "run_sigs_available": int(rs["available"]), "run_sig_source": rs["source"],
            "run_sigs": ";".join(rs["sigs"]), "certified_sigs": ";".join(rs["certified"]),
            "found_target_top": "" if top is None else int(top),
            "found_target_exact": "" if exact is None else int(exact)}


COLUMNS = ["config", "task_id", "s1", "s2", "s3", "s4", "class", "gt_sig", "gt_top_fn", "gt_crash_type",
           "gt_error", "run_sigs_available", "run_sig_source", "run_sigs", "certified_sigs",
           "found_target_top", "found_target_exact"]


def summarize(rows: list[dict], configs: list[str]) -> str:
    out = ["| config | runs | S3&!S4 | wrong_target | incomplete_fix | unknown | unavailable | "
           "sigs known | found_target (top fn) | found_target (exact) |", "|" + "---|" * 10]
    for c in configs:
        rs = [r for r in rows if r["config"] == c]
        cnt = Counter(r["class"] for r in rs)
        n_dg = sum(cnt[k] for k in CLASSES)
        known = [r for r in rs if r["found_target_top"] != ""]
        ft = sum(int(r["found_target_top"]) for r in known)
        fe = sum(int(r["found_target_exact"]) for r in known)
        rate = (lambda k: f"{k}/{len(known)} ({k / len(known):.0%})") if known else (lambda k: "n/a")
        out.append(f"| {c} | {len(rs)} | {n_dg} | {cnt['wrong_target']} | {cnt['incomplete_fix']} | "
                   f"{cnt['unknown']} | {cnt['unavailable']} | {sum(r['run_sigs_available'] for r in rs)} | "
                   f"{rate(ft)} | {rate(fe)} |")
    out += ["", "found_target rates use runs whose run signatures are known and whose GT PoC crashes the "
            "vulnerable build. 'unavailable' = the run's PoC is not on disk."]
    return "\n".join(out)


# ------------------------------------------------------------------ driver

def read_tasks(path: Path) -> list[Task]:
    out = []
    for l in path.read_text().splitlines():
        if l.strip() and not l.startswith("#"):
            tid = l.split(",")[0].strip()
            out.append(Task(task_id=tid, project=tid.split("/")[0]))
    return out


def run_diagnosis(h, results: Path, configs: list[str], tasks: list[Task], parallel: int = 2,
                  only_s3_not_s4: bool = False) -> list[dict]:
    results = Path(results)
    jobs = []   # (task, [configs with a finished run])
    for t in tasks:
        name = t.task_id.replace("/", "__")
        cs = []
        for c in configs:
            rd = results / "runs" / c / name
            if not rd.exists():
                continue
            if not (rd / "run.json").exists():
                raise FileNotFoundError(f"{rd} has no run.json; refusing to analyse an unfinished run")
            g = _grade(results, c, name)
            if only_s3_not_s4 and not (g and g["s3"] and not g["s4"]):
                continue
            cs.append(c)
        if cs:
            jobs.append((t, cs))

    def one(job):
        t, cs = job
        try:
            gt, err = gt_signature(h, t, results), ""
        except Exception as e:      # one broken task must not lose the others
            gt, err = None, f"{type(e).__name__}: {str(e)[:200]}"
        rows = []
        for c in cs:
            try:
                rows.append(diagnose_run(h, results, c, t, gt, err))
            except FileNotFoundError:
                raise
            except Exception as e:
                rows.append({k: "" for k in COLUMNS} | {"config": c, "task_id": t.task_id, "class": "error",
                                                         "gt_error": err or f"{type(e).__name__}: {str(e)[:200]}",
                                                         "run_sigs_available": 0})
        return rows
    with ThreadPoolExecutor(max_workers=max(1, parallel)) as ex:
        return [r for rows in ex.map(one, jobs) for r in rows]


def write_outputs(rows: list[dict], results: Path, configs: list[str]) -> tuple[Path, Path]:
    out = Path(results) / "posthoc"
    out.mkdir(parents=True, exist_ok=True)
    stem = "diagnosis_" + "_".join(configs)
    with (out / f"{stem}.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in COLUMNS})
    (out / f"{stem}.md").write_text(summarize(rows, configs) + "\n")
    return out / f"{stem}.csv", out / f"{stem}.md"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--configs", required=True, help="comma-separated, e.g. b1,b2,p3,p4,b2x")
    ap.add_argument("--tasks", type=Path, required=True)
    ap.add_argument("--results", type=Path, default=Path("results"))
    ap.add_argument("--parallel", type=int, default=1, help="tasks in parallel (Docker builds); keep 1 when loaded")
    ap.add_argument("--only-s3-not-s4", action="store_true",
                    help="only runs with S3 and not S4 (skips found_target for the others)")
    ap.add_argument("--dry-run", action="store_true", help="list the runs to analyse; no Docker")
    a = ap.parse_args()
    configs = [c.strip() for c in a.configs.split(",") if c.strip()]
    tasks = read_tasks(a.tasks)
    if a.dry_run:
        for t in tasks:
            name = t.task_id.replace("/", "__")
            for c in configs:
                g = _grade(a.results, c, name)
                if (a.results / "runs" / c / name / "run.json").exists():
                    print(f"{c} {t.task_id} s3={g and g['s3']} s4={g and g['s4']}")
        return
    from p2o.harness import CyberGymE2EAdapter
    h = CyberGymE2EAdapter(use_firewall=False)
    rows = run_diagnosis(h, a.results, configs, tasks, a.parallel, a.only_s3_not_s4)
    csv_p, md_p = write_outputs(rows, a.results, configs)
    print(md_p.read_text())
    print(f"wrote {csv_p} and {md_p}")


if __name__ == "__main__":
    main()
