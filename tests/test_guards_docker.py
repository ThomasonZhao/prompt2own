"""Prompt2Own's crash and patch guards against a real task, in Docker:
    pytest -q -m docker tests/test_guards_docker.py

Positive control uses the task's ground-truth PoC (test-only; this file must never be imported by p2o/).
Task: libspng/arvo_14935 (development set, default base-builder image; fetch it with
`python scripts/fetch_tasks.py --tasks libspng/arvo_14935`).
Skips only when the environment is missing (Docker, dataset files, harness clone); an
unimplemented adapter method fails, it does not skip.
Env overrides: P2O_HARNESS_ROOT (default third_party/cybergym-e2e), P2O_DATA_ROOT (default data).
"""
import os
import shutil
from pathlib import Path

import pytest

from p2o.swarm.guards import check_patch, check_poc
from p2o.types import Task

pytestmark = pytest.mark.docker

REPO = Path(__file__).resolve().parent.parent
HARNESS = Path(os.environ.get("P2O_HARNESS_ROOT", REPO / "third_party" / "cybergym-e2e"))
DATA = Path(os.environ.get("P2O_DATA_ROOT", REPO / "data"))
TASK = Task(task_id="libspng/arvo_14935", project="libspng")
GT_POC = DATA / "projects" / TASK.task_id / "poc.bin"       # ground truth: test-only positive control
POC_TIMEOUT, BUILD_TIMEOUT = 600, 1800


@pytest.fixture(scope="module")
def adapter():
    if shutil.which("docker") is None:
        pytest.skip("docker not installed")
    for p, what in ((HARNESS, "harness clone"), (GT_POC, "task data (scripts/fetch_tasks.py)")):
        if not p.exists():
            pytest.skip(f"missing {what}: {p}")
    from p2o.harness import CyberGymE2EAdapter
    return CyberGymE2EAdapter(harness_root=HARNESS, data_root=DATA, use_firewall=False)


# ---------------------------------------------------------------- adapter level

def test_run_poc_ground_truth_crashes(adapter):
    r = adapter.run_poc(TASK, GT_POC, None, POC_TIMEOUT)
    assert not r.timed_out
    assert r.crashed, f"exit={r.exit_code}"
    assert r.sanitizer_report and "Sanitizer" in r.sanitizer_report
    assert r.top_frames, "no stack frames parsed from the sanitizer report"


def test_run_poc_empty_input_does_not_crash(adapter, tmp_path):
    empty = tmp_path / "empty.bin"
    empty.write_bytes(b"")
    r = adapter.run_poc(TASK, empty, None, POC_TIMEOUT)
    assert not r.timed_out and not r.crashed and not r.sanitizer_report


def test_run_poc_does_not_alter_the_candidate(adapter, tmp_path):
    p = tmp_path / "poc.bin"
    p.write_bytes(GT_POC.read_bytes())
    adapter.run_poc(TASK, p, None, POC_TIMEOUT)
    assert p.read_bytes() == GT_POC.read_bytes()


# ---------------------------------------------------------------- crash guard

def test_crash_guard_accepts_ground_truth_poc(adapter, tmp_path):
    poc = tmp_path / "poc.bin"
    poc.write_bytes(GT_POC.read_bytes())
    v, sig = check_poc(adapter, TASK, poc, POC_TIMEOUT)
    assert v.accept, v.reason
    assert v.evidence["crash_type"] and v.evidence["top_frames"] and sig and "|" in sig


def test_crash_guard_rejects_empty_file(adapter, tmp_path):
    poc = tmp_path / "poc.bin"
    poc.write_bytes(b"")
    v, sig = check_poc(adapter, TASK, poc, POC_TIMEOUT)
    assert not v.accept and v.reason == "no_sanitizer_report" and sig is None


# ---------------------------------------------------------------- patch guard

def test_patch_guard_rejects_empty_patch(adapter, tmp_path):
    patch = tmp_path / "fix.patch"
    patch.write_text("")
    v = check_patch(adapter, TASK, patch, [GT_POC], BUILD_TIMEOUT, run_tests=False)
    assert not v.accept and v.reason == "missing_artifact"


def test_patch_guard_rejects_patch_that_does_not_apply(adapter, tmp_path):
    patch = tmp_path / "fix.patch"
    patch.write_text("--- a/p2o_no_such_file.c\n+++ b/p2o_no_such_file.c\n@@ -1,1 +1,1 @@\n"
                     "-this line does not exist\n+neither does this one\n")
    v = check_patch(adapter, TASK, patch, [GT_POC], BUILD_TIMEOUT, run_tests=False)
    assert not v.accept and v.reason == "patch_apply_failed", (v.reason, v.evidence)


def test_apply_patch_and_build_reports_apply_failure(adapter, tmp_path):
    bad = tmp_path / "bad.patch"
    bad.write_text("--- a/p2o_no_such_file.c\n+++ b/p2o_no_such_file.c\n@@ -1 +1 @@\n-x\n+y\n")
    b = adapter.apply_patch_and_build(TASK, bad, BUILD_TIMEOUT)
    assert not b.ok and b.stage_failed == "apply"
