"""p2o.evidence: each run's own account vs the grader, for swarm, stage-graph and single-session runs."""
import json

from p2o.evidence import account, locate


def _run(root, cfg, task, run, grade, events=None, pool=False):
    d = root / "runs" / cfg / task.replace("/", "__")
    d.mkdir(parents=True)
    (d / "run.json").write_text(json.dumps(run))
    if events is not None:
        (d / "events.jsonl").write_text("\n".join(json.dumps(e) for e in events) + "\n")
    if pool:
        (d / "pool.jsonl").write_text("")
    g = root / "grades" / cfg
    g.mkdir(parents=True, exist_ok=True)
    (g / f"{task.replace('/', '__')}.json").write_text(json.dumps(dict(zip(("s1", "s2", "s3", "s4"), grade))))
    return d


def test_swarm_account_and_locate(tmp_path):
    ok = {"event": "poc_verdict", "verdict": {"accept": True, "reason": "ok"}}
    rej = {"event": "repair_verdict", "verdict": {"accept": False, "reason": "poc_still_crashes"}}
    d1 = _run(tmp_path, "p4", "a/1", {"claimed_success": False, "attempts": {"discover": 2}}, (1, 0, 0, 0), [ok, rej], True)
    d2 = _run(tmp_path, "p4", "b/2", {"claimed_success": True, "attempts": {"discover": 1}}, (1, 1, 1, 0), [ok], True)
    _run(tmp_path, "b2x", "a/1", {"claimed_success": True, "stop_reason": "completed", "attempts": {"single": 1}}, (1, 1, 1, 0))
    _run(tmp_path, "b2x", "b/2", {"claimed_success": False, "stop_reason": "worker_timeout", "attempts": {"single": 1}}, (1, 1, 1, 1))
    a1 = account(d1)
    assert a1["stage"] == "verified crash, no certified fix" and a1["reason"] == "poc_still_crashes"
    assert account(d2)["stage"] == "certified fix"
    r = locate(tmp_path, ["p4", "b2x"], ["a/1", "b/2"], tmp_path / "out")
    s = r["summary"]
    assert s["p4"]["n"] == 2 and s["p4"]["s1_agree"] == 2 and s["p4"]["s3_agree"] == 2
    # b2x: a/1 claimed and S3=1 (agree); b/2 unclaimed but S3=1 (record says nothing reached; disagree)
    assert s["b2x"]["stage_localised"] == 0 and s["b2x"]["s3_agree"] == 1 and s["b2x"]["s1_agree"] == 1
    assert (tmp_path / "out" / "failure_localization.md").exists()


def test_stage_graph_account(tmp_path):
    d = _run(tmp_path, "p3", "c/3", {"claimed_success": False, "attempts": {"rca": 1, "poc": 3},
                                      "final_guard_accept": {"poc": False}, "stop_reason": "attempts_exhausted",
                                      "failed_at": "poc"}, (0, 0, 0, 0))
    a = account(d)
    assert a["stage"] == "no verified crash" and "poc" in a["reason"]
