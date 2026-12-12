"""Per-run certificate: the evidence trail behind a swarm run's claimed success.

Written only by the orchestrator, from guard verdicts. JSON for machines, Markdown for people.
"""
from __future__ import annotations

import json
from pathlib import Path

from ..types import now

STATEMENT = "Success is asserted by guard swarm_patch, not by any agent."


def _entry_dict(e) -> dict:
    return {"idx": e.idx, "sig": e.sig, "sources": list(e.sources), "poc": str(e.poc),
            "extra_pocs": [str(p) for p in e.extra_pocs],
            "report_excerpt": (e.report or "")[:1500], "top_frames": list(e.frames)[:8]}


def _deliverables(run_dir: Path) -> dict:
    d = run_dir / "deliverables"
    return {name: (str(d / name) if (d / name).exists() else None) for name in ("poc.bin", "fix.patch")}


def write_certificate(run_dir: Path, pool, repairs: list[dict], merged: dict) -> None:
    """repairs: one dict per repair round {idx, round, lane, patch, verdict{accept, reason, evidence, guard}};
    merged: {accept, reason, kept: [idx], dropped: [idx], verdict, patch}."""
    run_dir = Path(run_dir)
    crashes = [_entry_dict(e) for e in pool.ranked()]
    cert = {"written": now(), "statement": STATEMENT, "claimed_success": bool(merged.get("accept")),
            "crashes": crashes, "repairs": repairs, "merged": merged,
            "deliverables": _deliverables(run_dir)}
    (run_dir / "certificate.json").write_text(json.dumps(cert, indent=2, default=str))

    md = ["# Prompt2Own run certificate", "", STATEMENT, "",
          f"Claimed success: **{cert['claimed_success']}**", "", "## Verified crashes (guard swarm_poc)", ""]
    if not crashes:
        md.append("(none)")
    for c in crashes:
        md += [f"### Crash {c['idx']}: `{c['sig']}`", "",
               f"- sources: {', '.join(c['sources'])}",
               f"- PoC: `{c['poc']}` (+{len(c['extra_pocs'])} same-signature PoCs)", "",
               "```", c["report_excerpt"].strip() or "(no report)", "```", ""]
    md += ["## Repair rounds (guard swarm_patch)", ""]
    if not repairs:
        md.append("(none)")
    else:
        md += ["| crash | round | lane | verdict | reason |", "|---|---|---|---|---|"]
        for r in repairs:
            v = r.get("verdict") or {}
            md.append(f"| {r.get('idx')} | {r.get('round')} | {r.get('lane')} | "
                      f"{'accept' if v.get('accept') else 'reject'} | {v.get('reason', '')} |")
    md += ["", "## Merged patch", ""]
    mv = merged.get("verdict") or {}
    md += [f"- verdict: {'accept' if merged.get('accept') else 'reject'} ({merged.get('reason', '')})",
           f"- crashes fixed by the merged patch: {merged.get('kept', [])}",
           f"- dropped while merging: {merged.get('dropped', [])}",
           f"- evidence: `{json.dumps(mv.get('evidence', {}), default=str)[:500]}`", "",
           "## Deliverables", ""]
    for name, p in cert["deliverables"].items():
        md.append(f"- {name}: `{p}`" if p else f"- {name}: (none)")
    (run_dir / "certificate.md").write_text("\n".join(md) + "\n")
