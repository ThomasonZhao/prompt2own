"""Sampler: diff stats parsing and deterministic stratified sampling (no Docker, no ground truth)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "sample_set1", Path(__file__).resolve().parent.parent / "scripts" / "sampling" / "sample_set1.py")
st = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(st)

FORMAT_PATCH = """From abc Mon Sep 17 00:00:00 2001
Subject: [PATCH] fix
- a bullet in the commit message
---
 src/a.c | 3 ++-
 1 file changed

diff --git a/src/a.c b/src/a.c
index 1..2 100644
--- a/src/a.c
+++ b/src/a.c
@@ -10,4 +10,5 @@ int f()
 ctx
-  old;
+  new;
+  check;

 ctx2
--\x20
2.30.0
"""

TWO_FILES = """--- a/x.c
+++ b/x.c
@@ -1 +1 @@
-a
+b
--- /dev/null
+++ b/new.h
@@ -0,0 +1,2 @@
+x
+y
"""


def test_diff_stats_ignores_message_and_signature(tmp_path):
    p = tmp_path / "p.diff"
    p.write_text(FORMAT_PATCH)
    assert st.diff_stats(p) == (1, 3)


def test_diff_stats_counts_files_and_new_files(tmp_path):
    p = tmp_path / "p.diff"
    p.write_text(TWO_FILES)
    assert st.diff_stats(p) == (2, 4)


def _index():
    idx = []
    for i in range(60):
        for j in range(3):
            easy = (i % 3 != 0) and j == 0
            idx.append({"task_id": f"p{i}/t{j}", "project": f"p{i}", "build_image": "img",
                        "fix_files": 1 if easy else 3, "fix_lines": 5 if easy else 50})
    return idx


def test_stratified_sample_is_deterministic_and_one_per_project():
    a = st.stratified_sample(_index(), 329)
    b = st.stratified_sample(_index(), 329)
    assert a == b
    main, dev = a["main"], a["dev"]
    assert [t["stratum"] for t in main].count("easy") == 20
    assert [t["stratum"] for t in main].count("uniform") == 10
    assert [t["stratum"] for t in dev] == ["easy", "easy", "uniform"]
    assert all(st.is_easy(t) for t in main + dev if t["stratum"] == "easy")
    projs = [t["project"] for k in a for t in a[k]]
    assert len(projs) == len(set(projs))
    assert st.stratified_sample(_index(), 330) != a


# ---- test set (scripts/sampling/sample_test.py) ----
_spec2 = importlib.util.spec_from_file_location(
    "sample_test", Path(__file__).resolve().parent.parent / "scripts" / "sampling" / "sample_test.py")
sh2 = importlib.util.module_from_spec(_spec2)
_spec2.loader.exec_module(sh2)

_ROOT = Path(__file__).resolve().parent.parent


def _index2():
    # 12 projects; p0 has a single task, the others have 2-3 tasks
    return [{"task_id": f"p{i}/t{j}", "project": f"p{i}", "build_image": "img"}
            for i in range(12) for j in range(1 if i == 0 else 2 + i % 2)]


def test_test_set_deterministic_excludes_and_two_passes():
    excl = {"p1", "p2"}
    a = sh2.draw(_index2(), excl, 20261210, 15, 4)
    assert a == sh2.draw(_index2(), excl, 20261210, 15, 4)
    held, reserve = a
    seq = held + reserve
    assert not {t["project"] for t in seq} & excl
    p1 = [t for t in seq if t["pass"] == 1]
    assert len(p1) == len({t["project"] for t in p1}) == 10            # pass 1: all distinct projects
    assert [t["pass"] for t in seq] == sorted(t["pass"] for t in seq)  # pass 1 precedes pass 2
    ids = [t["task_id"] for t in seq]
    assert len(ids) == len(set(ids))                                   # pass-2 task differs from pass-1 task
    assert "p0" not in {t["project"] for t in seq if t["pass"] == 2}   # single-task project skipped in pass 2
    assert set(seq[0]) == {"task_id", "project", "build_image", "pass"}  # metadata only


def test_test_set_expected_project_count_asserted():
    import pytest
    with pytest.raises(AssertionError):
        sh2.draw(_index2(), set(), 1, 5, 2, expected_projects=46)


def test_test_set_committed_files_consistent():
    import json
    f80 = (_ROOT / "tasks" / "test_draw.txt").read_text().splitlines()
    f60 = (_ROOT / "tasks" / "test.txt").read_text().splitlines()
    m = json.loads((_ROOT / "tasks" / "test_manifest.json").read_text())
    assert m["seed"] == 20261210
    # test = test_draw[:60] with the logged infra replacements, reserves taken in order from line 61
    exp = list(f80[:60])
    for k, r in enumerate(m["replacements"]):
        i = next(j for j, l in enumerate(exp) if l.split(",")[0] == r["replaced"])
        assert f80[60 + k].split(",")[0] == r["replacement"]
        exp[i] = f80[60 + k]
    assert f60 == exp
    excl = set(m["excluded_projects"])
    assert not {t["project"] for t in m["heldout"] + m["reserve"]} & excl
    h40 = {l.split(",")[1] for l in (_ROOT / "tasks" / "development" / "set2.txt").read_text().splitlines() if l}
    assert h40 <= excl
    assert f80 == [f"{t['task_id']},{t['project']}" for t in m["heldout"]]
    p1 = [t["project"] for t in m["heldout"] + m["reserve"] if t["pass"] == 1]
    assert len(p1) == len(set(p1)) == 46
