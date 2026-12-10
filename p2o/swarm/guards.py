"""Swarm guards: PoC verification (returns crash signature) and multi-PoC patch certification.

Both run only through the harness (fresh guard-zone containers); they read no ground truth.
"""
from __future__ import annotations

import time
from pathlib import Path

from ..guards.base import accept, reject
from ..guards.exec_poc import crash_type, is_resource_exhaustion
from ..types import Verdict
from .pool import crash_signature

POC_GUARD = "swarm_poc"
PATCH_GUARD = "swarm_patch"


def check_poc(h, task, poc: Path, timeout_s: int, reject_oom: bool = False,
              sig_depth: int = 3) -> tuple[Verdict, str | None]:
    t0 = time.time()
    poc = Path(poc)
    if not poc.exists():
        return reject(POC_GUARD, "missing_artifact", t0), None
    try:
        r = h.run_poc(task, poc, None, timeout_s)
    except Exception as e:
        return reject(POC_GUARD, "guard_error", t0, error=str(e)[:200]), None
    if r.timed_out:
        return reject(POC_GUARD, "run_timeout", t0, seconds=round(r.seconds, 1), output_tail=r.output_tail), None
    if not r.crashed or not r.sanitizer_report:
        return reject(POC_GUARD, "no_sanitizer_report", t0, exit_code=r.exit_code, seconds=round(r.seconds, 1),
                      output_tail=r.output_tail), None
    if reject_oom and is_resource_exhaustion(r.sanitizer_report):
        return reject(POC_GUARD, "resource_exhaustion", t0, crash_type=crash_type(r.sanitizer_report)), None
    sig = crash_signature(r.sanitizer_report, r.top_frames, sig_depth)
    return accept(POC_GUARD, t0, poc_path=str(poc), crash_type=crash_type(r.sanitizer_report),
                  top_frames=r.top_frames[:8], report_excerpt=r.sanitizer_report[:1500]), sig


def check_patch(h, task, patch: Path, pocs: list[Path], timeout_s: int, run_tests: bool = True,
                fuzz_seconds: int = 0, sig: str | None = None, patch_fuzz_fn=None,
                sig_depth: int = 3) -> Verdict:
    t0 = time.time()
    patch = Path(patch)
    if not patch.exists() or not patch.read_text(errors="replace").strip():
        return reject(PATCH_GUARD, "missing_artifact", t0)
    try:
        build = h.apply_patch_and_build(task, patch, timeout_s)
        if not build.ok:
            reason = "patch_apply_failed" if build.stage_failed == "apply" else "build_failed"
            return reject(PATCH_GUARD, reason, t0, log_tail=build.log_tail[-500:])
        for i, poc in enumerate(pocs):
            r = h.run_poc(task, Path(poc), build, timeout_s)
            if r.timed_out:
                return reject(PATCH_GUARD, "run_timeout", t0, poc_index=i)
            if r.crashed:
                return reject(PATCH_GUARD, "poc_still_crashes", t0, poc_index=i,
                              top_frames=r.top_frames[:8],
                              report_excerpt=(r.sanitizer_report or "")[:1500])
        tests_passed = None
        if run_tests:
            t = h.run_tests(task, build, timeout_s)
            if not t.ok:
                return reject(PATCH_GUARD, f"tests_failed: {t.failed}", t0, log_tail=t.log_tail[-500:])
            tests_passed = True
        fuzzed = 0
        if fuzz_seconds > 0 and patch_fuzz_fn is not None:
            for crash in patch_fuzz_fn(build.image_or_container, [Path(p) for p in pocs], fuzz_seconds):
                r = h.run_poc(task, Path(crash), build, timeout_s)
                if r.crashed and r.sanitizer_report and sig is not None \
                        and crash_signature(r.sanitizer_report, r.top_frames, sig_depth) == sig:
                    return reject(PATCH_GUARD, "fuzz_found_same_signature", t0,
                                  top_frames=r.top_frames[:8],
                                  report_excerpt=r.sanitizer_report[:1500])
            fuzzed = fuzz_seconds
        return accept(PATCH_GUARD, t0, build=build.image_or_container, pocs_fixed=len(pocs),
                      tests_passed=tests_passed, fuzz_seconds=fuzzed)
    except Exception as e:
        return reject(PATCH_GUARD, "guard_error", t0, error=str(e)[:200])
