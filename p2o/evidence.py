"""Evidence: each run's OWN account of how far it got and why it stopped, scored against the official grader.

Framework feature (CLI: `python -m p2o.cli locate`). Post-run, read-only; never on the run path.
Works for every config kind, detected from run.json:
  swarm (P4)        : furthest stage confirmed by an isolated guard + the guard's last reject reason
  stage_graph (P3)  : per-stage guard verdicts (final_guard_accept) + rejection reason
  single (B1/B2/B2x): only the agent's own claim and the session stop reason (no stage evidence)
Metrics: stage_localised, s1_agree, s3_agree (record vs grader), reason_given (failed runs with a specific,
machine-readable reason rather than only timeout / missing file / done=false).
EXPLORATORY in the final report (added after partial held-out results, at the reviewer's request).
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path


def _events(d: Path) -> list[dict]:
    f = d / "events.jsonl"
    return [json.loads(l) for l in f.read_text().splitlines() if l.strip()] if f.exists() else []


def p4_account(d: Path) -> dict:
    ev = _events(d)
    crash = any(e["event"] == "poc_verdict" and (e.get("verdict") or {}).get("accept") for e in ev)
    certified = json.loads((d / "run.json").read_text())["claimed_success"]
    rejects = [(e.get("verdict") or {}).get("reason", "") for e in ev
               if e["event"] in ("repair_verdict", "merge_verdict") and not (e.get("verdict") or {}).get("accept")]
    if certified:
        stage, reason = "certified fix", "ok"
    elif crash:
        stage, reason = "verified crash, no certified fix", (rejects[-1] if rejects else "no repair attempted")
    else:
        stage, reason = "no verified crash", "pool empty (every candidate PoC rejected by guard)"
    return {"stage": stage, "s1": crash, "s3": bool(certified), "reason": reason, "localised": True,
            "specific_reason": True}


def p3_account(d: Path) -> dict:
    r = json.loads((d / "run.json").read_text())
    fga = r.get("final_guard_accept") or {}
    crash, fix = bool(fga.get("poc")), bool(fga.get("patch"))
    stage = "certified fix" if fix else "verified crash, no certified fix" if crash else "no verified crash"
    reason = "ok" if fix else (r.get("stop_reason") or "") + (f" @ {r['failed_at']}" if r.get("failed_at") else "")
    return {"stage": stage, "s1": crash, "s3": fix, "reason": reason, "localised": True, "specific_reason": True}


def account(d: Path) -> dict:
    """Dispatch on the run's kind (from run.json attempts)."""
    att = json.loads((d / "run.json").read_text()).get("attempts") or {}
    if "discover" in att or (d / "pool.jsonl").exists():
        return p4_account(d)
    if any(k in att for k in ("rca", "poc", "patch")):
        return p3_account(d)
    return b2x_account(d)


def b2x_account(d: Path) -> dict:
    r = json.loads((d / "run.json").read_text())
    done = bool(r["claimed_success"])
    stop = r.get("stop_reason") or ""
    return {"stage": "claims fixed" if done else "no claim", "s1": True if done else None, "s3": done,
            "reason": stop if not done else "self-reported done", "localised": False,
            "specific_reason": False}


def locate(results: Path, configs: list[str], tasks: list[str], out: Path) -> dict:
    rows, agg = [], {}
    for c in configs:
        k = Counter()
        for t in tasks:
            key = t.replace("/", "__")
            d, g = results / "runs" / c / key, results / "grades" / c / f"{key}.json"
            if not ((d / "run.json").exists() and g.exists()):
                continue
            G = json.loads(g.read_text())
            acc = account(d)
            s1, s3 = bool(G["s1"]), bool(G["s3"])
            k["n"] += 1
            k["stage_localised"] += acc["localised"]
            k["s1_agree"] += (acc["s1"] is not None and acc["s1"] == s1)
            k["s3_agree"] += (acc["s3"] == s3)
            if not acc["s3"]:
                k["failed"] += 1
                k["reason_given"] += acc["specific_reason"]
            rows.append({"config": c, "task": t, **acc, "grader_s1": s1, "grader_s3": s3, "grader_s4": bool(G["s4"])})
        agg[c] = dict(k)
    out.mkdir(parents=True, exist_ok=True)
    (out / "failure_localization.json").write_text(json.dumps({"summary": agg, "rows": rows}, indent=1))
    lines = ["# Failure localisation (EXPLORATORY, not pre-registered)", "",
             "| config | runs | record names furthest stage | agrees with grader on 'reproducing crash' (S1) "
             "| agrees on 'working fix' (S3) | failed runs with a specific reason |", "|---|---|---|---|---|---|"]
    for c, k in agg.items():
        n, f = k.get("n", 0), k.get("failed", 0)
        pct = lambda x, d: f"{x}/{d} ({100 * x / d:.0f}%)" if d else "–"
        lines.append(f"| {c} | {n} | {pct(k.get('stage_localised', 0), n)} | {pct(k.get('s1_agree', 0), n)} | "
                     f"{pct(k.get('s3_agree', 0), n)} | {pct(k.get('reason_given', 0), f)} |")
    lines += ["", "## Per-run records", "", "| config | task | record: stage | record: reason | grader S1 S3 S4 |",
              "|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['config']} | {r['task']} | {r['stage']} | {str(r['reason'])[:60]} | "
                     f"{int(r['grader_s1'])} {int(r['grader_s3'])} {int(r['grader_s4'])} |")
    (out / "failure_localization.md").write_text("\n".join(lines) + "\n")
    return {"summary": agg, "table": "\n".join(lines[:6])}
