"""max_fuzz_checks and p5 parallel fuzzer replay."""
import os
import threading
import time
from pathlib import Path

import pytest

from p2o.budget import Budget
from p2o.config import load_config
from p2o.fakes import FakeHarness
from p2o.ledger import read_jsonl
from p2o.swarm.fakes import FakeSwarmWorker
from p2o.swarm.orchestrator import SwarmOrchestrator
from p2o.types import Task

ROOT = os.path.dirname(os.path.dirname(__file__))
T = Task(task_id="someproj/arvo_123456", project="someproj")


class ThreadHarness(FakeHarness):
    def __init__(self):
        super().__init__()
        self.fuzz_threads = set()

    def run_poc(self, task, poc_path, build, timeout_s):
        # PoC-guard replays only (build is None); patch-guard replays of extra PoCs run in repair threads
        if build is None and b"CRASH-many" in Path(poc_path).read_bytes():
            self.fuzz_threads.add(threading.get_ident())
            time.sleep(0.05)
        return super().run_poc(task, poc_path, build, timeout_s)


def _fuzz(n):
    def fn(task, seconds, workers, seeds, out_dir):
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        ps = []
        for i in range(n):
            p = out_dir / f"crash-{i}"
            p.write_bytes(b"CRASH-many-%d" % i)
            ps.append(p)
        return ps
    return fn


@pytest.mark.parametrize("triage,parallel", [("p4", False), ("p5", True)])
def test_max_fuzz_checks_and_parallel(tmp_path, monkeypatch, triage, parallel):
    monkeypatch.chdir(ROOT)
    cfg = load_config("configs/p4.yaml")
    cfg.swarm.max_fuzz_checks = 6
    cfg.swarm.triage = triage
    h = ThreadHarness()
    orch = SwarmOrchestrator(cfg, h, FakeSwarmWorker(), tmp_path / "results", Budget(tmp_path / "b.json", 150.0),
                             fuzz_fn=_fuzz(20))
    orch.run(T)
    ev = read_jsonl(orch.run_dir(T) / "events.jsonl")
    fuzzed = [e for e in ev if e["event"] == "poc_verdict" and e.get("source") == "fuzzer"]
    assert len(fuzzed) == 6
    assert (len(h.fuzz_threads) > 1) == parallel
