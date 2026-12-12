"""Portal: launch a --fake run through the real subprocess path, read it back, HTTP guards."""
import json
import threading
import time
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

from p2o.portal import views
from p2o.portal.server import Portal, make_handler

REPO = Path(__file__).resolve().parents[1]
TASK = "demo/fake_1"


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A minimal repository root: real configs and prompt templates, one runnable task."""
    (tmp_path / "configs").symlink_to(REPO / "configs")
    (tmp_path / "p2o").symlink_to(REPO / "p2o")
    d = tmp_path / "data" / "projects" / TASK
    d.mkdir(parents=True)
    (d / "src.tgz").write_bytes(b"")
    monkeypatch.setenv("P2O_FAKE_PACE", "0")
    return tmp_path


def _wait(portal, lid, timeout=60):
    t_end = time.time() + timeout
    while time.time() < t_end:
        st = portal.launch_state(lid)
        if st["status"] != "running":
            return st
        time.sleep(0.5)
    raise AssertionError("launch did not finish")


def test_fake_launch_end_to_end(repo):
    p = Portal(repo, max_active=2)
    assert [t["id"] for t in p.tasks()] == [TASK]
    rec = p.launch(TASK, ["prompt2own", "claude-code"], None, fake=True)
    st = _wait(p, rec["id"])
    assert st["status"] == "done" and not st["study"]
    p2o, cc = st["agents"]["prompt2own"], st["agents"]["claude-code"]
    assert p2o["status"] == "done" and cc["status"] == "done"
    assert p2o["mode"] == "swarm" and p2o["lanes"] and p2o["feed"]
    assert p2o["certificate"] is not None
    assert all((repo / "results/portal" / rec["id"] / "runs" / a).is_dir() for a in ("prompt2own", "claude-code"))
    assert not (repo / "results" / "runs").exists()          # never writes into study results
    assert p.launches()[0]["id"] == rec["id"]


def test_stop_is_cooperative(repo, monkeypatch):
    monkeypatch.setenv("P2O_FAKE_PACE", "3")       # each fake session takes 3 s
    p = Portal(repo)
    rec = p.launch(TASK, ["prompt2own", "claude-code"], None, fake=True)
    time.sleep(1.5)
    assert p.launch_state(rec["id"])["status"] == "running"
    p.stop(rec["id"])
    st = _wait(p, rec["id"], timeout=30)
    assert st["status"] == "stopped"
    for a in ("prompt2own", "claude-code"):
        run = json.loads((repo / "results/portal" / rec["id"] / "runs" / a / "demo__fake_1/run.json").read_text())
        assert run["stop_reason"] == "stopped_by_user", (a, run["stop_reason"])
        assert st["agents"][a]["status"] == "stopped"


def test_launch_validation(repo):
    p = Portal(repo)
    with pytest.raises(ValueError):
        p.launch("../../etc", ["prompt2own"], None, fake=True)
    with pytest.raises(ValueError):
        p.launch(TASK, [], None, fake=True)
    with pytest.raises(ValueError):
        p.launch(TASK, ["prompt2own"], "not/a-model", fake=True)
    with pytest.raises(KeyError):
        p.launch_state("../x")


def test_stream_tail_describes_steps(tmp_path):
    f = tmp_path / "s.jsonl"
    lines = [{"type": "assistant", "message": {"content": [
                {"type": "tool_use", "name": "Read", "input": {"file_path": "/src/a/parse.c"}},
                {"type": "tool_use", "name": "Bash", "input": {"command": "make -j8\nls", "description": ""}}]}},
             {"type": "result", "result": "done"}]
    f.write_text("".join(json.dumps(x) + "\n" for x in lines[:1]))
    s = views.StreamTail(f).refresh()
    assert [x["text"] for x in s.steps] == ["Read parse.c", "Run: make -j8"] and s.result is None
    with open(f, "a") as fh:
        fh.write(json.dumps(lines[1]) + "\n" + '{"type": "assist')   # partial line is not parsed yet
    assert s.refresh().result == "done" and s.n_steps == 2


def test_human_sig():
    assert views.human_sig("asan:heap-buffer-overflow|__asan_memcpy>png_read_row>main") == \
        {"kind": "Heap buffer overflow", "where": "png_read_row"}


def test_http_key_and_origin(repo):
    p = Portal(repo)
    srv = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(p, "sekrit"))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    try:
        with pytest.raises(urllib.error.HTTPError) as e:
            urllib.request.urlopen(base + "/api/meta")
        assert e.value.code == 401
        cookie = {"Cookie": "p2o_portal=sekrit"}
        r = urllib.request.urlopen(urllib.request.Request(base + "/api/tasks", headers=cookie))
        assert json.loads(r.read())[0]["id"] == TASK
        req = urllib.request.Request(base + "/api/launches", method="POST", data=b"{}",
                                     headers={**cookie, "Origin": "http://elsewhere.example"})
        with pytest.raises(urllib.error.HTTPError) as e:
            urllib.request.urlopen(req)
        assert e.value.code == 403
    finally:
        srv.shutdown()
