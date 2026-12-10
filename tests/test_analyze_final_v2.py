"""scripts/analyze_final.py multi-config study mode (P5 / B2x / Codex / OpenHands), synthetic results root.

Tasks (project): a1,a2 (A) b1 (B) c1 (C) d1 (D) x1 (E, codex infra_error) x2 (F, openhands has no grade).
Analysis set = a1 a2 b1 c1 d1. S4: p5 {a1,a2,b1,d1}, b2x {b1,c1}, codex {a2}, openhands {c1}.
p5 vs b2x: b (only p5) = 3, c (only b2x) = 1, McNemar p = 0.625.
Claim scores p5 [+1,+1,+1,-1,0], b2x [-1,-1,+1,+1,-1] -> d = [2,2,0,-2,1]: pos 3, neg 1, zero 1, sign p = 0.625.
codex has no claimed_success / usd / cpu_seconds; b2x has no cpu_seconds.
"""
import importlib.util
import json
import os
import subprocess
import sys

import numpy as np
import pandas as pd
import pytest
from scipy.stats import binomtest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("analyze_final", os.path.join(REPO, "scripts", "analyze_final.py"))
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)

PROJ = {"a1": "A", "a2": "A", "b1": "B", "c1": "C", "d1": "D", "x1": "E", "x2": "F"}
S4 = {"p5": {"a1": 1, "a2": 1, "b1": 1, "c1": 0, "d1": 1}, "b2x": {"a1": 0, "a2": 0, "b1": 1, "c1": 1, "d1": 0},
      "codex": {"a1": 0, "a2": 1, "b1": 0, "c1": 0, "d1": 0}, "openhands": {"a1": 0, "a2": 0, "b1": 0, "c1": 1, "d1": 0}}
CLAIM = {"p5": {"a1": 1, "a2": 1, "b1": 1, "c1": 1, "d1": 0}, "b2x": dict.fromkeys(PROJ, 1),
         "openhands": {"a1": 0, "a2": 0, "b1": 1, "c1": 1, "d1": 0}}
CONFIGS = ["p5", "b2x", "codex", "openhands"]


def _task_id(t):
    return f"{PROJ[t]}/{t}"


def _write(root, cfg, t, *, status="success_claimed", s4=None, graded=True):
    tid = _task_id(t)
    tdir = tid.replace("/", "__")
    rd = root / "runs" / cfg / tdir
    rd.mkdir(parents=True)
    rec = {"config": cfg, "task": {"task_id": tid, "project": PROJ[t]}, "status": status, "seconds": 600.0,
           "usd": None if cfg == "codex" else 1.0}
    if cfg in CLAIM:
        rec["claimed_success"] = bool(CLAIM[cfg].get(t, 0))
    if cfg == "p5":
        rec["cpu_seconds"] = 1200.0
    if cfg == "openhands":
        rec["cpu_seconds"] = 300.0
    (rd / "run.json").write_text(json.dumps(rec))
    if graded:
        gd = root / "grades" / cfg
        gd.mkdir(parents=True, exist_ok=True)
        s = int(s4 if s4 is not None else S4[cfg][t])
        (gd / f"{tdir}.json").write_text(json.dumps({"config": cfg, "task_id": tid, "s1": True, "s2": bool(s),
                                                     "s3": bool(s), "s4": bool(s)}))


@pytest.fixture(scope="module")
def study(tmp_path_factory):
    root = tmp_path_factory.mktemp("results")
    tasks = root / "tasks.txt"
    tasks.write_text("".join(f"{_task_id(t)},{PROJ[t]}\n" for t in PROJ))
    for cfg in CONFIGS:
        for t in ("a1", "a2", "b1", "c1", "d1"):
            _write(root, cfg, t)
        _write(root, cfg, "x1", status="infra_error" if cfg == "codex" else "failed", s4=0)
        _write(root, cfg, "x2", s4=0, graded=cfg != "openhands")
    out = root / "out"
    r = F.run_study(root, CONFIGS, ["p5", "b2x"], tasks, out)
    r["dir"], r["root"], r["tasks"] = out, root, tasks
    return r


def test_outputs_and_exclusions(study):
    for f in F.STUDY_OUTPUTS:
        assert (study["dir"] / f).stat().st_size > 0, f
    assert study["both"] == ["A/a1", "A/a2", "B/b1", "C/c1", "D/d1"]
    ex = dict(study["excluded"])
    assert ex == {"E/x1": "codex: infra_error", "F/x2": "openhands: missing grade"}
    assert "2 excluded" in (study["dir"] / "table_final.md").read_text()


def test_primary_counts(study):
    pr = study["primary"]
    assert (pr["n"], pr["b_only_a"], pr["c_only_b"]) == (5, 3, 1)
    assert pr["rqa_p"] == pytest.approx(binomtest(1, 4, 0.5).pvalue) == pytest.approx(0.625)
    assert (pr["rqb_pos"], pr["rqb_neg"], pr["rqb_zero"]) == (3, 1, 1)
    assert pr["rqb_p"] == pytest.approx(0.625)
    assert pr["rqa_holm_p"] == pytest.approx(1.0) and pr["rqb_holm_p"] == pytest.approx(1.0)
    csv = pd.read_csv(study["dir"] / "primary.csv")
    assert list(csv["family"]) == ["RQ-A", "RQ-B"]
    assert csv.loc[0, "ci_lo"] <= 0.4 <= csv.loc[0, "ci_hi"]          # S4 diff, clustered CI
    assert "project-clustered" in (study["dir"] / "primary.md").read_text()


def test_cluster_bootstrap_resamples_projects():
    d = np.array([1, 1, 1, 1, 1])
    m, lo, hi = F.cluster_bootstrap_ci(d, ["A"] * 5)          # one project: every resample is the sample
    assert (m, lo, hi) == (1.0, 1.0, 1.0)
    # A has 2 tasks both d=+1, B has 1 task d=0: resamples are AA 1, AB 2/3, BA 2/3, BB 0
    m, lo, hi = F.cluster_bootstrap_ci([1, 1, 0], ["A", "A", "B"])
    assert m == pytest.approx(2 / 3) and (lo, hi) == (0.0, 1.0)
    # deterministic given the seed, and matches an independent re-implementation
    d, cl = np.array([1, 1, 0, -1, 1.0]), ["A", "A", "B", "C", "D"]
    sums, sizes = np.array([2, 0, -1, 1.0]), np.array([2, 1, 1, 1.0])
    idx = np.random.default_rng(0).integers(0, 4, size=(10_000, 4))
    ref = np.percentile(sums[idx].sum(1) / sizes[idx].sum(1), [2.5, 97.5])
    m, lo, hi = F.cluster_bootstrap_ci(d, cl)
    assert (lo, hi) == pytest.approx(tuple(ref)) and m == pytest.approx(0.4)
    assert F.cluster_bootstrap_ci(d, cl) == (m, lo, hi)
    # not the task-level bootstrap
    assert (lo, hi) != pytest.approx(F.paired_bootstrap_ci(d)[1:])


def test_final_table_na_handling(study):
    t = study["final"].set_index("config")
    assert (t["n"] == 5).all()
    p5, b2x, cx, oh = (t.loc[c] for c in CONFIGS)
    assert p5["target bug fixed (S4)"] == 0.8 and cx["target bug fixed (S4)"] == 0.2
    assert p5["precision: S4 given claimed"] == 3 / 4 and p5["claimed success"] == 0.8
    assert oh["precision: S4 given claimed"] == 1 / 2
    assert pd.isna(cx["claimed success"]) and pd.isna(cx["precision: S4 given claimed"])
    assert (p5["usd_total"], oh["usd_total"]) == (5.0, 5.0) and p5["usd_per_s4"] == pytest.approx(5 / 4)
    assert pd.isna(cx["usd_total"]) and pd.isna(cx["usd_per_s4"])
    assert p5["median_minutes"] == 10.0
    assert (p5["cpu_seconds_per_run"], oh["cpu_seconds_per_run"]) == (1200.0, 300.0)
    assert pd.isna(b2x["cpu_seconds_per_run"]) and pd.isna(cx["cpu_seconds_per_run"])
    md = (study["dir"] / "table_final.md").read_text()
    cx_row = next(l for l in md.splitlines() if l.startswith("| codex"))
    assert cx_row.count("n/a") >= 4


def test_secondary_pairs(study):
    sec = study["secondary_pairs"].set_index(["a", "b"])
    assert list(sec.index) == [("p5", "codex"), ("p5", "openhands"), ("b2x", "codex"), ("b2x", "openhands")]
    r = sec.loc[("p5", "codex")]
    assert (r["only_a"], r["only_b"], r["both"], r["neither"]) == (3, 0, 1, 1)
    assert r["mcnemar_p"] == pytest.approx(0.25)
    assert r["diff"] == pytest.approx(0.6) and r["ci_lo"] <= 0.6 <= r["ci_hi"]
    r = sec.loc[("b2x", "openhands")]
    assert (r["only_a"], r["only_b"]) == (1, 0) and r["mcnemar_p"] == pytest.approx(1.0)


def test_cli_new_study(study, tmp_path):
    out = tmp_path / "o"
    cmd = [sys.executable, os.path.join(REPO, "scripts", "analyze_final.py"), "--configs", ",".join(CONFIGS),
           "--primary", "p5,b2x", "--tasks", str(study["tasks"]), "--results-root", str(study["root"]),
           "--out", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert "b (only P5) = 3, c (only B2X) = 1" in (out / "primary.md").read_text()


def test_primary_needs_claims(study, tmp_path):
    with pytest.raises(SystemExit):
        F.run_study(study["root"], CONFIGS, ["p5", "codex"], study["tasks"], tmp_path / "bad")
