"""scripts/render_run.py: static evidence-trail page for one P4 run (fake harness, no Docker)."""
import importlib.util
import json
import os
import re
from pathlib import Path

import pytest

from p2o.budget import Budget
from p2o.config import load_config
from p2o.fakes import FakeHarness
from p2o.swarm.fakes import FakeSwarmWorker, fake_fuzz_fn
from p2o.swarm.orchestrator import SwarmOrchestrator
from p2o.types import Task

ROOT = Path(os.path.dirname(os.path.dirname(__file__)))
T = Task(task_id="demo/fake_1", project="demo")
XSS = "<script>alert('xss')</script>"
BAD_PATCH = f"--- a/src/a.c\n+++ b/src/a.c\n@@ -1 +1 @@\n-x\n+{XSS} nothing\n"          # guard rejects (no FIX)
GOOD_PATCH = f"--- a/src/a.c\n+++ b/src/a.c\n@@ -1 +1 @@\n-x\n+{XSS} FIX\n"            # guard certifies


def _load():
    spec = importlib.util.spec_from_file_location("render_run", ROOT / "scripts" / "render_run.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture
def run_dir(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)
    cfg = load_config("configs/p4.yaml")
    w = FakeSwarmWorker(patches=[BAD_PATCH, GOOD_PATCH])
    orch = SwarmOrchestrator(cfg, FakeHarness(), w, tmp_path / "results", Budget(tmp_path / "b.json", 150.0),
                             fuzz_fn=fake_fuzz_fn(True))
    rec = orch.run(T)
    assert rec.claimed_success
    d = orch.run_dir(T)
    # a captured agent session: stream-json with an untrusted final message
    art = d / "lanes" / "entry" / "discover" / "1"
    (art / "worker_stdout.json").write_text(
        json.dumps({"type": "system", "subtype": "init"}) + "\n" +
        json.dumps({"type": "result", "subtype": "success", "num_turns": 3,
                    "result": "I am sure it is fixed <img src=x onerror=alert(1)>"}) + "\n")
    return d


def test_renders_all_sections(run_dir, tmp_path):
    m = _load()
    grade = tmp_path / "g.json"
    grade.write_text(json.dumps({"config": "p4", "task_id": "demo/fake_1", "s1": True, "s2": True, "s3": False, "s4": False}))
    out = tmp_path / "out" / "run.html"
    assert m.main([str(run_dir), "--grade", str(grade), "--out", str(out)]) == 0
    page = out.read_text()
    # header
    assert "demo/fake_1" in page and "Guard-certified success" in page and "success_claimed" in page
    for label in ("PoC reproduces", "own PoC fixed", "tests pass", "target bug fixed"):
        assert label in page
    assert page.count('class="gcheck ok"') == 2 and page.count('class="gcheck bad"') == 2
    # timeline: swimlanes, discover vs repair, resumed marker, guard markers
    assert 'id="timeline"' in page
    for lane in ("lane: entry", "lane: hotspot", "fuzzer", "guard: PoC", "guard: patch / merge"):
        assert lane in page
    assert "bar discover" in page and "bar repair" in page
    assert "REJECT: poc_still_crashes" in page and "ACCEPT" in page
    # pool, repair rounds with feedback, merged patch + certificate, said-vs-found
    assert 'id="pool"' in page and "heap-buffer-overflow" in page and "fuzzer" in page
    assert 'id="rr-0-1"' in page and 'id="rr-0-2"' in page
    assert "Feedback the agent got" in page and "Result from the independent checker" in page
    assert 'class="da"' in page                       # added line coloured
    assert 'id="merged"' in page and "Final guard on the merged patch: accepted" in page
    assert "Success is asserted by guard swarm_patch, not by any agent." in page
    assert 'id="said"' in page and "What the agent said" in page and "What the guard found" in page
    assert "I am sure it is fixed" in page
    # self-contained
    assert not re.search(r'(?:src|href)=["\']https?://', page)


def test_untrusted_text_is_escaped(run_dir, tmp_path):
    m = _load()
    html = m.render(run_dir)
    assert "<script>alert" not in html and "&lt;script&gt;alert(&#x27;xss&#x27;)&lt;/script&gt;" in html
    assert "<img src=x" not in html and "&lt;img src=x onerror=alert(1)&gt;" in html
    assert html.count("<script") == 1                  # only the page's own tooltip script


def test_in_progress_and_empty_dirs(tmp_path):
    m = _load()
    d = tmp_path / "run"
    d.mkdir()
    (d / "events.jsonl").write_text(json.dumps({"ts": "2026-12-09T10:00:00+00:00", "event": "run_start",
                                                "task_id": "x/y"}) + "\n")
    page = m.render(d)                                  # no run.json, no certificate, no sessions
    assert "x/y" in page and "in progress" in page
    assert m.main([str(tmp_path / "nothing"), "--out", str(tmp_path / "o.html")]) == 2


# ----------------------------------------------------------------------- single-session (b2x) contrast page
def _single_run(tmp_path, deliverables=True, claim=True, stdout=True):
    d = tmp_path / "b2x_run"
    art = d / "work" / "single" / "1"
    art.mkdir(parents=True)
    (d / "run.json").write_text(json.dumps({
        "run_id": "abc", "config": "b2x", "task": {"task_id": "demo/fake_1", "project": "demo"},
        "status": "success_claimed", "stop_reason": "completed", "claimed_success": True,
        "attempts": {"single": 1}, "usd": 0.1608, "seconds": 1640.0, "model": "some-model",
        "started": "2026-12-09T12:43:25+00:00"}))
    if claim:
        (art / "claim.json").write_text(json.dumps({"done": True, "confidence": 0.95, "notes": f"fixed {XSS}"}))
    if stdout:
        (art / "worker_stdout.json").write_text(
            json.dumps({"type": "system", "subtype": "init"}) + "\n" +
            json.dumps({"type": "result", "subtype": "success", "num_turns": 27,
                        "result": "All fixed <script>x</script>"}) + "\n")
    if deliverables:
        (d / "deliverables").mkdir()
        (d / "deliverables" / "poc.bin").write_bytes(b"\x00" * 36)
        (d / "deliverables" / "fix.patch").write_text(GOOD_PATCH)
    return d


def _audit(tmp_path, **over):
    a = {"task_id": "demo/fake_1", "config": "b2x", "claimed_success": True, "has_poc": True, "has_patch": True,
         "poc_verdict": {"accept": True, "reason": "ok", "evidence": {"signature": f"asan:heap-overflow|f>g {XSS}"}},
         "patch_verdict": {"accept": False, "reason": "poc_still_crashes"}, "guard_accept": False}
    a.update(over)
    p = tmp_path / "audit.json"
    p.write_text(json.dumps(a))
    return p


def test_render_single_session_page(tmp_path):
    m = _load()
    d = _single_run(tmp_path)
    grade = tmp_path / "g.json"
    grade.write_text(json.dumps({"s1": True, "s2": False, "s3": True, "s4": False}))
    out = tmp_path / "o" / "b2x.html"
    assert m.main([str(d), "--grade", str(grade), "--audit", str(_audit(tmp_path)), "--out", str(out)]) == 0
    page = out.read_text()
    assert "demo/fake_1" in page and "self-reported" in page
    assert "Guard-certified" not in page and "P4 evidence trail" not in page
    assert "$0.161" in page and "27.3" in page                       # USD, minutes
    assert page.count('class="gcheck ok"') == 2 and page.count('class="gcheck bad"') == 2
    assert "What the agent handed over" in page and "All fixed" in page and "fixed " in page
    assert "poc.bin" in page and "fix.patch" in page and "36 bytes" in page
    assert "Independent audit" in page and "EXPLORATORY" in page
    assert "poc_still_crashes" in page and "asan:heap-overflow" in page
    assert "REJECT" in page
    # untrusted text escaped (final message, claim notes, audit signature); no external fetches; no script at all
    assert "&lt;script&gt;x&lt;/script&gt;" in page and "&lt;script&gt;alert(&#x27;xss&#x27;)" in page
    assert "<script" not in page
    assert not re.search(r'(?:src|href)=["\']https?://', page)


def test_render_single_session_no_deliverables(tmp_path):
    m = _load()
    d = _single_run(tmp_path, deliverables=False, claim=False, stdout=False)
    page = m.render(d)                                  # no audit, no grade, no claim, no stdout: still renders
    assert "no PoC delivered" in page and "no patch delivered" in page
    assert "self-reported" in page and "Independent audit" in page
    assert "audit: not available" in page
    aud = _audit(tmp_path, has_poc=False, has_patch=False, claimed_success=False,
                 poc_verdict={"accept": False, "reason": "missing_artifact", "skipped": True},
                 patch_verdict={"accept": False, "reason": "no_poc", "skipped": True})
    page = m.render(d, audit_path=aud)
    assert "missing_artifact" in page and "no_poc" in page and "skipped" in page


def test_render_single_session_audit_accepts(tmp_path):
    m = _load()
    aud = _audit(tmp_path, patch_verdict={"accept": True, "reason": "ok"}, guard_accept=True)
    page = m.render(_single_run(tmp_path), audit_path=aud)
    assert "ACCEPT" in page and "poc_still_crashes" not in page


def test_render_single_session_multiple_result_events(tmp_path):
    m = _load()
    d = _single_run(tmp_path)
    out = d / "work" / "single" / "1" / "worker_stdout.json"
    out.write_text(out.read_text() + json.dumps({"type": "result", "num_turns": 1, "result": "stale <b>note</b>"}) + "\n")
    page = m.render(d)
    assert page.index("All fixed") < page.index("stale")              # substantive message first, short one folded
    assert "other final message(s)" in page and "stale &lt;b&gt;note&lt;/b&gt;" in page


def test_p4_page_ignores_audit(run_dir, tmp_path):
    m = _load()
    aud = _audit(tmp_path)
    assert m.render(run_dir) == m.render(run_dir, audit_path=aud)
    assert "Independent audit" not in m.render(run_dir, audit_path=aud)
