"""P5 discovery flags: discover_template (+ LANE_FOCUS_P5), rich_reject_feedback,
fallback_reserve_minutes, announce_fuzzer_sigs. Defaults keep P4 behaviour."""
import os
import threading
import time
from pathlib import Path

import pytest

from p2o.budget import Budget
from p2o.config import load_config
from p2o.fakes import FakeHarness
from p2o.ledger import read_jsonl
from p2o.swarm.fakes import FakeSwarmWorker, fake_fuzz_fn
from p2o.swarm.orchestrator import SwarmOrchestrator
from p2o.types import PoCRun, Stage, Task

ROOT = os.path.dirname(os.path.dirname(__file__))
T = Task(task_id="someproj/arvo_123456", project="someproj")


@pytest.fixture
def make(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)

    def _make(worker=None, harness=None, fuzz_fn=None, **swarm):
        cfg = load_config("configs/p4.yaml")
        for k, v in swarm.items():
            setattr(cfg.swarm, k, v)
        h, w = harness or FakeHarness(), worker or FakeSwarmWorker()
        orch = SwarmOrchestrator(cfg, h, w, tmp_path / "results", Budget(tmp_path / "budget.json", 150.0),
                                 fuzz_fn=fuzz_fn or fake_fuzz_fn(False))
        return orch, h, w
    return _make


def events(orch, name):
    return [e for e in read_jsonl(orch.run_dir(T) / "events.jsonl") if e["event"] == name]


def _first_prompts(w):
    return {c["lane"]: c["prompt"] for c in reversed(w.calls) if c["stage"] == "discover"}


def test_p5_template_and_focus(make):
    orch, h, w = make(discover_template="swarm_discover_p5.md")
    orch.run(T)
    p = _first_prompts(w)
    for text in p.values():
        assert "find the memory-safety vulnerability" in text
        assert "different bugs" not in text and "as soon as you have one" in text
    assert "Prefer modules that other hunters" not in p["hotspot"]
    assert "Audit risky operations directly" in p["hotspot"]
    assert "Start at `LLVMFuzzerTestOneInput`" in p["entry"]


def test_p4_template_default(make):
    orch, h, w = make()
    assert orch.sw.discover_template == "swarm_discover.md"
    orch.run(T)
    p = _first_prompts(w)
    assert "different bugs" in p["entry"] and "Prefer modules that other hunters" in p["hotspot"]


class ExitHarness(FakeHarness):
    def run_poc(self, task, poc_path, build, timeout_s):
        r = super().run_poc(task, poc_path, build, timeout_s)
        if not r.crashed:
            return PoCRun(crashed=False, exit_code=1, seconds=2.5,
                          output_tail="+ /out/fuzzer /src/poc.bin\nINFO: parse error at offset 7")
        return r


def _feedback_prompts(w):
    return [c["prompt"] for c in w.calls if c["stage"] == "discover" and c["attempt"] == 2]


def test_rich_reject_feedback(make):
    orch, h, w = make(FakeSwarmWorker(default_discover="clean"), ExitHarness(), rich_reject_feedback=True)
    orch.run(T)
    fb = _feedback_prompts(w)
    assert fb and all("exit code 1" in p and "2.5 s" in p and "INFO: parse error at offset 7" in p for p in fb)


def test_plain_reject_feedback_default(make):
    orch, h, w = make(FakeSwarmWorker(default_discover="clean"), ExitHarness())
    orch.run(T)
    fb = _feedback_prompts(w)
    assert fb and all("rejected: no_sanitizer_report" in p and "exit code" not in p for p in fb)


def test_fallback_discovery_on_empty_pool(make):
    orch, h, w = make(FakeSwarmWorker(default_discover="none"), fallback_reserve_minutes=25)
    orch.run(T)
    ev = events(orch, "fallback_discovery")
    assert len(ev) == 1
    fb = [c for c in w.calls if c["stage"] == "discover" and c["sub"].startswith("fallback/")]
    assert len(fb) == 2 * orch.sw.discovery_rounds          # both lanes, full rounds again
    # deadline = wall cap - reserve: sessions are bounded by it
    assert all(c["timeout_s"] <= (orch.cfg.caps.wall_minutes - 25) * 60 for c in fb)


def test_fallback_finds_crash_then_repairs(make):
    class LateWorker(FakeSwarmWorker):
        def run(self, ws, stage, attempt, prompt, artifact_dir, prompt_hash, **kw):
            out = super().run(ws, stage, attempt, prompt, artifact_dir, prompt_hash, **kw)
            if stage == Stage.DISCOVER and kw["sub"].startswith("fallback/"):
                (Path(artifact_dir) / "pocs").mkdir(exist_ok=True)
                (Path(artifact_dir) / "pocs" / "a.bin").write_bytes(b"CRASH-late")
            return out
    orch, h, w = make(LateWorker(default_discover="none"), fallback_reserve_minutes=25)
    rec = orch.run(T)
    assert events(orch, "fallback_discovery") and rec.claimed_success


def test_no_fallback_by_default_or_when_pool_nonempty(make):
    orch, h, w = make(FakeSwarmWorker(default_discover="none"))
    orch.run(T)
    assert not events(orch, "fallback_discovery")
    orch2, h2, w2 = make(fallback_reserve_minutes=25)          # lanes crash: pool non-empty
    orch2.run(T)
    assert not events(orch2, "fallback_discovery")
    assert not any(c["sub"].startswith("fallback/") for c in w2.calls)


class FuzzFirstWorker(FakeSwarmWorker):
    """Round 1: no PoC. Round 2: releases the fuzzer, waits until its crash is pooled, then writes a
    PoC with the same signature."""

    def __init__(self, release: threading.Event):
        super().__init__(default_discover="none")
        self.release, self.pool_log = release, None

    def run(self, ws, stage, attempt, prompt, artifact_dir, prompt_hash, **kw):
        out = super().run(ws, stage, attempt, prompt, artifact_dir, prompt_hash, **kw)
        if stage == Stage.DISCOVER and attempt == 2:
            self.release.set()
            t_end = time.time() + 10
            while time.time() < t_end and not (self.pool_log.exists() and self.pool_log.read_text().strip()):
                time.sleep(0.01)
            (Path(artifact_dir) / "pocs").mkdir(exist_ok=True)
            (Path(artifact_dir) / "pocs" / "a.bin").write_bytes(b"CRASH-lane-known")
        return out


def _fuzz_first(make, **swarm):
    release = threading.Event()
    inner = fake_fuzz_fn(True)

    def fuzz(task, seconds, workers, seeds, out_dir):
        release.wait(timeout=10)
        return inner(task, seconds, workers, seeds, out_dir)
    orch, h, w = make(FuzzFirstWorker(release), fuzz_fn=fuzz, lanes=["entry"], **swarm)
    w.pool_log = orch.run_dir(T) / "pool.jsonl"
    return orch, h, w


def test_fuzzer_first_signature_counts_as_new_when_not_announced(make):
    orch, h, w = _fuzz_first(make, announce_fuzzer_sigs=False)
    rec = orch.run(T)
    disc = [c["attempt"] for c in w.calls if c["stage"] == "discover"]
    assert disc == [1, 2]                         # the lane's stop rule saw a new crash
    pv = [e for e in events(orch, "poc_verdict") if e["source"] == "lane:entry"]
    assert len(pv) == 1 and pv[0]["new"] is False  # the pool itself did not grow
    assert rec.claimed_success


def test_fuzzer_first_signature_announced_by_default(make):
    orch, h, w = _fuzz_first(make)
    orch.run(T)
    disc = [c for c in w.calls if c["stage"] == "discover"]
    assert [c["attempt"] for c in disc] == [1, 2, 3]
    assert "already in the verified pool" in disc[2]["prompt"]


def test_poc_line_new_for_fuzzer_sig():
    from p2o.types import Verdict
    v = Verdict(accept=True, reason="ok", guard="swarm_poc", evidence={"report_excerpt": "ERROR"})
    assert "a new verified crash" in SwarmOrchestrator._poc_line("a.bin", v, True)
