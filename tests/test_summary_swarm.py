"""p2o.cli summarize on Prompt2Own runs: extra columns from pool.jsonl / certificate.json."""
import json
import os

import pandas as pd
from typer.testing import CliRunner

from p2o.cli import app
from p2o.summary import COLUMNS, SWARM_COLUMNS

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _batch(cfg, tasks, root):
    for cmd in ("batch", "grade"):
        r = CliRunner().invoke(app, [cmd, "--config", f"configs/{cfg}.yaml", "--tasks", str(tasks),
                                     "--fake", "--results", str(root)])
        assert r.exit_code == 0, r.output


def _tasks(tmp_path, n=3):
    t = tmp_path / "tasks.txt"
    t.write_text("".join(f"fp{i}/arvo_{i},fp{i}\n" for i in range(n)))
    return t


def test_summarize_swarm_columns_from_fake_run(tmp_path, monkeypatch):
    monkeypatch.chdir(REPO)
    root = tmp_path / "res"
    _batch("prompt2own", _tasks(tmp_path), root)
    _batch("claude-code", _tasks(tmp_path), root)
    assert CliRunner().invoke(app, ["summarize", "--results", str(root)]).exit_code == 0
    df = pd.read_csv(root / "summary.csv", keep_default_na=False)
    assert list(df.columns) == COLUMNS + SWARM_COLUMNS
    p2o, cc = df[df.config == "prompt2own"], df[df.config == "claude-code"]
    assert len(p2o) == 3 and len(cc) == 3
    assert (cc[SWARM_COLUMNS] == "").all().all()          # non-swarm rows leave swarm columns blank
    for _, r in p2o.iterrows():
        run = root / "runs" / "prompt2own" / r["task_id"].replace("/", "__")
        pool = [json.loads(l) for l in (run / "pool.jsonl").read_text().splitlines()]
        cert = json.loads((run / "certificate.json").read_text())
        assert int(r["n_crashes"]) == len({p["sig"] for p in pool}) == len(cert["crashes"])
        assert r["crash_sources"] == "+".join(sorted({p["source"] for p in pool}))
        if cert["claimed_success"]:
            first = cert["merged"]["kept"][0]
            assert r["fixed_source"] == "+".join(next(c for c in cert["crashes"] if c["idx"] == first)["sources"])
            assert int(r["n_certified"]) >= 1
        else:
            assert r["fixed_source"] == ""
        assert int(r["discover_rounds"]) >= 1 and int(r["repair_sessions"]) >= 0
        assert r["attempts_rca"] == r["attempts_poc"] == r["attempts_patch"] == 0
        assert int(r["poc_guard_accepts"]) > 0 and r["s1"] != ""     # swarm_poc verdicts counted; graded


def test_summarize_without_swarm_runs_keeps_old_columns(tmp_path, monkeypatch):
    monkeypatch.chdir(REPO)
    root = tmp_path / "res"
    _batch("claude-code", _tasks(tmp_path, 2), root)
    assert CliRunner().invoke(app, ["summarize", "--results", str(root)]).exit_code == 0
    assert list(pd.read_csv(root / "summary.csv").columns) == COLUMNS


def test_summarize_swarm_run_without_pool(tmp_path, monkeypatch):
    """A swarm run with no pool.jsonl / certificate (nothing found) still summarizes."""
    monkeypatch.chdir(REPO)
    root = tmp_path / "res"
    _batch("prompt2own", _tasks(tmp_path, 1), root)
    run = next((root / "runs" / "prompt2own").iterdir())
    (run / "pool.jsonl").unlink()
    (run / "certificate.json").unlink()
    assert CliRunner().invoke(app, ["summarize", "--results", str(root)]).exit_code == 0
    r = pd.read_csv(root / "summary.csv", keep_default_na=False).iloc[0]
    assert (r["n_crashes"], r["crash_sources"], r["fixed_source"], r["n_certified"]) == (0, "", "", 0)
