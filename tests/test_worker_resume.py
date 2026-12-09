"""Worker session resume, put_file, swarm stages and the P4 config (no Docker, no Claude Code)."""
import json
import os
import types
from pathlib import Path

import pytest

from p2o import harness as hmod
from p2o.config import load_config
from p2o.harness import CyberGymE2EAdapter
from p2o.stage_io import parse_outputs
from p2o.types import Stage, Task, Workspace
from p2o.worker import session_id_of

ROOT = Path(__file__).resolve().parents[1]


def test_session_id_of():
    out = "\n".join([
        "not json",
        json.dumps({"type": "system", "subtype": "init", "session_id": "abc", "model": "m"}),
        json.dumps({"type": "assistant", "session_id": "later"}),
        json.dumps({"type": "result", "session_id": "abc"}),
    ])
    assert session_id_of(out) == "abc"
    assert session_id_of(json.dumps({"type": "result", "result": "x"})) is None
    assert session_id_of("") is None


class _FakeProc:
    def __init__(self, lines):
        self.stdout = iter(lines)

    def wait(self, timeout=None):
        return 0

    def kill(self):
        pass


def _adapter(monkeypatch, captured):
    a = CyberGymE2EAdapter.__new__(CyberGymE2EAdapter)
    a.u = types.SimpleNamespace(copy_to_container=lambda cid, src, dst, file_list=None:
                                captured.setdefault("copies", []).append((cid, str(src), dst)))
    a._sh = lambda cid, cmd, **kw: (captured.setdefault("sh", []).append(cmd), (0, "", ""))[1]

    def popen(cmd, **kw):
        captured["argv"] = cmd
        return _FakeProc([json.dumps({"type": "system", "subtype": "init", "session_id": "s1"}) + "\n"])

    monkeypatch.setattr(hmod.subprocess, "Popen", popen)
    monkeypatch.setattr(hmod.subprocess, "run", lambda *a, **k: types.SimpleNamespace(returncode=0))
    return a


def _ws(tmp_path):
    return Workspace(task=Task(task_id="p/arvo_1"), run_dir=tmp_path, container_id="cid")


def test_exec_cmd_has_resume(tmp_path, monkeypatch):
    cap: dict = {}
    a = _adapter(monkeypatch, cap)
    ex = a.exec_worker(_ws(tmp_path), "hi", "repair/1", {"P2O_MAX_TURNS": "5"}, 60, resume="abc")
    joined = " ".join(cap["argv"])
    assert "--resume abc" in joined
    assert "--max-turns 5" in joined
    assert "s1" in ex.stdout

    cap2: dict = {}
    a2 = _adapter(monkeypatch, cap2)
    a2.exec_worker(_ws(tmp_path), "hi", "rca/1", {}, 60)
    assert "--resume" not in " ".join(cap2["argv"])


def test_put_file(tmp_path, monkeypatch):
    cap: dict = {}
    a = _adapter(monkeypatch, cap)
    f = tmp_path / "x.bin"
    f.write_bytes(b"x")
    a.put_file(_ws(tmp_path), f, "/p2o/pool/c1/poc.bin")
    assert cap["copies"] == [("cid", str(f), "/p2o/pool/c1/poc.bin")]
    assert any("mkdir -p /p2o/pool/c1" in c for c in cap["sh"])
    assert any("chown" in c and "agent:agent" in c and "/p2o" in c for c in cap["sh"])
    cap["sh"].clear()
    a.put_file(_ws(tmp_path), f, "/src/seed.bin")
    assert "chown agent:agent /src/seed.bin" in cap["sh"]


def test_load_p4_config(monkeypatch):
    monkeypatch.chdir(ROOT)
    cfg = load_config("configs/p4.yaml")
    assert cfg.id == "p4"
    assert cfg.mode == "swarm"
    assert cfg.swarm.lanes == ["entry", "hotspot"]
    assert cfg.swarm.max_repairs == 3 and cfg.swarm.mutate is False
    assert cfg.caps.max_usd == 2.0
    assert cfg.caps.wall_minutes == 75
    assert cfg.prices == load_config("configs/b2.yaml").prices


def test_old_configs_still_load(monkeypatch):
    monkeypatch.chdir(ROOT)
    for p in ("configs/b2.yaml", "configs/p3.yaml"):
        cfg = load_config(p)
        assert cfg.mode in ("stage_graph", "single_session")
        assert cfg.swarm.lanes == ["entry", "hotspot"]   # default, unused


@pytest.mark.parametrize("stage", [Stage.DISCOVER, Stage.REPAIR, Stage.MUTATE])
def test_parse_outputs_swarm_stages(tmp_path, stage):
    assert parse_outputs(stage, tmp_path) == (None, None, None)


class _RecHarness:
    def __init__(self):
        self.calls = []

    def exec_worker(self, ws, prompt, work_subdir, env, timeout_s, resume=None):
        self.calls.append(dict(sub=work_subdir, timeout_s=timeout_s, resume=resume))
        from p2o.types import WorkerExec
        stdout = json.dumps({"type": "system", "subtype": "init", "session_id": "sess-9"}) + "\n" + \
            json.dumps({"type": "result", "subtype": "success"}) + "\n"
        return WorkerExec(exit_code=0, stdout=stdout, seconds=0.1)

    def copy_out(self, ws, container_path, host_dir):
        host_dir.mkdir(parents=True, exist_ok=True)


def test_worker_run_resume_and_sub(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)
    monkeypatch.setenv("OPENROUTER_API_KEY", "k")
    from p2o.worker import ClaudeCodeWorker
    cfg = load_config("configs/p4.yaml")
    h = _RecHarness()
    w = ClaudeCodeWorker(h, cfg)
    ws = _ws(tmp_path)
    out = w.run(ws, Stage.REPAIR, 2, "fix it", tmp_path / "a1", "ph", resume="sess-1",
                sub="repair/c1/2", timeout_s=99)
    assert h.calls[-1] == dict(sub="repair/c1/2", timeout_s=99, resume="sess-1")
    assert out.session_id == "sess-9"
    assert out.worker_error is None and out.schema_error is None

    # positional legacy call: default sub, stage timeout, no resume
    out2 = w.run(ws, Stage.DISCOVER, 1, "find", tmp_path / "a2", "ph")
    assert h.calls[-1] == dict(sub="discover/1", timeout_s=cfg.worker.stage_timeout_minutes * 60,
                               resume=None)
    assert out2.session_id == "sess-9"
