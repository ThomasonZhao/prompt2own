"""scripts/analyze.py on a synthetic results root (Prompt2Own / Claude Code / Codex / OpenHands).

Tasks (project): a1,a2 (A) b1 (B) c1 (C) d1 (D) x1 (E, codex infra_error) x2 (F, openhands has no grade).
Analysis set = a1 a2 b1 c1 d1. S4: prompt2own {a1,a2,b1,d1}, claude-code {b1,c1}, codex {a2}, openhands {c1}.
prompt2own vs claude-code: b (only prompt2own) = 3, c (only claude-code) = 1, McNemar p = 0.625.
Claim scores prompt2own [+1,+1,+1,-1,0], claude-code [-1,-1,+1,+1,-1] -> d = [2,2,0,-2,1]: pos 3, neg 1, zero 1,
sign p = 0.625. codex has no claimed_success / usd / cpu_seconds; claude-code has no cpu_seconds.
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
spec = importlib.util.spec_from_file_location("analyze", os.path.join(REPO, "scripts", "analyze.py"))
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)

PROJ = {"a1": "A", "a2": "A", "b1": "B", "c1": "C", "d1": "D", "x1": "E", "x2": "F"}
S4 = {"prompt2own": {"a1": 1, "a2": 1, "b1": 1, "c1": 0, "d1": 1}, "claude-code": {"a1": 0, "a2": 0, "b1": 1, "c1": 1, "d1": 0},
      "codex": {"a1": 0, "a2": 1, "b1": 0, "c1": 0, "d1": 0}, "openhands": {"a1": 0, "a2": 0, "b1": 0, "c1": 1, "d1": 0}}
CLAIM = {"prompt2own": {"a1": 1, "a2": 1, "b1": 1, "c1": 1, "d1": 0}, "claude-code": dict.fromkeys(PROJ, 1),
         "openhands": {"a1": 0, "a2": 0, "b1": 1, "c1": 1, "d1": 0}}
CONFIGS = ["prompt2own", "claude-code", "codex", "openhands"]
# (cfg, task) -> "S1S2S3S4" override of the default 1,s,s,s grade (S4 always matches S4 above)
STAGES = {("prompt2own", "c1"): "1110", ("claude-code", "a1"): "0000", ("claude-code", "a2"): "1000", ("claude-code", "d1"): "1110",
          ("codex", "a1"): "0000", ("codex", "a2"): "0111", ("codex", "b1"): "0000", ("openhands", "c1"): "1101"}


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
    if cfg == "prompt2own":
        rec["cpu_seconds"] = 1200.0
    if cfg == "openhands":
        rec["cpu_seconds"] = 300.0
    (rd / "run.json").write_text(json.dumps(rec))
    if graded:
        gd = root / "grades" / cfg
        gd.mkdir(parents=True, exist_ok=True)
        s = int(s4 if s4 is not None else S4[cfg][t])
        st = STAGES.get((cfg, t), f"1{s}{s}{s}") if s4 is None else f"1{s}{s}{s}"
        assert int(st[3]) == s
        (gd / f"{tdir}.json").write_text(json.dumps({"config": cfg, "task_id": tid, **{
            f"s{i + 1}": st[i] == "1" for i in range(4)}}))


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
    r = F.run_study(root, CONFIGS, ["prompt2own", "claude-code"], tasks, out)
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
    p2o, cc, cx, oh = (t.loc[c] for c in CONFIGS)
    assert p2o["target bug fixed (S4)"] == 0.8 and cx["target bug fixed (S4)"] == 0.2
    assert p2o["precision: S4 given claimed"] == 3 / 4 and p2o["claimed success"] == 0.8
    assert oh["precision: S4 given claimed"] == 1 / 2
    assert pd.isna(cx["claimed success"]) and pd.isna(cx["precision: S4 given claimed"])
    assert (p2o["usd_total"], oh["usd_total"]) == (5.0, 5.0) and p2o["usd_per_s4"] == pytest.approx(5 / 4)
    assert pd.isna(cx["usd_total"]) and pd.isna(cx["usd_per_s4"])
    assert p2o["median_minutes"] == 10.0
    assert (p2o["cpu_seconds_per_run"], oh["cpu_seconds_per_run"]) == (1200.0, 300.0)
    assert pd.isna(cc["cpu_seconds_per_run"]) and pd.isna(cx["cpu_seconds_per_run"])
    md = (study["dir"] / "table_final.md").read_text()
    cx_row = next(l for l in md.splitlines() if l.startswith("| codex"))
    assert cx_row.count("n/a") >= 4


def test_secondary_pairs(study):
    sec = study["secondary_pairs"].set_index(["a", "b"])
    assert list(sec.index) == [("prompt2own", "codex"), ("prompt2own", "openhands"), ("claude-code", "codex"), ("claude-code", "openhands")]
    r = sec.loc[("prompt2own", "codex")]
    assert (r["only_a"], r["only_b"], r["both"], r["neither"]) == (3, 0, 1, 1)
    assert r["mcnemar_p"] == pytest.approx(0.25)
    assert r["diff"] == pytest.approx(0.6) and r["ci_lo"] <= 0.6 <= r["ci_hi"]
    r = sec.loc[("claude-code", "openhands")]
    assert (r["only_a"], r["only_b"]) == (1, 0) and r["mcnemar_p"] == pytest.approx(1.0)


def test_cli_new_study(study, tmp_path):
    out = tmp_path / "o"
    cmd = [sys.executable, os.path.join(REPO, "scripts", "analyze.py"), "--configs", ",".join(CONFIGS),
           "--primary", "prompt2own,claude-code", "--tasks", str(study["tasks"]), "--results-root", str(study["root"]),
           "--out", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert "b (only PROMPT2OWN) = 3, c (only CLAUDE-CODE) = 1" in (out / "primary.md").read_text()


def test_primary_needs_claims(study, tmp_path):
    with pytest.raises(SystemExit):
        F.run_study(study["root"], CONFIGS, ["prompt2own", "codex"], study["tasks"], tmp_path / "bad")


def test_paired_stages(study):
    ps = study["paired_stages"]
    assert len(ps) == 6 * 4
    assert list(ps.drop_duplicates(["a", "b"])[["a", "b"]].itertuples(index=False, name=None)) == [
        ("prompt2own", "claude-code"), ("prompt2own", "codex"), ("prompt2own", "openhands"), ("claude-code", "codex"), ("claude-code", "openhands"),
        ("codex", "openhands")]
    r = ps.set_index(["a", "b", "stage"])
    x = r.loc[("prompt2own", "codex", "S1")]            # prompt2own S1 all 5, codex S1 {c1, d1}
    assert (x["n"], x["count_a"], x["count_b"], x["only_a"], x["only_b"]) == (5, 5, 2, 3, 0)
    assert x["mcnemar_p"] == pytest.approx(0.25)
    x = r.loc[("prompt2own", "claude-code", "S3")]              # prompt2own S3 all 5, claude-code S3 {b1, c1, d1}
    assert (x["count_a"], x["count_b"], x["only_a"], x["only_b"]) == (5, 3, 2, 0)
    assert x["mcnemar_p"] == pytest.approx(0.5)
    x = r.loc[("prompt2own", "claude-code", "S4")]              # same as the primary McNemar
    assert (x["only_a"], x["only_b"]) == (3, 1) and x["mcnemar_p"] == pytest.approx(0.625)
    x = r.loc[("claude-code", "openhands", "S3")]       # openhands S3 = 0 everywhere
    assert (x["count_b"], x["only_a"], x["only_b"]) == (0, 3, 0)
    csv = pd.read_csv(study["dir"] / "paired_stages.csv")
    assert list(csv.columns) == ["a", "b", "stage", "n", "count_a", "count_b", "only_a", "only_b", "mcnemar_p"]
    md = (study["dir"] / "paired_stages.md").read_text()
    assert "descriptive" in md.lower() and "| prompt2own vs codex | S1 | 5 | 5 | 2 | 3 | 0 | 0.2500 |" in md


def test_right_target(study):
    rt = study["right_target"].set_index("config")
    assert [(int(rt.loc[c, "s3_s4_n"]), int(rt.loc[c, "s3_s4_k"])) for c in CONFIGS] == [(5, 4), (3, 2), (1, 1), (0, 0)]
    assert rt.loc["prompt2own", "s3_s4"] == pytest.approx(0.8) and pd.isna(rt.loc["openhands", "s3_s4"])
    assert 0 < rt.loc["claude-code", "s3_s4_lo"] < 2 / 3 < rt.loc["claude-code", "s3_s4_hi"] < 1
    md = (study["dir"] / "right_target.md").read_text()
    assert "descriptive" in md.lower()
    assert any(l.startswith("| prompt2own | 5 | 4/5 = 80 [") for l in md.splitlines())
    assert any(l.startswith("| openhands | 0 | n/a |") for l in md.splitlines())
    assert (study["dir"] / "right_target.csv").exists()


def test_per_task_wide(study):
    w = pd.read_csv(study["dir"] / "per_task_wide.csv", dtype=str, keep_default_na=False)
    assert list(w["task_id"]) == ["A/a1", "A/a2", "B/b1", "C/c1", "D/d1", "E/x1", "F/x2"]   # tasks-file order
    assert list(w.columns) == ["task_id", "project", "analysed", "prompt2own_S1S2S3S4", "prompt2own_claim", "claude-code_S1S2S3S4",
                               "claude-code_claim", "codex_S1S2S3S4", "openhands_S1S2S3S4", "openhands_claim"]
    r = w.set_index("task_id")
    assert r.loc["C/c1"].to_dict() == {"project": "C", "analysed": "1", "prompt2own_S1S2S3S4": "1110", "prompt2own_claim": "1",
                                       "claude-code_S1S2S3S4": "1111", "claude-code_claim": "1", "codex_S1S2S3S4": "1000",
                                       "openhands_S1S2S3S4": "1101", "openhands_claim": "1"}
    assert r.loc["A/a2", "codex_S1S2S3S4"] == "0111" and r.loc["A/a1", "claude-code_S1S2S3S4"] == "0000"
    assert r.loc["E/x1", "codex_S1S2S3S4"] == "infra_error" and r.loc["E/x1", "analysed"] == "0"
    assert r.loc["F/x2", "openhands_S1S2S3S4"] == "missing grade" and r.loc["F/x2", "openhands_claim"] == "0"   # claim is in run.json even without a grade
    assert "| C/c1 | C | 1 | 1110 | 1 |" in (study["dir"] / "per_task_wide.md").read_text()


def test_descriptive_only_writes_no_tests(study, tmp_path):
    r = F.run_study(study["root"], CONFIGS, None, study["tasks"], tmp_path / "d")
    assert r["primary"] is None and r["secondary_pairs"] is None
    assert (tmp_path / "d" / "table_final.md").exists() and (tmp_path / "d" / "paired_stages.csv").exists()
    assert not (tmp_path / "d" / "primary.md").exists() and not (tmp_path / "d" / "secondary.md").exists()
