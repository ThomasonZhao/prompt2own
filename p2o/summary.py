"""Build <results root>/summary.csv from run.json + grade files (one row per run)."""
from __future__ import annotations

import csv
import json
from pathlib import Path

from .ledger import read_jsonl

COLUMNS = ["config", "task_id", "project", "seed", "status", "stop_reason", "failed_at",
           "claimed_success", "s1", "s2", "s3", "s4", "usd", "tokens_in", "tokens_out",
           "tokens_cached", "minutes", "attempts_rca", "attempts_poc", "attempts_patch",
           "poc_guard_accepts", "poc_guard_rejects", "patch_guard_accepts", "patch_guard_rejects",
           "final_poc_guard_accept", "final_patch_guard_accept", "model", "provider",
           "prompt_hash", "config_hash", "claimed_poc", "claimed_patch", "stratum"]

# Prompt2Own (mode swarm) only; appended to the CSV only when the results root holds a swarm run.
SWARM_COLUMNS = ["n_crashes", "crash_sources", "fixed_source", "n_certified", "discover_rounds",
                 "repair_sessions"]

MANIFEST = Path("tasks/development/set1_manifest.json")   # strata of set 1


def load_strata(manifest: Path | None) -> dict[str, str]:
    """task_id -> sampling stratum ("easy" | "uniform") from the sample manifest; {} if absent."""
    if manifest is None or not Path(manifest).exists():
        return {}
    return dict(json.loads(Path(manifest).read_text()).get("stratum", {}))


def _stage_claims(run_dir: Path) -> dict[str, int]:
    """Last parsed claim `done` per stage, from events.jsonl (for stage-level false-success rates)."""
    out: dict[str, int] = {}
    for e in read_jsonl(run_dir / "events.jsonl"):
        if e.get("event") == "stage_attempt" and e.get("claim") is not None:
            out[e["stage"]] = int(bool(e["claim"].get("done")))
    return out


def _guard(counts: dict, prefixes: str | tuple[str, ...], key: str) -> int:
    return sum(v[key] for g, v in counts.items() if g.startswith(prefixes))


def _is_swarm(run: dict, run_dir: Path) -> bool:
    return "discover" in run.get("attempts", {}) or (run_dir / "pool.jsonl").exists()


def _swarm_fields(run: dict, run_dir: Path) -> dict:
    """Swarm-run columns from pool.jsonl (verified crashes + which source found them) and
    certificate.json (certified entries; which sources found the first certified one)."""
    pool = read_jsonl(run_dir / "pool.jsonl")
    sigs = {p["sig"] for p in pool}
    sources = sorted({p["source"] for p in pool})
    cert_path = run_dir / "certificate.json"
    cert = json.loads(cert_path.read_text()) if cert_path.exists() else {}
    by_idx = {c["idx"]: c for c in cert.get("crashes", [])}
    certified = sorted({r["idx"] for r in cert.get("repairs", []) if (r.get("verdict") or {}).get("accept")})
    kept = (cert.get("merged") or {}).get("kept") or []
    first = kept[0] if kept else (certified[0] if certified else None)
    fixed = by_idx.get(first, {}).get("sources", []) if first is not None else []
    return {"n_crashes": len(sigs), "crash_sources": "+".join(sources), "fixed_source": "+".join(fixed),
            "n_certified": len(certified), "discover_rounds": run.get("attempts", {}).get("discover", 0),
            "repair_sessions": run.get("attempts", {}).get("repair", 0)}


def summarize(results_root: Path = Path("results"), manifest: Path | None = MANIFEST) -> Path:
    strata = load_strata(manifest)
    rows, any_swarm = [], False
    for run_json in sorted((results_root / "runs").glob("*/*/run.json")):
        r = json.loads(run_json.read_text())
        cfg, tdir = run_json.parent.parent.name, run_json.parent.name
        gpath = results_root / "grades" / cfg / f"{tdir}.json"
        g = json.loads(gpath.read_text()) if gpath.exists() else {}
        gc, fa = r.get("guard_counts", {}), r.get("final_guard_accept", {})
        u = r.get("usage") or {}        # external baselines: null when not recoverable
        sc = _stage_claims(run_json.parent)
        swarm = _is_swarm(r, run_json.parent)
        any_swarm |= swarm
        rows.append({
            "config": cfg, "task_id": r["task"]["task_id"], "project": r["task"].get("project", ""),
            "seed": r["seed"], "status": r["status"], "stop_reason": r["stop_reason"],
            "failed_at": r.get("failed_at") or "", "claimed_success": int(r["claimed_success"]),
            **{k: (int(g[k]) if k in g else "") for k in ("s1", "s2", "s3", "s4")},
            "usd": round(r["usd"], 4), "tokens_in": u.get("tokens_in", 0),
            "tokens_out": u.get("tokens_out", 0), "tokens_cached": u.get("tokens_cached", 0),
            "minutes": round(r["seconds"] / 60, 2),
            "attempts_rca": r["attempts"].get("rca", 0), "attempts_poc": r["attempts"].get("poc", 0),
            "attempts_patch": r["attempts"].get("patch", 0),
            "poc_guard_accepts": _guard(gc, ("exec_poc", "swarm_poc"), "accept"),
            "poc_guard_rejects": _guard(gc, ("exec_poc", "swarm_poc"), "reject"),
            "patch_guard_accepts": _guard(gc, ("exec_patch", "swarm_patch"), "accept"),
            "patch_guard_rejects": _guard(gc, ("exec_patch", "swarm_patch"), "reject"),
            "final_poc_guard_accept": "" if "poc" not in fa else int(fa["poc"]),
            "final_patch_guard_accept": "" if "patch" not in fa else int(fa["patch"]),
            "model": r["model"], "provider": r["provider"], "prompt_hash": r["prompt_hash"],
            "config_hash": r["config_hash"],
            "claimed_poc": sc.get("poc", ""), "claimed_patch": sc.get("patch", ""),
            "stratum": strata.get(r["task"]["task_id"], ""),
            **(_swarm_fields(r, run_json.parent) if swarm else {}),
        })
    out = results_root / "summary.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS + (SWARM_COLUMNS if any_swarm else []))
        w.writeheader()
        w.writerows(rows)
    return out
