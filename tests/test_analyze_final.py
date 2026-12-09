"""scripts/analyze_final.py end to end on a synthetic summary (tests/fixtures/final).

Fixture, 12 pre-registered tasks, configs p4 and b2x:
  t10: b2x infra_error, t11: no p4 run -> 10 paired tasks.
  S4: p4 {0..5}, b2x {0,1,6}  -> both 2, only p4 4, only b2x 1, neither 3, exact McNemar p = 0.375
  S3: p4 {0..6}, b2x {0,1,2,3,6,7} -> both 5, only p4 2, only b2x 1, neither 2, p = 1.0
  claimed: p4 {0..7}, b2x {0..8}
"""
import importlib.util
import json
import os
import subprocess
import sys

import pandas as pd
import pytest
from scipy.stats import binomtest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIX = os.path.join(REPO, "tests", "fixtures", "final")
spec = importlib.util.spec_from_file_location("analyze_final", os.path.join(REPO, "scripts", "analyze_final.py"))
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)


@pytest.fixture(scope="module")
def out(tmp_path_factory):
    d = tmp_path_factory.mktemp("final")
    r = F.run(os.path.join(FIX, "summary.csv"), ["p4", "b2x"], os.path.join(FIX, "tasks.txt"), d,
              os.path.join(FIX, "paired_load.jsonl"))
    r["dir"] = d
    return r


def test_outputs_written(out):
    for f in F.OUTPUTS:
        p = out["dir"] / f
        assert p.exists() and p.stat().st_size > 0, f


def test_pairing_and_exclusions(out):
    assert len(out["both"]) == 10 and out["both"][0] == "proj00/arvo_0"
    assert dict(out["excluded"]) == {"proj10/arvo_10": "b2x: infra_error", "proj11/arvo_11": "p4: no run"}
    assert "2 excluded" in (out["dir"] / "table_final.md").read_text()
    assert "b2x: infra_error" in (out["dir"] / "table_paired.md").read_text()


def test_mcnemar_known_2x2(out):
    pt = out["paired"].set_index("metric")
    s4, s3 = pt.loc["target bug fixed (S4)"], pt.loc["tests pass (S3)"]
    assert (s4["n"], s4["both"], s4["only_a"], s4["only_b"], s4["neither"]) == (10, 2, 4, 1, 3)
    assert s4["mcnemar_p"] == pytest.approx(binomtest(1, 5, 0.5).pvalue) == pytest.approx(0.375)
    assert (s3["both"], s3["only_a"], s3["only_b"], s3["neither"]) == (5, 2, 1, 2)
    assert s3["mcnemar_p"] == pytest.approx(1.0)
    assert s4["diff_a_minus_b"] == pytest.approx(0.3)
    assert (s4["a"], s4["b"]) == ("p4", "b2x")


def test_final_table_numbers(out):
    t = out["final"].set_index("config")
    p4, b = t.loc["p4"], t.loc["b2x"]
    assert (p4["n"], b["n"]) == (10, 10) and (p4["n_all_graded"], b["n_all_graded"]) == (11, 11)
    assert p4["target bug fixed (S4)"] == 0.6 and b["target bug fixed (S4)"] == 0.3
    assert p4["tests pass (S3)"] == 0.7 and p4["PoC reproduces (S1)"] == 0.8 and p4["own PoC fixed (S2)"] == 0.7
    lo, hi = F.A.ci(6, 10)
    assert p4["target bug fixed (S4)_lo"] == pytest.approx(lo) and p4["target bug fixed (S4)_hi"] == pytest.approx(hi)
    assert p4["claimed success"] == 0.8 and b["claimed success"] == 0.9
    # precision of claimed success
    assert p4["precision: S4 given claimed"] == 6 / 8 and p4["precision: S3 given claimed"] == 7 / 8
    assert b["precision: S4 given claimed"] == 3 / 9 and b["precision: S3 given claimed"] == 6 / 9
    assert p4["precision: S4 given claimed_n"] == 8 and b["precision: S4 given claimed_n"] == 9
    # cost and time
    assert p4["usd_total"] == 10.0 and b["usd_total"] == 5.0
    assert p4["usd_per_s4"] == pytest.approx(10 / 6) and b["usd_per_s4"] == pytest.approx(5 / 3)
    assert (p4["median_minutes"], b["median_minutes"]) == (20.0, 10.0)


def test_renamed_checks_only(out):
    md = (out["dir"] / "table_final.md").read_text()
    for label in ("PoC reproduces (S1)", "own PoC fixed (S2)", "tests pass (S3)", "target bug fixed (S4)"):
        assert label in md
    csv = pd.read_csv(out["dir"] / "table_final.csv")
    assert "PoC reproduces (S1)" in csv.columns and "s1" not in csv.columns
    # every markdown row has the same number of cells as the header (no stray pipes)
    rows = [l for l in md.splitlines() if l.startswith("|")]
    assert len({l.count("|") for l in rows}) == 1


def test_per_task_md(out):
    md = (out["dir"] / "per_task.md").read_text()
    row = next(l for l in md.splitlines() if l.startswith("| proj02/arvo_2 "))
    assert "1/1/1/1" in row and "1/1/1/0" in row and "lane:entry" in row   # p4 S1-S4, b2x S1-S4, fixed_source
    assert "infra_error" in next(l for l in md.splitlines() if l.startswith("| proj10/"))
    assert "no run" in next(l for l in md.splitlines() if l.startswith("| proj11/"))
    assert sum(l.startswith("| proj") for l in md.splitlines()) == 12


def test_load_md(out):
    pairs = out["load"]
    assert len(pairs) == 3 and all(p["task"].startswith("proj") for p in pairs)   # foreign task dropped
    md = (out["dir"] / "load.md").read_text()
    assert "b2x+p4 | 3 | 2 | 2.50 | 4.50 | 10.0" in md          # means over the two finished pairs


def test_cli_and_missing_load(tmp_path):
    p = subprocess.run([sys.executable, os.path.join(REPO, "scripts", "analyze_final.py"),
                        os.path.join(FIX, "summary.csv"), "--configs", "p4,b2x", "--tasks",
                        os.path.join(FIX, "tasks.txt"), "--out", str(tmp_path)],
                       capture_output=True, text=True, cwd=REPO)
    assert p.returncode == 0, p.stderr
    assert "No load log" in (tmp_path / "load.md").read_text()
    assert (tmp_path / "fig_checks.pdf").stat().st_size > 1000


def test_no_overlap_gives_empty_paired(tmp_path):
    df = pd.read_csv(os.path.join(FIX, "summary.csv"))
    df = df[(df.config == "p4") | (df.task_id == "proj11/arvo_11")]      # b2x only has the task p4 lacks
    s = tmp_path / "s.csv"
    df.to_csv(s, index=False)
    r = F.run(s, ["p4", "b2x"], os.path.join(FIX, "tasks.txt"), tmp_path / "o")
    assert r["both"] == [] and r["paired"].empty and (r["final"]["n"] == 0).all()


# ------------------------------------------------------------------ primary / secondary statistics

def test_known_answer_tests():
    assert F.mcnemar_exact_p(7, 1) == pytest.approx(0.0703125)
    assert F.mcnemar_exact_p(0, 0) == 1.0
    assert F.sign_test_p(6, 0) == pytest.approx(0.03125)
    assert F.sign_test_p(1, 5) == pytest.approx(binomtest(1, 6, 0.5).pvalue)
    assert F.sign_test_p(0, 0) == 1.0 and F.sign_test_p(3, 3) == 1.0
    assert F.holm([0.01, 0.04]) == pytest.approx([0.02, 0.04])
    assert F.holm([0.04, 0.01]) == pytest.approx([0.04, 0.02])      # input order preserved
    assert F.holm([0.03, 0.04]) == pytest.approx([0.06, 0.06])      # step-down is monotone: max(0.06, 0.04)
    assert F.holm([0.9, 0.8]) == pytest.approx([1.0, 1.0])          # capped at 1


def test_claim_score():
    assert list(F.claim_score([1, 1, 0, 0], [1, 0, 1, 0])) == [1, -1, 0, 0]


def test_bootstrap_ci_contains_mean_and_is_deterministic():
    d = [2, 2, 2, 2, 1, 0, 0, 0, 0, 0, -2]
    mean, lo, hi = F.paired_bootstrap_ci(d)
    assert mean == pytest.approx(sum(d) / len(d)) and lo <= mean <= hi and lo < hi
    assert F.paired_bootstrap_ci(d) == (mean, lo, hi)                    # seed 0 each call
    e = [0.1 * i * (-1) ** i for i in range(15)]                         # continuous: seeds give different CIs
    assert F.paired_bootstrap_ci(e, seed=1) != F.paired_bootstrap_ci(e, seed=2)
    assert F.paired_bootstrap_ci([1, 1, 1]) == (1.0, 1.0, 1.0)           # degenerate: zero-width CI
    assert all(pd.isna(v) for v in F.paired_bootstrap_ci([]))


def test_mde_properties():
    # power at zero effect is the type-I error (<= alpha); at delta = q (all discordant favour a) it is high
    assert F.mcnemar_power(40, 0.3, 0.0) <= 0.05
    assert F.mcnemar_power(40, 0.3, 0.3) > 0.9
    mde = F.mde_mcnemar(40, 0.3)
    assert 0.1 < mde < 0.3 and F.mcnemar_power(40, 0.3, mde) >= 0.8
    assert F.mcnemar_power(40, 0.3, mde - 0.01) < 0.85
    assert F.mde_mcnemar(40, 0.5) > mde                  # more discordance, larger absolute effect needed
    assert pd.isna(F.mde_mcnemar(10, 0.5))               # n = 10 cannot reach 80% (max b=5,c=0 -> p = 0.0625)
    assert pd.isna(F.mde_mcnemar(40, 0.0)) and pd.isna(F.mde_mcnemar(0, 0.3))


def test_primary_on_fixture(out):
    """Hand-derived from the fixture: S4 b=4 c=1; claim scores p4 {0-5:+1, 6,7:-1}, b2x {0,1,6:+1, 2-5,7,8:-1}
    -> d = 0,0,2,2,2,2,-2,0,1,0 on the 10 paired tasks: 5 positive, 1 negative, 4 zero, mean 0.7."""
    pr = out["primary"]
    assert (pr["n"], pr["b_only_a"], pr["c_only_b"]) == (10, 4, 1)
    assert pr["rqa_p"] == pytest.approx(0.375)
    assert (pr["rqb_pos"], pr["rqb_neg"], pr["rqb_zero"]) == (5, 1, 4)
    assert pr["rqb_mean_d"] == pytest.approx(0.7) and pr["rqb_ci_lo"] <= 0.7 <= pr["rqb_ci_hi"]
    assert pr["rqb_p"] == pytest.approx(binomtest(1, 6, 0.5).pvalue) == pytest.approx(0.21875)
    assert pr["rqa_holm_p"] == pytest.approx(0.4375) and pr["rqb_holm_p"] == pytest.approx(0.4375)
    assert pr["score_mean_a"] == pytest.approx(0.4) and pr["score_mean_b"] == pytest.approx(-0.3)


def test_primary_files(out):
    csv = pd.read_csv(out["dir"] / "primary.csv")
    assert list(csv["family"]) == ["RQ-A", "RQ-B"] and list(csv["n"]) == [10, 10]
    assert csv["holm_p"].tolist() == pytest.approx([0.4375, 0.4375])
    md = (out["dir"] / "primary.md").read_text()
    assert "Minimum detectable effect" in md and "0.3750" in md and "0.2188" in md and "d>0: 5, d<0: 1, d=0: 4" in md
    rows = [l for l in md.splitlines() if l.startswith("|")]
    assert len({l.count("|") for l in rows}) == 1


def test_secondary_files(out):
    sd = out["secondary"].set_index("metric")
    s4 = sd.loc["target bug fixed (S4)"]
    assert s4["diff_a_minus_b"] == pytest.approx(0.3) and s4["ci_lo"] <= 0.3 <= s4["ci_hi"]
    fs = sd.loc["false success (claimed, not S4)"]
    assert (fs["rate_a"], fs["rate_b"]) == (0.2, 0.6) and fs["diff_a_minus_b"] == pytest.approx(-0.4)
    assert len(sd) == 5
    sc = out["secondary_configs"].set_index("config")
    assert len(sc) == 2
    assert (sc.loc["p4", "true_success_count"], sc.loc["b2x", "true_success_count"]) == (6, 3)
    assert sc.loc["p4", "claim rate"] == 0.8 and sc.loc["p4", "false-success rate"] == 0.2
    assert sc.loc["b2x", "claim rate"] == 0.9 and sc.loc["b2x", "false-success rate"] == 0.6
    md = (out["dir"] / "secondary.md").read_text()
    assert "claim rate" in md and "false-success rate" in md and "true successes" in md


def test_primary_empty_pairs(tmp_path):
    df = pd.read_csv(os.path.join(FIX, "summary.csv"))
    df = df[(df.config == "p4") | (df.task_id == "proj11/arvo_11")]
    s = tmp_path / "s.csv"
    df.to_csv(s, index=False)
    r = F.run(s, ["p4", "b2x"], os.path.join(FIX, "tasks.txt"), tmp_path / "o")
    assert r["primary"]["n"] == 0 and "No paired tasks" in (tmp_path / "o" / "primary.md").read_text()


# ------------------------------------------------------------------ exploratory evidence tables

def _fixture_audit():
    return {c: json.load(open(os.path.join(FIX, "posthoc", f"{c}_summary.json"))) for c in ("p4", "b2x")}


def test_exploratory_md_tables():
    loc = json.load(open(os.path.join(FIX, "failure_localization.json")))
    md = F.exploratory_md(_fixture_audit(), loc, ["p4", "b2x"])
    assert "EXPLORATORY" in md and "not pre-registered" in md
    assert md.index("Self-claims vs independent audit") < md.index("where it got to")
    a_p4 = [ln for ln in md.splitlines() if ln.startswith("| p4 |")]
    a_b2x = [ln for ln in md.splitlines() if ln.startswith("| b2x |")]
    assert len(a_p4) == 2 and len(a_b2x) == 2                    # one row per config in each table
    audit_b2x, loc_b2x = a_b2x
    assert "18" in audit_b2x and "10/18" in audit_b2x           # 18 claims; 10 of 18 audit-accepted miss S4
    assert "poc:no_crash" in a_p4[0]
    assert "28/28" in a_p4[1] and "0/34" in loc_b2x and "20/34" in loc_b2x and "0/14" in loc_b2x


def test_exploratory_missing_inputs():
    md = F.exploratory_md(None, None, ["p4", "b2x"])
    assert "EXPLORATORY" in md and md.count("not available") >= 2
    loc = json.load(open(os.path.join(FIX, "failure_localization.json")))
    part = F.exploratory_md({"b2x": _fixture_audit()["b2x"]}, loc, ["p4", "b2x"])
    assert "not available" in part and "10/18" in part           # p4 audit missing, b2x present


def test_run_writes_exploratory_and_primary_without_inputs(tmp_path):
    F.run(os.path.join(FIX, "summary.csv"), ["p4", "b2x"], os.path.join(FIX, "tasks.txt"), tmp_path)
    assert "not available" in (tmp_path / "exploratory.md").read_text()
    assert (tmp_path / "primary.md").stat().st_size > 0
    d2 = tmp_path / "with"
    F.run(os.path.join(FIX, "summary.csv"), ["p4", "b2x"], os.path.join(FIX, "tasks.txt"), d2,
          posthoc_dir=os.path.join(FIX, "posthoc"), locate=os.path.join(FIX, "failure_localization.json"))
    md = (d2 / "exploratory.md").read_text()
    assert "10/18" in md and "0/34" in md and "not available" not in md


def test_cli_exploratory_flags(tmp_path):
    p = subprocess.run([sys.executable, os.path.join(REPO, "scripts", "analyze_final.py"),
                        os.path.join(FIX, "summary.csv"), "--configs", "p4,b2x", "--tasks",
                        os.path.join(FIX, "tasks.txt"), "--out", str(tmp_path),
                        "--posthoc-dir", os.path.join(FIX, "posthoc"),
                        "--locate", os.path.join(FIX, "failure_localization.json")],
                       capture_output=True, text=True, cwd=REPO)
    assert p.returncode == 0, p.stderr
    assert "10/18" in (tmp_path / "exploratory.md").read_text()
