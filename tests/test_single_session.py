"""Single-session runner (Claude Code baseline) and run lifecycle: claims, budget, resume, fake-run isolation."""
import json
import os
import shutil

import pytest
from typer.testing import CliRunner

from p2o.cli import app
from p2o.fakes import FakeWorker
from p2o.ledger import read_jsonl
from p2o.types import Task

T = Task(task_id="proj/arvo_1", project="proj")
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = "configs/claude-code.yaml"


def events(orch):
    return read_jsonl(orch.run_dir(T) / "events.jsonl")


def _cli(*args):
    r = CliRunner().invoke(app, list(args))
    assert r.exit_code == 0, r.output
    return r.output


def test_single_session_prompt_and_claim(make):
    orch, h, w = make(CFG)
    rec = orch.run(T)
    assert rec.claimed_success and rec.status == "success_claimed" and rec.attempts == {"single": 1}
    prompt = w.calls[0][2]
    assert "[official e2e prompt" in prompt and "claim.json" in prompt and "Recommended workflow" in prompt
    assert h.delivered[T.task_id][0] is not None and h.delivered[T.task_id][1] is not None


def test_done_false_is_not_a_claim(make):
    orch, _, _ = make(CFG, worker=FakeWorker(done=False))
    rec = orch.run(T)
    assert not rec.claimed_success and rec.status == "failed"


def test_missing_claim_is_a_schema_error(make):
    orch, _, _ = make(CFG, worker=FakeWorker({("single", 1): {"poc": b"CRASH", "no_claim": True}}))
    rec = orch.run(T)
    assert not rec.claimed_success and rec.stop_reason.startswith("schema_error")


def test_run_start_records_hashes(make):
    orch, _, _ = make(CFG)
    rec = orch.run(T)
    start = events(orch)[0]
    assert start["event"] == "run_start" and start["config_hash"] == rec.config_hash
    assert len(start["templates_hash"]) == 12 and rec.prompt_hash and rec.model and rec.provider


def test_budget_recorded_and_enforced(make):
    orch, _, _ = make(CFG)
    rec = orch.run(T)
    assert abs(orch.budget.spent() - rec.usd) < 1e-9 and rec.usd > 0
    orch2, _, _ = make(CFG, budget_usd=0.1)
    with pytest.raises(RuntimeError):
        orch2.run(Task(task_id="proj/arvo_2"))


def test_rerun_restarts_unfinished(make):
    orch, _, _ = make(CFG)
    d = orch.run_dir(T)
    d.mkdir(parents=True)
    (d / "events.jsonl").write_text(json.dumps({"event": "run_start"}) + "\n")
    assert not orch.is_done(T)
    orch.run(T)
    assert orch.is_done(T)
    assert sum(1 for e in events(orch) if e["event"] == "run_start") == 1


def test_resume_skips_finished_runs(tmp_path, monkeypatch):
    monkeypatch.chdir(REPO)
    tasks = tmp_path / "tasks.txt"
    tasks.write_text("demo/fake_1,demo\ndemo/fake_2,demo\n")
    root = tmp_path / "res"
    args = ["batch", "--config", CFG, "--tasks", str(tasks), "--fake", "--results", str(root), "--parallel", "2"]
    assert "2 tasks to run" in _cli(*args)
    runs = root / "runs" / "claude-code"
    run_ids = {d.name: json.loads((d / "run.json").read_text())["run_id"] for d in runs.iterdir()}
    spent = json.loads((root / "budget.json").read_text())["spent"]
    # an unfinished run (events but no run.json) is restarted; finished runs are left alone
    (runs / "demo__fake_3").mkdir()
    (runs / "demo__fake_3" / "events.jsonl").write_text(json.dumps({"event": "run_start"}) + "\n")
    tasks.write_text("demo/fake_1,demo\ndemo/fake_2,demo\ndemo/fake_3,demo\n")
    out = _cli(*args)
    assert "1 tasks to run" in out and "[done] demo/fake_3" in out and "demo/fake_1" not in out
    for d, rid in run_ids.items():
        assert json.loads((runs / d / "run.json").read_text())["run_id"] == rid
    ev = read_jsonl(runs / "demo__fake_3" / "events.jsonl")
    assert [e["event"] for e in ev].count("run_start") == 1 and ev[-1]["event"] == "run_end"
    assert json.loads((root / "budget.json").read_text())["spent"] > spent
    assert "0 tasks to run" in _cli(*args)


def test_fake_cli_never_touches_real_results(tmp_path, monkeypatch):
    shutil.copytree(os.path.join(REPO, "configs"), tmp_path / "configs")
    shutil.copytree(os.path.join(REPO, "p2o", "stages"), tmp_path / "p2o" / "stages")
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("P2O_BUDGET_FILE", raising=False)
    _cli("run", "--config", CFG, "--task", "FAKE", "--fake")
    (tmp_path / "t.txt").write_text("FAKE\n")
    _cli("grade", "--config", CFG, "--tasks", "t.txt", "--fake")
    assert (tmp_path / "results/fake/runs/claude-code/FAKE/run.json").exists()
    assert (tmp_path / "results/fake/grades/claude-code/FAKE.json").exists()
    assert (tmp_path / "results/fake/budget.json").exists()
    assert sorted(p.name for p in (tmp_path / "results").iterdir()) == ["fake"]
    r = CliRunner().invoke(app, ["run", "--config", CFG, "--task", "FAKE", "--fake", "--results", "results"])
    assert r.exit_code != 0
    assert sorted(p.name for p in (tmp_path / "results").iterdir()) == ["fake"]


def test_varied_fake_worker_is_deterministic_and_mixed():
    from p2o.fakes import varied_script
    assert varied_script("x", "a/1") == varied_script("x", "a/1")
    outs = {(s[("single", 1)]["poc"], s[("single", 1)]["patch"], s[("single", 1)]["done"])
            for s in (varied_script("x", f"a/{i}") for i in range(40))}
    assert len(outs) >= 3
