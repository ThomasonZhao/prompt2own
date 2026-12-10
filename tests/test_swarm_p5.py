"""P5 scheduling flags (repair_spread, stop_discovery_on_stall, repair_minutes_per_build_minute).
All default off: a config without the keys must behave exactly like P4."""
import json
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
from p2o.swarm.orchestrator import SwarmOrchestrator, last_compile_seconds
from p2o.types import Stage, Task

ROOT = os.path.dirname(os.path.dirname(__file__))
T = Task(task_id="someproj/arvo_123456", project="someproj")


class TwoCrashHarness(FakeHarness):
    """PoCs containing b"second" crash with a different stack -> a second pool signature."""

    def run_poc(self, task, poc_path, build, timeout_s):
        r = super().run_poc(task, poc_path, build, timeout_s)
        if r.crashed and b"second" in Path(poc_path).read_bytes():
            r.top_frames = ["#0 other src/b.c:1"]
        return r


class TwoCrashWorker(FakeSwarmWorker):
    """Lane `hotspot` writes two distinct crashes (a.bin, b.bin) in one discovery round."""

    def run(self, ws, stage, attempt, prompt, artifact_dir, prompt_hash, **kw):
        out = super().run(ws, stage, attempt, prompt, artifact_dir, prompt_hash, **kw)
        if stage == Stage.DISCOVER and Path(ws.run_dir).name == "hotspot":
            (Path(artifact_dir) / "pocs" / "b.bin").write_bytes(b"CRASH-second")
        return out


@pytest.fixture
def make(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)

    def _make(worker=None, harness=None, fuzz_fn=None, cfg_path="configs/p4.yaml", **swarm):
        cfg = load_config(cfg_path)
        for k, v in swarm.items():
            setattr(cfg.swarm, k, v)
        h, w = harness or FakeHarness(), worker or FakeSwarmWorker()
        orch = SwarmOrchestrator(cfg, h, w, tmp_path / "results", Budget(tmp_path / "budget.json", 150.0),
                                 fuzz_fn=fuzz_fn or fake_fuzz_fn(False))
        return orch, h, w
    return _make


def events(orch, name):
    return [e for e in read_jsonl(orch.run_dir(T) / "events.jsonl") if e["event"] == name]


def _two_crash(make, **swarm):
    w = TwoCrashWorker(discover={"entry": "none"})
    return make(w, TwoCrashHarness(), **swarm)


def test_p5_flags_default_off_matches_p4(make):
    orch, h, w = _two_crash(make)
    sw = orch.sw
    assert (sw.repair_spread, sw.stop_discovery_on_stall, sw.repair_minutes_per_build_minute) == (False, False, 0.0)
    rec = orch.run(T)
    # P4: both entries go to their finder lane and run serially there
    assert [e["lane"] for e in events(orch, "repair_assign")] == ["hotspot", "hotspot"]
    rep = [c for c in w.calls if c["stage"] == "repair"]
    assert {c["lane"] for c in rep} == {"hotspot"}
    assert all(c["timeout_s"] == sw.repair_session_minutes * 60 for c in rep)
    # P4: a lane keeps hunting through all its rounds even after the pool is non-empty
    entry_disc = [c for c in w.calls if c["stage"] == "discover" and c["lane"] == "entry"]
    assert len(entry_disc) == sw.discovery_rounds
    assert not events(orch, "discovery_stall") and not events(orch, "repair_timeout")
    assert rec.claimed_success


def test_spread_two_entries_two_lanes(make):
    orch, h, w = _two_crash(make, repair_spread=True)
    rec = orch.run(T)
    pool = read_jsonl(orch.run_dir(T) / "pool.jsonl")
    assert len({p["idx"] for p in pool}) == 2 and {p["source"] for p in pool} == {"lane:hotspot"}
    assert [e["lane"] for e in events(orch, "repair_assign")] == ["hotspot", "entry"]
    rep = [c for c in w.calls if c["stage"] == "repair"]
    assert sorted(c["lane"] for c in rep) == ["entry", "hotspot"]
    assert rec.claimed_success


def test_spread_single_lane(make):
    orch, h, w = _two_crash(make, repair_spread=True, lanes=["hotspot"])
    rec = orch.run(T)
    assert [e["lane"] for e in events(orch, "repair_assign")] == ["hotspot", "hotspot"]
    assert {c["lane"] for c in w.calls if c["stage"] == "repair"} == {"hotspot"}
    assert rec.claimed_success


class StallWorker(FakeSwarmWorker):
    """Lane round 1: no PoC. Round 2: releases the fuzzer, waits until its crash is pooled, then
    writes a PoC with the same signature (a known crash). Deterministic ordering."""

    def __init__(self, pool_log: Path, release: threading.Event):
        super().__init__(default_discover="none")
        self.pool_log, self.release = pool_log, release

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


def _stall_setup(make, **swarm):
    release = threading.Event()
    inner = fake_fuzz_fn(True)

    def fuzz(task, seconds, workers, seeds, out_dir):
        release.wait(timeout=10)
        return inner(task, seconds, workers, seeds, out_dir)
    # pool.jsonl lives in the run dir, known only once the orchestrator exists
    orch, h, w = make(StallWorker(Path("/nonexistent"), release), fuzz_fn=fuzz, lanes=["entry"], **swarm)
    w.pool_log = orch.run_dir(T) / "pool.jsonl"
    return orch, h, w


def test_stop_on_stall(make):
    orch, h, w = _stall_setup(make, stop_discovery_on_stall=True)
    rec = orch.run(T)
    disc = [c for c in w.calls if c["stage"] == "discover"]
    assert [c["attempt"] for c in disc] == [1, 2]              # no round 3
    pv = [e for e in events(orch, "poc_verdict") if e["source"] == "lane:entry"]
    assert len(pv) == 1 and pv[0]["new"] is False             # round 2 found a known signature
    assert len(events(orch, "discovery_stall")) == 1
    assert rec.claimed_success


def test_stall_flag_off_keeps_hunting(make):
    orch, h, w = _stall_setup(make)
    orch.run(T)
    disc = [c for c in w.calls if c["stage"] == "discover"]
    assert [c["attempt"] for c in disc] == [1, 2, 3]


def _build_log(path: Path, rows: list[dict]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    return path


def test_last_compile_seconds(tmp_path):
    log = _build_log(tmp_path / "builds.jsonl", [
        {"task_id": T.task_id, "exit_code": 0, "compile_seconds": 300.0},
        {"task_id": "other/arvo_1", "exit_code": 0, "compile_seconds": 999.0},
        {"task_id": T.task_id, "exit_code": 0, "compile_seconds": 600.0},
        {"task_id": T.task_id, "exit_code": 2, "compile_seconds": 5.0},      # failed build: ignored
    ])
    with open(log, "a") as f:
        f.write("{not json\n")
    assert last_compile_seconds(log, T.task_id) == 600.0
    assert last_compile_seconds(log, "nobody/arvo_2") == 0.0
    assert last_compile_seconds(tmp_path / "missing.jsonl", T.task_id) == 0.0
    assert last_compile_seconds(None, T.task_id) == 0.0


def test_repair_minutes_scaled(make, tmp_path):
    orch, h, w = make(repair_minutes_per_build_minute=2.0)
    orch.build_log = _build_log(tmp_path / "builds.jsonl",
                                [{"task_id": T.task_id, "exit_code": 0, "compile_seconds": 600.0}])
    orch.run(T)
    rep = [c for c in w.calls if c["stage"] == "repair"]
    assert rep and all(c["timeout_s"] == 1200 for c in rep)
    assert "hard limit of 20 minutes" in rep[0]["prompt"]
    ev = events(orch, "repair_timeout")
    assert ev and ev[0]["seconds"] == 1200 and ev[0]["compile_seconds"] == 600.0


def test_repair_minutes_floor_and_unknown(make, tmp_path):
    # fast build: k * build < fixed -> fixed; unknown build time -> fixed
    orch, h, w = make(repair_minutes_per_build_minute=2.0)
    orch.build_log = _build_log(tmp_path / "builds.jsonl",
                                [{"task_id": T.task_id, "exit_code": 0, "compile_seconds": 60.0}])
    orch.run(T)
    fixed = orch.sw.repair_session_minutes * 60
    assert all(c["timeout_s"] == fixed for c in w.calls if c["stage"] == "repair")
    orch2, h2, w2 = make(repair_minutes_per_build_minute=2.0)
    orch2.build_log = tmp_path / "none.jsonl"
    orch2.run(T)
    assert all(c["timeout_s"] == fixed for c in w2.calls if c["stage"] == "repair")


def test_fake_harness_has_no_build_log(make):
    orch, h, w = make(repair_minutes_per_build_minute=2.0)
    assert orch.build_log is None                    # FakeHarness: never reads the real results/ log
    orch.run(T)
    fixed = orch.sw.repair_session_minutes * 60
    assert all(c["timeout_s"] == fixed for c in w.calls if c["stage"] == "repair")


def test_p5_yaml(monkeypatch):
    """P5 = all P5 flags on; caps, model and prices identical to P4 (fair comparison)."""
    monkeypatch.chdir(ROOT)
    p4, p5 = load_config("configs/p4.yaml"), load_config("configs/p5.yaml")
    assert p5.id == "p5" and p5.mode == "swarm"
    s = p5.swarm
    assert (s.triage, s.merge, s.sig_depth, s.reject_oom, s.max_repairs, s.discover_template,
            s.announce_fuzzer_sigs, s.fallback_reserve_minutes) == (
        "p5", "apply", 2, True, 6, "swarm_discover_p5.md", False, 25)
    assert (p5.caps, p5.model, p5.prices_per_mtok, p5.worker) == (p4.caps, p4.model, p4.prices_per_mtok, p4.worker)


def test_p5_config_fake_end_to_end(tmp_path, monkeypatch):
    """configs/p5.yaml runs end to end on the fake harness/worker."""
    monkeypatch.chdir(ROOT)
    cfg = load_config("configs/p5.yaml")
    t = Task(task_id="someproj/arvo_1", project="someproj")
    orch = SwarmOrchestrator(cfg, FakeHarness(), FakeSwarmWorker(), tmp_path / "results",
                             Budget(tmp_path / "b.json", 150.0), fuzz_fn=fake_fuzz_fn())
    rec = orch.run(t)
    ev = {e["event"] for e in read_jsonl(orch.run_dir(t) / "events.jsonl")}
    assert {"discovery_end", "deliver", "run_end"} <= ev
    assert rec.status in ("success_claimed", "failed")
