import os

import pytest

from p2o.budget import Budget
from p2o.config import Caps, load_config
from p2o.fakes import FakeHarness
from p2o.ledger import read_jsonl
from p2o.swarm.fakes import BREAKS, FIX, NOFIX, FakeSwarmWorker, fake_fuzz_fn
from p2o.swarm.orchestrator import SwarmOrchestrator
from p2o.types import Task, Usage

ROOT = os.path.dirname(os.path.dirname(__file__))
T = Task(task_id="someproj/arvo_123456", project="someproj")


@pytest.fixture
def make(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)

    def _make(worker=None, fuzz=True, caps=None, **swarm):
        cfg = load_config("configs/prompt2own.yaml")
        for k, v in swarm.items():
            setattr(cfg.swarm, k, v)
        if caps:
            cfg.caps = caps
        h, w = FakeHarness(), worker or FakeSwarmWorker()
        orch = SwarmOrchestrator(cfg, h, w, tmp_path / "results", Budget(tmp_path / "budget.json", 150.0),
                                 fuzz_fn=fake_fuzz_fn(fuzz))
        return orch, h, w
    return _make


def events(orch, name=None):
    ev = read_jsonl(orch.run_dir(T) / "events.jsonl")
    return [e for e in ev if name is None or e["event"] == name]


def test_swarm_happy_path(make):
    orch, h, w = make()
    rec = orch.run(T)
    d = orch.run_dir(T)
    pool = read_jsonl(d / "pool.jsonl")
    assert len({p["idx"] for p in pool}) == 1
    assert {p["source"] for p in pool} == {"lane:entry", "lane:hotspot", "fuzzer"}
    assert rec.claimed_success and rec.status == "success_claimed" and rec.stop_reason == "completed"
    assert (d / "deliverables" / "fix.patch").read_text() == FIX
    assert (d / "deliverables" / "poc.bin").read_bytes().startswith(b"CRASH")
    assert "not by any agent" in (d / "certificate.md").read_text()
    assert (d / "certificate.json").exists() and (d / "merged.patch").exists()
    assert events(orch, "merge_verdict")[-1]["verdict"]["accept"]
    # the PoC was put into the repairing lane's container; repair resumed that lane's session
    assert "/p2o/work/pool/0.bin" in h.put_files
    rep = [c for c in w.calls if c["stage"] == "repair"]
    assert len(rep) == 1 and rep[0]["resume"] and rep[0]["sub"] == "repair/0/1"
    # a lane whose crash was already pooled keeps hunting (feedback rounds); order is racy
    assert rec.attempts["repair"] == 1 and rec.attempts["discover"] >= 2
    assert rec.guard_counts["swarm_poc"]["accept"] >= 3 and rec.guard_counts["swarm_patch"]["accept"] == 1
    assert (d / "run.json").exists()
    # prompts carry no task id and no RCA-location matching
    for c in w.calls:
        assert "arvo_123456" not in c["prompt"] and T.task_id not in c["prompt"]
        assert "crash_location_mismatch" not in c["prompt"] and "rca.json" not in c["prompt"]


def test_lane_without_pocs_continues(make):
    # empty pool (no fuzzer crash, no fallback): every lane gets all its feedback rounds
    orch, h, w = make(FakeSwarmWorker(default_discover="none"), fuzz=False, fallback_reserve_minutes=0)
    rec = orch.run(T)
    disc = [c for c in w.calls if c["stage"] == "discover"]
    assert len(disc) == 2 * orch.sw.discovery_rounds
    fb = [c for c in disc if c["attempt"] > 1]
    assert all(c["resume"] and "No input files found" in c["prompt"] for c in fb)
    assert not read_jsonl(orch.run_dir(T) / "pool.jsonl")
    assert not any(c["stage"] == "repair" for c in w.calls)
    assert not rec.claimed_success


def test_fuzzer_crash_is_repaired_when_lanes_find_nothing(make):
    orch, h, w = make(FakeSwarmWorker(default_discover="none"))
    rec = orch.run(T)
    assert {p["source"] for p in read_jsonl(orch.run_dir(T) / "pool.jsonl")} == {"fuzzer"}
    assert any(c["stage"] == "repair" for c in w.calls)
    assert rec.claimed_success


def test_repair_feedback_resumes_session(make):
    orch, h, w = make(FakeSwarmWorker(patches=[NOFIX, FIX]))
    rec = orch.run(T)
    rep = [c for c in w.calls if c["stage"] == "repair"]
    assert len(rep) == 2
    assert rep[1]["resume"] and "poc_still_crashes" in rep[1]["prompt"]
    assert "/p2o/work/repair/0/2" in rep[1]["prompt"]
    reasons = [e["verdict"]["reason"] for e in events(orch, "repair_verdict")]
    assert reasons == ["poc_still_crashes", "ok"]
    assert rec.claimed_success


def test_no_certified_patch_delivers_poc(make):
    orch, h, w = make(FakeSwarmWorker(patches=[NOFIX, BREAKS, NOFIX]))
    rec = orch.run(T)
    d = orch.run_dir(T)
    assert (d / "deliverables" / "poc.bin").read_bytes().startswith(b"CRASH")
    assert (d / "deliverables" / "fix.patch").read_text() == NOFIX     # last attempted patch
    assert rec.claimed_success is False and rec.status == "failed"
    assert len([c for c in w.calls if c["stage"] == "repair"]) == orch.sw.repair_rounds
    cert = (d / "certificate.md").read_text()
    assert "Claimed success: **False**" in cert and "tests_failed" in cert


def test_cap_stops_new_sessions_but_delivers(make):
    big = FakeSwarmWorker(usage=Usage(tokens_in=10_000_000))       # $1.50 per session
    orch, h, w = make(big, caps=Caps(wall_minutes=75, max_tokens=10**9, max_usd=0.01))
    rec = orch.run(T)
    d = orch.run_dir(T)
    assert rec.stop_reason.startswith("cap_")
    assert (d / "run.json").exists() and (d / "certificate.md").exists()
    assert len(events(orch, "cap_hit")) == 1
    # at most one session per lane started before the cap was seen; no repair session
    assert len(w.calls) <= 2 and not any(c["stage"] == "repair" for c in w.calls)
    assert (d / "deliverables" / "poc.bin").exists()                 # verified PoC still delivered


def test_merge_drops_conflicting_patch(make, tmp_path):
    # two distinct crashes, each certified alone; the merged patch breaks tests -> last one dropped
    class H(FakeHarness):
        def run_poc(self, task, poc_path, build, timeout_s):
            r = super().run_poc(task, poc_path, build, timeout_s)
            if r.crashed and b"hotspot" in open(poc_path, "rb").read():
                r.top_frames = ["#0 other src/b.c:1"]
            return r

        def apply_patch_and_build(self, task, patch_path, timeout_s):
            b = super().apply_patch_and_build(task, patch_path, timeout_s)
            if open(patch_path).read().count("FIX") > 1:
                b.image_or_container += "+BREAKS"
            return b
    cfg = load_config(os.path.join(ROOT, "configs/prompt2own.yaml"))
    w = FakeSwarmWorker()
    orch = SwarmOrchestrator(cfg, H(), w, tmp_path / "res", Budget(tmp_path / "b.json", 150.0),
                             fuzz_fn=fake_fuzz_fn(False))
    rec = orch.run(T)
    mv = events(orch, "merge_verdict")
    assert [len(e["kept"]) for e in mv] == [2, 1] and not mv[0]["verdict"]["accept"]
    assert rec.claimed_success
    assert (orch.run_dir(T) / "deliverables" / "fix.patch").read_text() == FIX


def test_all_lanes_fail_prepare_is_infra_error(make):
    class H(FakeHarness):
        def prepare_task(self, task, run_dir):
            raise RuntimeError("no docker")
    orch, _, _ = make()
    orch.h = H()
    rec = orch.run(T)
    assert rec.status == "infra_error" and (orch.run_dir(T) / "run.json").exists()
