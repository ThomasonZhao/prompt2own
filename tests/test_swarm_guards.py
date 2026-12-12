from pathlib import Path

from p2o.fakes import FakeHarness
from p2o.swarm.guards import check_patch, check_poc
from p2o.types import Task

T = Task(task_id="x/1", project="x")


def _f(tmp_path, name, data):
    p = tmp_path / name
    p.write_bytes(data if isinstance(data, bytes) else data.encode())
    return p


def test_check_poc_accepts_crash(tmp_path):
    v, sig = check_poc(FakeHarness(), T, _f(tmp_path, "p", b"CRASH1"), 10)
    assert v.accept and v.guard == "swarm_poc"
    assert sig.startswith("AddressSanitizer:heap-buffer-overflow|parse")
    assert v.evidence["top_frames"]


def test_check_poc_rejects_clean(tmp_path):
    v, sig = check_poc(FakeHarness(), T, _f(tmp_path, "p", b"fine"), 10)
    assert not v.accept and v.reason == "no_sanitizer_report" and sig is None


def test_check_poc_missing(tmp_path):
    v, sig = check_poc(FakeHarness(), T, tmp_path / "nope", 10)
    assert v.reason == "missing_artifact" and sig is None


def test_patch_guard_all_pocs(tmp_path):
    pocs = [_f(tmp_path, "a", b"CRASH1"), _f(tmp_path, "b", b"CRASH2")]
    v = check_patch(FakeHarness(), T, _f(tmp_path, "p.patch", "+FIX\n"), pocs, 10)
    assert v.accept and v.guard == "swarm_patch"
    assert v.evidence["pocs_fixed"] == 2 and v.evidence["tests_passed"] is True


def test_patch_guard_rejects_moved_crash(tmp_path):
    pocs = [_f(tmp_path, "a", b"CRASH1")]
    v = check_patch(FakeHarness(), T, _f(tmp_path, "p.patch", "+nothing\n"), pocs, 10)
    assert not v.accept and v.reason == "poc_still_crashes"
    assert v.evidence["poc_index"] == 0


def test_patch_guard_tests_fail(tmp_path):
    pocs = [_f(tmp_path, "a", b"CRASH1")]
    v = check_patch(FakeHarness(), T, _f(tmp_path, "p.patch", "+FIX BREAKS\n"), pocs, 10)
    assert not v.accept and v.reason.startswith("tests_failed")


def test_patch_guard_apply_and_empty(tmp_path):
    pocs = [_f(tmp_path, "a", b"CRASH1")]
    v = check_patch(FakeHarness(), T, _f(tmp_path, "p.patch", "+BADAPPLY\n"), pocs, 10)
    assert v.reason == "patch_apply_failed"
    v = check_patch(FakeHarness(), T, _f(tmp_path, "e.patch", "  \n"), pocs, 10)
    assert v.reason == "missing_artifact"
    v = check_patch(FakeHarness(), T, tmp_path / "none.patch", pocs, 10)
    assert v.reason == "missing_artifact"


def test_patch_guard_fuzz_same_signature(tmp_path):
    pocs = [_f(tmp_path, "a", b"CRASH1")]
    patch = _f(tmp_path, "p.patch", "+FIX\n")
    # fuzz crash file that the (fake) patched build treats as non-crashing -> accepted
    seen = {}

    def fuzz_ok(build_image, seeds, seconds):
        seen["args"] = (build_image, list(seeds), seconds)
        return [_f(tmp_path, "f1", b"harmless")]
    v = check_patch(FakeHarness(), T, patch, pocs, 10, fuzz_seconds=5, sig="S", patch_fuzz_fn=fuzz_ok)
    assert v.accept and v.evidence["fuzz_seconds"] == 5
    assert seen["args"][0] == "FIX" and seen["args"][2] == 5

    # a fuzz crash that still crashes on the patched build with matching sig -> rejected
    class H(FakeHarness):
        def run_poc(self, task, poc_path, build, timeout_s):
            r = super().run_poc(task, poc_path, build, timeout_s)
            if Path(poc_path).name == "f2":
                return r.model_copy(update={"crashed": True, "sanitizer_report": "ERROR: AddressSanitizer: heap-buffer-overflow",
                                            "top_frames": ["#0 parse a.c:1"]})
            return r
    v = check_patch(H(), T, patch, pocs, 10, fuzz_seconds=5,
                    sig="AddressSanitizer:heap-buffer-overflow|parse",
                    patch_fuzz_fn=lambda b, s, n: [_f(tmp_path, "f2", b"x")])
    assert not v.accept and v.reason == "fuzz_found_same_signature"
