"""scripts/posthoc_guard.py: aggregation of guard verdicts on baseline deliverables (FakeHarness, no Docker).

FakeHarness: a PoC crashes iff its bytes start with b"CRASH"; a patch fixes it iff the text contains "FIX"
(tests fail iff it contains "BREAKS").
"""
import importlib.util
import json
import os
import subprocess
import sys

import pytest

from p2o.fakes import FakeHarness

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("posthoc_guard", os.path.join(REPO, "scripts", "posthoc_guard.py"))
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)

GOOD, NOFIX, BREAKS = "+FIX\n", "+nothing\n", "+FIX BREAKS\n"

# name: (poc bytes | None, patch text | None, claimed, grader s4)
RUNS = {
    "a__arvo_1": (b"CRASH-1", GOOD, True, True),        # guard accepts
    "b__arvo_2": (b"CRASH-2", NOFIX, True, False),      # claimed; PoC still crashes patched build
    "c__arvo_3": (b"just-fine", GOOD, True, False),     # claimed; PoC does not crash the vulnerable build
    "d__arvo_4": (None, None, True, False),             # claimed with no deliverables at all
    "e__arvo_5": (b"CRASH-5", None, True, False),       # claimed, PoC only, no patch
    "f__arvo_6": (b"CRASH-6", BREAKS, True, True),      # claimed; tests fail in the guard but grader S4 = pass
    "g__arvo_7": (b"CRASH-7", GOOD, False, True),       # not claimed, guard accepts
}


@pytest.fixture
def root(tmp_path):
    for name, (poc, patch, claimed, s4) in RUNS.items():
        d = tmp_path / "runs" / "b2x" / name
        (d / "deliverables").mkdir(parents=True)
        proj, rest = name.split("__")
        (d / "run.json").write_text(json.dumps({"task": {"task_id": f"{proj}/{rest}", "project": proj},
                                                "claimed_success": claimed, "status": "success_claimed" if claimed
                                                else "failed"}))
        if poc is not None:
            (d / "deliverables" / "poc.bin").write_bytes(poc)
        if patch is not None:
            (d / "deliverables" / "fix.patch").write_text(patch)
        g = tmp_path / "grades" / "b2x"
        g.mkdir(parents=True, exist_ok=True)
        (g / f"{name}.json").write_text(json.dumps({"s1": 1, "s2": 1, "s3": 1, "s4": int(s4)}))
    return tmp_path


def test_verdicts_per_run(root):
    runs = {r["dir_name"]: r for r in P.list_runs(root, "b2x")}
    rec = {n: P.check_run(FakeHarness(), r) for n, r in runs.items()}
    assert rec["a__arvo_1"]["guard_accept"] and rec["a__arvo_1"]["poc_verdict"]["signature"]
    assert rec["b__arvo_2"]["patch_verdict"]["reason"] == "poc_still_crashes"
    assert rec["c__arvo_3"]["poc_verdict"]["reason"] == "no_sanitizer_report"
    assert rec["c__arvo_3"]["patch_verdict"]["reason"] == "poc_rejected"      # patch not checked
    assert rec["d__arvo_4"]["poc_verdict"]["reason"] == "missing_artifact" and not rec["d__arvo_4"]["guard_accept"]
    assert rec["e__arvo_5"]["patch_verdict"]["reason"] == "missing_artifact"
    assert rec["f__arvo_6"]["patch_verdict"]["reason"].startswith("tests_failed")


def test_aggregate_counts_rejected_self_claims(root):
    s = P.run_posthoc(FakeHarness(), root, "b2x", parallel=2)
    assert (s["n_checked"], s["n_claimed"]) == (7, 6)
    assert (s["n_claimed_guard_accepts"], s["n_claimed_guard_rejects"]) == (1, 5)
    assert s["claimed_reject_rate"] == pytest.approx(5 / 6)
    assert s["reject_reasons"] == {"patch:poc_still_crashes": 1, "poc:no_sanitizer_report": 1,
                                   "poc:missing_artifact": 1, "patch:missing_artifact": 1,
                                   "patch:tests_failed: 1": 1}
    assert (s["n_unclaimed"], s["n_unclaimed_guard_accepts"]) == (1, 1)
    # cross-tab against the grader's S4 (post hoc, grader files exist): f is a guard false-reject
    x = s["vs_grader_among_claimed"]
    assert x == {"n_graded": 6, "guard_accept_and_s4": 1, "guard_accept_not_s4": 0,
                 "guard_reject_and_s4": 1, "guard_reject_not_s4": 4}
    assert json.loads((root / "posthoc" / "b2x_summary.json").read_text())["n_claimed_guard_rejects"] == 5
    one = json.loads((root / "posthoc" / "b2x" / "a__arvo_1.json").read_text())
    assert one["task_id"] == "a/arvo_1" and one["guard_accept"] is True


def test_existing_results_are_reused_unless_forced(root):
    P.run_posthoc(FakeHarness(), root, "b2x")

    class Boom(FakeHarness):
        def run_poc(self, *a, **k):
            raise AssertionError("must not be called")
    s = P.run_posthoc(Boom(), root, "b2x")                      # all cached
    assert s["n_claimed_guard_rejects"] == 5
    s = P.run_posthoc(Boom(), root, "b2x", force=True)          # guard_error -> counted as rejections
    assert s["n_claimed_guard_accepts"] == 0


def test_dry_run_lists_without_harness(root, tmp_path):
    lines = P.dry_run(root, "b2x", None)
    assert len(lines) == 7
    assert any("a/arvo_1: claimed=1 poc=1 patch=1 -> check_poc + check_patch" in l for l in lines)
    assert any("d/arvo_4" in l and "no poc.bin" in l for l in lines)
    tasks = ["g/arvo_7", "a/arvo_1"]
    assert [l.split(":")[0] for l in P.dry_run(root, "b2x", tasks)] == tasks      # task-file order
    p = subprocess.run([sys.executable, os.path.join(REPO, "scripts", "posthoc_guard.py"), "--results", str(root),
                        "--dry-run"], capture_output=True, text=True, cwd=REPO)
    assert p.returncode == 0, p.stderr
    assert "dry run: 7 run(s) would be checked" in p.stdout
    assert not (root / "posthoc").exists()                      # dry run writes nothing


def test_dry_run_no_runs(tmp_path):
    p = subprocess.run([sys.executable, os.path.join(REPO, "scripts", "posthoc_guard.py"), "--results",
                        str(tmp_path), "--dry-run"], capture_output=True, text=True, cwd=REPO)
    assert p.returncode == 0 and "no finished b2x runs" in p.stdout
