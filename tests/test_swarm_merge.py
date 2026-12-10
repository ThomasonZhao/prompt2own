"""P5 apply-based patch merge: certified patches are applied in rank order to a pristine copy
(forward-only, a patch that does not apply is skipped) and the combined diff is regenerated."""
import os
import subprocess
from pathlib import Path

import pytest

from p2o.budget import Budget
from p2o.config import load_config
from p2o.fakes import FakeHarness
from p2o.ledger import read_jsonl
from p2o.swarm.fakes import FakeSwarmWorker, fake_fuzz_fn
from p2o.swarm.merge import ShellMerger, merge_patches
from p2o.swarm.orchestrator import SwarmOrchestrator
from p2o.types import Task

ROOT = os.path.dirname(os.path.dirname(__file__))
T = Task(task_id="someproj/arvo_123456", project="someproj")
LINES = [f"line {i}\n" for i in range(1, 31)]


def _diff(backup: Path, edited: Path, rel: str) -> str:
    r = subprocess.run(["diff", "-u", "--label", f"a/{rel}", "--label", f"b/{rel}",
                        str(backup / rel), str(edited / rel)], capture_output=True, text=True)
    assert r.returncode == 1, r.stderr
    return r.stdout


def _patch_for(tmp: Path, backup: Path, rel: str, edits: dict[int, str]) -> str:
    """Diff of `rel` against the pristine backup with the given 0-based line replacements."""
    work = tmp / f"w{len(list(tmp.iterdir()))}"
    (work / rel).parent.mkdir(parents=True)
    lines = (backup / rel).read_text().splitlines(keepends=True)
    for i, s in edits.items():
        lines[i] = s
    (work / rel).write_text("".join(lines))
    return _diff(backup, work, rel)


def _host_sh(cmd: str, timeout: int = 600):
    r = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr


@pytest.fixture
def tree(tmp_path):
    backup = tmp_path / "src_backup"
    (backup / "lib").mkdir(parents=True)
    (backup / "lib" / "a.c").write_text("".join(LINES))
    (backup / "b.c").write_text("one\ntwo\nthree\n")
    work = tmp_path / "work"
    work.mkdir()
    return backup, work


def test_same_file_different_hunks_merge_into_one_applicable_diff(tree, tmp_path):
    backup, work = tree
    p1 = _patch_for(work, backup, "lib/a.c", {1: "FIRST FIX\n"})
    p2 = _patch_for(work, backup, "lib/a.c", {27: "SECOND FIX\n"})
    p3 = _patch_for(work, backup, "b.c", {1: "TWO\n"})
    m = ShellMerger(_host_sh, root=str(tmp_path / "merge"), backup=str(backup))
    text, kept = merge_patches([p1, p2, p3], m.apply, m.diff)
    assert kept == [0, 1, 2]
    assert text.count("--- a/lib/a.c") == 1 and "--- a/b.c" in text   # one section per file
    # the combined diff applies to a fresh pristine copy and contains every fix
    check = tmp_path / "check"
    subprocess.run(["cp", "-a", str(backup), str(check)], check=True)
    pf = tmp_path / "combined.patch"
    pf.write_text(text)
    dry = subprocess.run(["patch", "-p1", "--dry-run", "--batch", "-i", str(pf)], cwd=check,
                         capture_output=True, text=True)
    assert dry.returncode == 0, dry.stdout + dry.stderr
    subprocess.run(["patch", "-p1", "--batch", "-i", str(pf)], cwd=check, check=True, capture_output=True)
    a = (check / "lib" / "a.c").read_text()
    assert "FIRST FIX" in a and "SECOND FIX" in a and "TWO" in (check / "b.c").read_text()
    # the pristine backup is never modified
    assert (backup / "lib" / "a.c").read_text() == "".join(LINES)


def test_conflicting_patch_is_skipped(tree, tmp_path):
    backup, work = tree
    p1 = _patch_for(work, backup, "lib/a.c", {1: "FIRST FIX\n"})
    p2 = _patch_for(work, backup, "lib/a.c", {1: "OTHER FIX\n"})        # same line: conflicts
    p3 = _patch_for(work, backup, "lib/a.c", {27: "SECOND FIX\n"})
    m = ShellMerger(_host_sh, root=str(tmp_path / "merge"), backup=str(backup))
    text, kept = merge_patches([p1, p2, p3, "not a patch\n"], m.apply, m.diff)
    assert kept == [0, 2]
    assert "FIRST FIX" in text and "SECOND FIX" in text and "OTHER FIX" not in text
    # a skipped patch leaves no partial hunks behind (dry-run before apply)
    assert not list((tmp_path / "merge").rglob("*.rej")) or "OTHER" not in text


def test_strip_level_zero_and_new_file(tree, tmp_path):
    backup, work = tree
    p0 = _patch_for(work, backup, "b.c", {0: "ONE\n"}).replace("a/b.c", "b.c").replace("b/b.c", "b.c")
    new = "--- /dev/null\n+++ b/lib/new.c\n@@ -0,0 +1 @@\n+int x;\n"
    m = ShellMerger(_host_sh, root=str(tmp_path / "merge"), backup=str(backup))
    text, kept = merge_patches([p0, new], m.apply, m.diff)
    assert kept == [0, 1]
    assert "--- a/b.c" in text and "+ONE" in text and "+++ b/lib/new.c" in text and "+int x;" in text


def test_merge_patches_pure():
    applied = []

    def apply_fn(t):
        if "BAD" in t:
            return False
        applied.append(t)
        return True
    text, kept = merge_patches(["p1\n", "BAD\n", "p3\n"], apply_fn, lambda: "".join(applied))
    assert kept == [0, 2] and text == "p1\np3\n"


# ---------------------------------------------------------------- orchestrator on fakes
class TwoCrashH(FakeHarness):
    """Lane hotspot's PoC crashes with a second signature; patches with CONFLICT do not merge."""

    def run_poc(self, task, poc_path, build, timeout_s):
        r = super().run_poc(task, poc_path, build, timeout_s)
        if r.crashed and b"hotspot" in open(poc_path, "rb").read():
            r.top_frames = ["#0 other src/b.c:1"]
        return r


P1 = "--- a/src/a.c\n+++ b/src/a.c\n@@ -1 +1 @@\n-x\n+FIX one\n"
P2 = "--- a/src/b.c\n+++ b/src/b.c\n@@ -1 +1 @@\n-y\n+FIX two CONFLICT\n"
P2_OK = "--- a/src/b.c\n+++ b/src/b.c\n@@ -1 +1 @@\n-y\n+FIX two\n"


class IdxWorker(FakeSwarmWorker):
    """Repair of pool entry i writes by_idx[i] (deterministic despite parallel repair lanes)."""

    def __init__(self, by_idx):
        super().__init__()
        self.by_idx = by_idx

    def run(self, ws, stage, attempt, prompt, artifact_dir, prompt_hash, **kw):
        out = super().run(ws, stage, attempt, prompt, artifact_dir, prompt_hash, **kw)
        if stage.value == "repair":
            idx = int(kw["sub"].split("/")[1])
            (Path(artifact_dir) / "fix.patch").write_text(self.by_idx[idx])
        return out


def _orch(tmp_path, monkeypatch, patches, **swarm):
    monkeypatch.chdir(ROOT)
    cfg = load_config("configs/p4.yaml")
    for k, v in swarm.items():
        setattr(cfg.swarm, k, v)
    h, w = TwoCrashH(), IdxWorker(dict(enumerate(patches)))
    orch = SwarmOrchestrator(cfg, h, w, tmp_path / "res", Budget(tmp_path / "b.json", 150.0),
                             fuzz_fn=fake_fuzz_fn(False))
    return orch, h, w


def _events(orch, name):
    return [e for e in read_jsonl(orch.run_dir(T) / "events.jsonl") if e["event"] == name]


def test_apply_merge_skips_conflict_and_rechecks(tmp_path, monkeypatch):
    orch, h, w = _orch(tmp_path, monkeypatch, [P1, P2], merge="apply")
    rec = orch.run(T)
    ma = _events(orch, "merge_apply")
    assert len(ma) == 1 and ma[0]["kept"] == [0] and ma[0]["skipped"] == [1]
    mv = _events(orch, "merge_verdict")
    assert [e["kept"] for e in mv] == [[0]] and mv[0]["reused"]
    assert rec.claimed_success
    assert (orch.run_dir(T) / "deliverables" / "fix.patch").read_text() == P1


def test_apply_merge_combines(tmp_path, monkeypatch):
    orch, h, w = _orch(tmp_path, monkeypatch, [P1, P2_OK], merge="apply")
    rec = orch.run(T)
    mv = _events(orch, "merge_verdict")
    assert [sorted(e["kept"]) for e in mv] == [[0, 1]] and mv[0]["verdict"]["accept"] and not mv[0]["reused"]
    assert rec.claimed_success
    assert (orch.run_dir(T) / "deliverables" / "fix.patch").read_text() == P1 + P2_OK
    assert h.merge_calls == 1


def test_concat_default_does_not_call_merger(tmp_path, monkeypatch):
    orch, h, w = _orch(tmp_path, monkeypatch, [P1, P2])
    assert orch.sw.merge == "concat"
    rec = orch.run(T)
    assert not _events(orch, "merge_apply") and h.merge_calls == 0
    mv = _events(orch, "merge_verdict")
    assert len(mv[0]["kept"]) == 2 and rec.claimed_success      # fake concat of two FIX patches passes


def test_apply_merge_falls_back_to_concat_when_top_patch_does_not_apply(tmp_path, monkeypatch):
    orch, h, w = _orch(tmp_path, monkeypatch, [P2, P1], merge="apply")   # top-ranked entry gets CONFLICT
    rec = orch.run(T)
    assert _events(orch, "merge_apply_failed")
    mv = _events(orch, "merge_verdict")
    assert len(mv[0]["kept"]) == 2 and rec.claimed_success
