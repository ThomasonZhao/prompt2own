"""Codex CLI as the Prompt2Own lane worker (exploratory variant; no Docker, no Codex)."""
import json
import types
from pathlib import Path

import pytest

from p2o import harness as hmod
from p2o.config import load_config
from p2o.harness import CyberGymE2EAdapter
from p2o.types import Stage, Task, Usage, WorkerExec, Workspace
from p2o.worker import (ClaudeCodeWorker, CodexWorker, codex_rollout_usage, codex_session_id, parse_codex,
                        make_worker)

ROOT = Path(__file__).resolve().parents[1]

@pytest.fixture
def clean_env(monkeypatch):
    for k in ("P2O_MODEL", "P2O_PROVIDER", "ANTHROPIC_BASE_URL", "P2O_TOKEN_CAP"):
        monkeypatch.delenv(k, raising=False)


def test_codex_lanes_variant_is_prompt2own_with_codex(clean_env):
    base = load_config(ROOT / "configs/prompt2own.yaml")
    var = load_config(ROOT / "configs/prompt2own-codex-lanes.yaml")
    assert var.id == "prompt2own-codex-lanes" and var.worker.agent == "codex"
    assert base.worker.agent == "claude-code"
    a, b = base.model_dump(), var.model_dump()
    for d in (a, b):
        d.pop("id")
        d["worker"].pop("agent")
    assert a == b
    assert var.hash != base.hash


# ----------------------------------------------------------------- parsing
def _ev(**kw):
    return json.dumps(kw)


def _tc(t, c, o, total=None):
    info = {"total_token_usage": {"input_tokens": t, "cached_input_tokens": c, "output_tokens": o}}
    return json.dumps({"type": "event_msg", "payload": {"type": "token_count", "info": info}})


def test_codex_session_id():
    out = "\n".join(["noise", _ev(type="thread.started", thread_id="t-1"), _ev(type="turn.started"),
                     _ev(type="thread.started", thread_id="t-2")])
    assert codex_session_id(out) == "t-1"
    assert codex_session_id(_ev(type="turn.started")) is None


def test_rollout_usage_is_delta_from_start():
    lines = [_ev(type="session_meta"),
             json.dumps({"type": "event_msg", "payload": {"type": "token_count", "info": None}}),
             _tc(100, 40, 5), _tc(100, 40, 5), _tc(300, 200, 9),     # first invocation ends at line 5
             _tc(500, 350, 20), "garbage"]
    assert codex_rollout_usage(lines, 0) == {"input_tokens": 500, "cached_input_tokens": 350, "output_tokens": 20}
    assert codex_rollout_usage(lines, 5) == {"input_tokens": 200, "cached_input_tokens": 150, "output_tokens": 11}
    assert codex_rollout_usage(lines, 6) is None          # nothing new
    assert codex_rollout_usage([], 0) is None


def test_parse_codex_prefers_rollout_usage():
    out = "\n".join([_ev(type="thread.started", thread_id="t"),
                     _ev(type="turn.completed", usage={"input_tokens": 999, "cached_input_tokens": 0,
                                                       "output_tokens": 9}),
                     _ev(type="p2o_usage", usage={"input_tokens": 1000, "cached_input_tokens": 600,
                                                  "output_tokens": 50})])
    u, result, cap = parse_codex(out)
    assert u == Usage(tokens_in=400, tokens_cached=600, tokens_out=50)
    assert result["type"] == "turn.completed" and cap is None


def test_parse_codex_fallback_and_cap():
    out = "\n".join([_ev(type="turn.completed", usage={"input_tokens": 100, "cached_input_tokens": 30,
                                                       "output_tokens": 7}),
                     _ev(type="p2o_cap", reason="cap_usd")])
    u, result, cap = parse_codex(out)
    assert u == Usage(tokens_in=70, tokens_cached=30, tokens_out=7) and cap == "cap_usd"
    assert parse_codex("not json")[1] is None


# ----------------------------------------------------------------- worker
class _H:
    def __init__(self, stdout, code=0, timed_out=False):
        self.ex = WorkerExec(exit_code=code, stdout=stdout, seconds=1.0, timed_out=timed_out)
        self.calls = []

    def exec_worker(self, ws, prompt, sub, env, timeout_s, resume=None):
        self.calls.append(dict(sub=sub, env=env, timeout_s=timeout_s, resume=resume))
        return self.ex

    def copy_out(self, ws, path, host_dir):
        host_dir.mkdir(parents=True, exist_ok=True)


def _cfg(clean_env_unused=None):
    return load_config(ROOT / "configs/prompt2own-codex-lanes.yaml")


def _ws(tmp_path):
    return Workspace(task=Task(task_id="p/arvo_1"), run_dir=tmp_path, container_id="cid")


def test_make_worker_selects_by_agent(clean_env, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "k")
    assert type(make_worker(None, load_config(ROOT / "configs/prompt2own.yaml"))) is ClaudeCodeWorker
    assert type(make_worker(None, _cfg())) is CodexWorker


def test_codex_worker_run(clean_env, monkeypatch, tmp_path):
    monkeypatch.setenv("OPENROUTER_API_KEY", "k")
    out = "\n".join([_ev(type="thread.started", thread_id="th-9"),
                     _ev(type="turn.completed", usage={"input_tokens": 10, "cached_input_tokens": 0,
                                                       "output_tokens": 1}),
                     _ev(type="p2o_usage", usage={"input_tokens": 2000, "cached_input_tokens": 1000,
                                                  "output_tokens": 100})])
    h = _H(out)
    w = CodexWorker(h, _cfg())
    o = w.run(_ws(tmp_path), Stage.DISCOVER, 1, "p", tmp_path / "a", "ph", resume="th-9", sub="discover/x",
              timeout_s=60, usd_cap=0.5)
    c = h.calls[0]
    assert c["resume"] == "th-9" and c["timeout_s"] == 60
    assert c["env"]["OPENAI_API_KEY"] == "k" and c["env"]["P2O_CODEX_MODEL"] == "z-ai/glm-5.3-flash"
    assert c["env"]["P2O_USD_CAP"] == "0.5000" and "ANTHROPIC_AUTH_TOKEN" not in c["env"]
    assert o.session_id == "th-9" and o.worker_error is None
    assert o.usage == Usage(tokens_in=1000, tokens_cached=1000, tokens_out=100)
    assert (tmp_path / "a" / "worker_stdout.json").read_text() == out


def test_codex_worker_errors(clean_env, monkeypatch, tmp_path):
    monkeypatch.setenv("OPENROUTER_API_KEY", "k")
    w = CodexWorker(_H("boom", code=1), _cfg())
    o = w.run(_ws(tmp_path), Stage.DISCOVER, 1, "p", tmp_path / "a", "ph", timeout_s=60)
    assert o.worker_error.startswith("worker_error: exit 1")
    w = CodexWorker(_H(_ev(type="thread.started", thread_id="t"), code=124, timed_out=True), _cfg())
    o = w.run(_ws(tmp_path), Stage.DISCOVER, 1, "p", tmp_path / "b", "ph", timeout_s=60)
    assert o.worker_error == "worker_timeout" and o.session_id == "t"


# ----------------------------------------------------------------- adapter command
class _FakeProc:
    def __init__(self, lines):
        self.stdout = iter(lines)

    def wait(self, timeout=None):
        return 0

    def kill(self):
        pass


def _adapter(monkeypatch, cap, agent, rollout=()):
    a = CyberGymE2EAdapter.__new__(CyberGymE2EAdapter)
    a.agent = agent
    a.u = types.SimpleNamespace(copy_to_container=lambda cid, src, dst, file_list=None: None)

    def sh(cid, cmd, **kw):
        cap.setdefault("sh", []).append(cmd)
        if "sessions" in cmd:
            return 0, "\n".join(rollout), ""
        return 0, "", ""
    a._sh = sh

    def popen(cmd, **kw):
        cap["argv"] = cmd
        return _FakeProc([_ev(type="thread.started", thread_id="th-1") + "\n",
                          _ev(type="turn.completed", usage={}) + "\n"])

    def run(argv, **kw):
        cap.setdefault("run", []).append(argv)
        return types.SimpleNamespace(returncode=0)
    monkeypatch.setattr(hmod.subprocess, "Popen", popen)
    monkeypatch.setattr(hmod.subprocess, "run", run)
    return a


def test_codex_exec_command_fresh_and_resume(tmp_path, monkeypatch):
    env = {"OPENAI_API_KEY": "k", "CODEX_HOME": "/home/agent/.codex", "P2O_CODEX_MODEL": "z-ai/glm-5.3-flash",
           "P2O_TOKEN_CAP": "100", "P2O_MAX_TURNS": "80"}
    cap: dict = {}
    a = _adapter(monkeypatch, cap, "codex", rollout=[_tc(50, 10, 3)])
    ex = a.exec_worker(_ws(tmp_path), "hi", "discover/1", dict(env), 60)
    argv = cap["argv"]
    inner = argv[-1]
    assert "codex exec --model z-ai/glm-5.3-flash --json --dangerously-bypass-approvals-and-sandbox " \
           "--skip-git-repo-check -- " in inner
    assert " resume " not in inner and "claude" not in inner and "--max-turns" not in inner
    assert "su agent" in inner and "</dev/null" in inner
    assert "OPENAI_API_KEY=k" in argv and not any(x.startswith("P2O_") for x in argv)
    assert ["docker", "exec", "cid", "pkill", "-f", "codex"] in cap["run"]
    last = json.loads(ex.stdout.strip().splitlines()[-1])
    assert last == {"type": "p2o_usage", "source": "codex_rollout",
                    "usage": {"input_tokens": 50, "cached_input_tokens": 10, "output_tokens": 3}}

    cap2: dict = {}
    a2 = _adapter(monkeypatch, cap2, "codex", rollout=[_tc(50, 10, 3)])
    ex2 = a2.exec_worker(_ws(tmp_path), "hi", "repair/1", dict(env), 60, resume="th-1")
    assert "codex exec resume --model z-ai/glm-5.3-flash --json " in cap2["argv"][-1]
    assert "-- th-1 " in cap2["argv"][-1]
    # the rollout did not grow during the resumed call: no usage line is invented
    assert '"p2o_usage"' not in ex2.stdout


def test_claude_exec_command_unchanged(tmp_path, monkeypatch):
    cap: dict = {}
    a = _adapter(monkeypatch, cap, "claude-code")
    a.exec_worker(_ws(tmp_path), "hi", "rca/1", {"P2O_MAX_TURNS": "5"}, 60, resume="abc")
    inner = cap["argv"][-1]
    assert "claude -p" in inner and "--max-turns 5 --resume abc" in inner and "codex" not in inner
    assert ["docker", "exec", "cid", "pkill", "-f", "claude"] in cap["run"]
    assert not any("sessions" in c for c in cap.get("sh", []))
