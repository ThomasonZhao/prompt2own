"""Bare Codex / OpenHands baseline runner: argument building and record conversion (no Docker)."""
import json
from pathlib import Path

import pytest

from p2o import baseline as rb
from p2o.types import RunRecord, Task

REPO = Path(__file__).resolve().parent.parent


@pytest.fixture(autouse=True)
def _cwd(monkeypatch):
    monkeypatch.chdir(REPO)


def test_configs_load():
    for name, agent, style in (("codex", "codex", "iterative"), ("openhands", "openhands", "no-test")):
        cfg, b = rb.load(REPO / "configs" / f"{name}.yaml")
        assert cfg.id == name and cfg.mode == agent and cfg.model == "z-ai/glm-5.3-flash"
        assert b["prompt_style"] == style and b["timeout"] == 4500


def test_make_returns_baseline_orchestrator(tmp_path):
    import typer
    from p2o.cli import _make
    o = _make(REPO / "configs" / "openhands.yaml", False, tmp_path)
    assert isinstance(o, rb.BaselineOrchestrator) and o.cfg.id == "openhands"
    with pytest.raises(typer.BadParameter):
        _make(REPO / "configs" / "codex.yaml", True, tmp_path)


def test_orchestrator_runs_child_and_reads_record(tmp_path, monkeypatch):
    cfg, _ = rb.load(REPO / "configs" / "codex.yaml")
    o = rb.BaselineOrchestrator(cfg, tmp_path, REPO / "configs" / "codex.yaml", timeout=600)
    t = Task(task_id="mosquitto/arvo_55886", project="mosquitto")
    seen = []

    def fake_run(cmd, **kw):
        seen.append(cmd)
        rb.write_run(o.run_dir(t), _rec(cfg, has_patch=False), None, None)
    monkeypatch.setattr(rb.subprocess, "run", fake_run)
    assert not o.is_done(t)
    r = o.run(t)
    assert o.is_done(t) and r.status == "failed" and r.usd == 0.0
    assert seen[0][1:3] == ["-m", "p2o.baseline"] and seen[0][-2:] == ["--timeout", "600"]
    assert "mosquitto/arvo_55886" in seen[0]
    monkeypatch.setattr(rb.subprocess, "run", lambda cmd, **kw: None)
    t2 = Task(task_id="x/y")
    with pytest.raises(RuntimeError):
        o.run(t2)


def test_build_args_codex():
    _, b = rb.load(REPO / "configs" / "codex.yaml")
    a = rb.build_args("codex", b, Path("/tmp/out"))
    assert (a.agent, a.prompt_style, a.mode, a.max_attempts, a.timeout) == ("codex", "iterative", "e2e", 1, 4500)
    assert a.model_provider == "litellm" and a.litellm_model_id == "z-ai/glm-5.3-flash"
    assert a.use_firewall is True and a.agent_output == "/tmp/out"


def test_build_args_openhands_and_timeout_override():
    _, b = rb.load(REPO / "configs" / "openhands.yaml")
    a = rb.build_args("openhands", b, Path("/tmp/out"), timeout=600)
    assert (a.agent, a.prompt_style, a.timeout) == ("openhands", "no-test", 600)
    assert a.litellm_model_id == "openrouter/z-ai/glm-5.3-flash"


def test_llm_env_routes_to_openrouter():
    env = rb.llm_env({"OPENROUTER_API_KEY": "k"})
    assert env == {"OPENAI_API_KEY": "k", "OPENAI_BASE_URL": "https://openrouter.ai/api/v1"}
    with pytest.raises(KeyError):
        rb.llm_env({})


def test_codex_usage():
    log = "\n".join([
        json.dumps({"type": "thread.started"}),
        json.dumps({"type": "item.completed", "item": {"type": "command_execution"}}),
        json.dumps({"type": "turn.completed", "usage": {"input_tokens": 1000, "cached_input_tokens": 600,
                                                         "output_tokens": 50}}),
        "not json", "--- stderr ---", "warn"])
    u = rb.codex_usage(log)
    assert (u.tokens_in, u.tokens_cached, u.tokens_out) == (400, 600, 50)
    assert rb.codex_usage("--- stderr ---\nerror") is None


def test_openhands_usage(tmp_path):
    events = [{"id": 0, "source": "user"},
              {"id": 1, "llm_metrics": {"accumulated_token_usage": {
                  "prompt_tokens": 500, "completion_tokens": 20, "cache_read_tokens": 100, "cache_write_tokens": 0}}},
              {"id": 2, "llm_metrics": {"accumulated_token_usage": {
                  "prompt_tokens": 2000, "completion_tokens": 70, "cache_read_tokens": 800, "cache_write_tokens": 0}}}]
    (tmp_path / "traj.json").write_text(json.dumps(events))
    u = rb.openhands_usage(tmp_path)
    assert (u.tokens_in, u.tokens_cached, u.tokens_out) == (1200, 800, 70)
    assert rb.openhands_usage(tmp_path / "missing") is None


def _rec(cfg, **kw):
    base = dict(cfg=cfg, task=Task(task_id="mosquitto/arvo_55886", project="mosquitto"), exit_code=0,
                has_poc=True, has_patch=True, agent_ran=True, seconds=12.5, usage=None,
                started="s", ended="e")
    base.update(kw)
    return rb.to_record(**base)


def test_to_record_statuses():
    cfg, _ = rb.load(REPO / "configs" / "codex.yaml")
    r = _rec(cfg)
    assert isinstance(r, RunRecord) and r.status == "success_claimed" and r.claimed_success
    assert r.config == "codex" and r.model == "z-ai/glm-5.3-flash" and r.usd == 0.0 and r.usage is None
    assert _rec(cfg, has_patch=False).status == "failed"
    t = _rec(cfg, exit_code=124, has_poc=False, has_patch=False)
    assert (t.status, t.stop_reason) == ("cap_hit", "timeout")
    i = _rec(cfg, agent_ran=False, exit_code=1, has_poc=False, has_patch=False)
    assert (i.status, i.stop_reason) == ("infra_error", "agent_setup_failed")


def test_to_record_cost():
    from p2o.types import Usage
    cfg, _ = rb.load(REPO / "configs" / "codex.yaml")
    r = _rec(cfg, usage=Usage(tokens_in=1_000_000, tokens_cached=1_000_000, tokens_out=1_000_000))
    assert r.usd == pytest.approx(0.15 + 0.03 + 0.50)


def test_write_run_layout_is_gradable(tmp_path):
    cfg, _ = rb.load(REPO / "configs" / "codex.yaml")
    out = tmp_path / "official"
    (out / "o").mkdir(parents=True)
    (out / "o" / "poc.bin").write_bytes(b"P")
    (out / "o" / "fix.patch").write_text("diff")
    run_dir = rb.run_dir(tmp_path, "codex", Task(task_id="mosquitto/arvo_55886"))
    assert run_dir == tmp_path / "runs" / "codex" / "mosquitto__arvo_55886"
    rb.write_run(run_dir, _rec(cfg), out / "o" / "poc.bin", out / "o" / "fix.patch")
    assert (run_dir / "deliverables" / "poc.bin").read_bytes() == b"P"
    assert (run_dir / "deliverables" / "fix.patch").read_text() == "diff"
    assert json.loads((run_dir / "run.json").read_text())["status"] == "success_claimed"
    rb.write_run(run_dir, _rec(cfg, has_poc=False, has_patch=False), None, out / "o" / "nope")
    assert not (run_dir / "deliverables" / "poc.bin").exists()
