"""scripts/diagnose_s4.py (post-hoc, analysis only), FakeHarness-style fake, no Docker.

Fake: the GT PoC (data/<task>/poc.bin) and run PoCs 'crash' iff their bytes start with CRASH; the crashing
function is the text after 'CRASH-' (e.g. CRASH-parse -> top function 'parse').
"""
import csv
import importlib.util
import json
import os
import subprocess

import pytest

from p2o.fakes import FakeHarness
from p2o.types import PoCRun

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("diagnose_s4", os.path.join(REPO, "scripts", "diagnose_s4.py"))
D = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D)

HBO = "AddressSanitizer:heap-buffer-overflow"


class Fake(FakeHarness):
    def __init__(self, data_root):
        super().__init__()
        self.data_root, self.calls = data_root, []

    def data_path(self, task):
        return self.data_root / task.task_id

    def run_poc(self, task, poc_path, build, timeout_s):
        self.calls.append(str(poc_path))
        b = poc_path.read_bytes()
        if not b.startswith(b"CRASH"):
            return PoCRun(crashed=False, exit_code=0)
        fn = b.decode().split("-", 1)[1]
        return PoCRun(crashed=True, exit_code=1, top_frames=[f"#0 {fn} a.c:1", "#1 caller a.c:2",
                                                             "#2 LLVMFuzzerTestOneInput f.c:1"],
                      sanitizer_report="==1==ERROR: AddressSanitizer: heap-buffer-overflow on address")


# ---------------------------------------------------------------- pure functions

def test_top_fn():
    assert D.top_fn(f"{HBO}|parse>caller") == "parse"
    assert D.top_fn(f"{HBO}|parse") == "parse"
    assert D.top_fn("unknown|") is None
    assert D.top_fn("") is None and D.top_fn(None) is None and D.top_fn("nopipe") is None


def test_classify_all_branches():
    gt = f"{HBO}|parse>caller"
    assert D.classify(gt, [f"{HBO}|other>x"], True, False) == "wrong_target"
    assert D.classify(gt, [], True, False) == "wrong_target"
    assert D.classify(gt, [f"{HBO}|other>x", "AddressSanitizer:use-after-free|parse>z"], True, False) == "incomplete_fix"
    assert D.classify(gt, [gt], True, False) == "incomplete_fix"
    assert D.classify(None, [gt], True, False) == "unknown"
    assert D.classify("unknown|", [gt], True, False) == "unknown"
    # only S3 and not S4 are classified
    assert D.classify(gt, [gt], True, True) == ""
    assert D.classify(gt, [gt], False, False) == ""
    assert D.classify(gt, [gt], False, True) == ""


def test_found_target_and_sig_from_fact():
    gt = f"{HBO}|parse>caller"
    assert D.found_target(gt, [gt]) == (True, True)
    assert D.found_target(gt, [f"{HBO}|parse>other"]) == (True, False)
    assert D.found_target(gt, [f"{HBO}|x>y"]) == (False, False)
    assert D.found_target(None, [gt]) == (None, None)
    frames = ["#0 parse a.c:1", "#1 caller a.c:2", "#2 LLVMFuzzerTestOneInput f.c:1"]
    assert D.sig_from_fact(HBO, frames) == gt
    assert D.sig_from_fact(None, frames) == "unknown|parse>caller"


# ---------------------------------------------------------------- end to end on a fake results tree

def _run(root, config, name, grade, poc=None, ledger=None, pool=None, cert=None, no_run_json=False):
    d = root / "runs" / config / name
    d.mkdir(parents=True)
    proj, rest = name.split("__")
    if not no_run_json:
        (d / "run.json").write_text(json.dumps({"task": {"task_id": f"{proj}/{rest}", "project": proj}}))
    if poc is not None:
        (d / "deliverables").mkdir()
        (d / "deliverables" / "poc.bin").write_bytes(poc)
    if ledger is not None:
        (d / "ledger.jsonl").write_text("\n".join(json.dumps(x) for x in ledger) + "\n")
    if pool is not None:
        (d / "pool.jsonl").write_text("\n".join(json.dumps({"sig": s, "idx": i}) for i, s in enumerate(pool)) + "\n")
    if cert is not None:
        (d / "certificate.json").write_text(json.dumps(cert))
    if grade is not None:
        g = root / "grades" / config
        g.mkdir(parents=True, exist_ok=True)
        s1, s2, s3, s4, has_poc = grade
        (g / f"{name}.json").write_text(json.dumps({"config": config, "task_id": f"{proj}/{rest}", "s1": s1,
                                                    "s2": s2, "s3": s3, "s4": s4, "raw": {"has_poc": has_poc}}))


@pytest.fixture
def tree(tmp_path):
    data = tmp_path / "data"
    for t, gt in {"a/arvo_1": b"CRASH-parse", "b/arvo_2": b"CRASH-parse", "c/arvo_3": b"fine",
                  "d/arvo_4": b"CRASH-parse", "e/arvo_5": b"CRASH-parse"}.items():
        (data / t).mkdir(parents=True)
        (data / t / "poc.bin").write_bytes(gt)
    root = tmp_path / "results"

    def fact(fn):
        return [{"stage": "rca", "data": {}}, {"stage": "poc", "data": {
            "crash_type": HBO, "top_frames": [f"#0 {fn} a.c:1", "#1 caller a.c:2", "#2 LLVMFuzzerTestOneInput f.c:1"]}}]
    # b2: a = same function (incomplete), b = other function (wrong), c = GT does not crash (unknown),
    #     d = S4 passes (no class, found), e = delivered PoC lost (unavailable)
    _run(root, "b2", "a__arvo_1", (1, 1, 1, 0, True), poc=b"CRASH-parse")
    _run(root, "b2", "b__arvo_2", (1, 1, 1, 0, True), poc=b"CRASH-other")
    _run(root, "b2", "c__arvo_3", (1, 1, 1, 0, True), poc=b"CRASH-parse")
    _run(root, "b2", "d__arvo_4", (1, 1, 1, 1, True), poc=b"CRASH-parse")
    _run(root, "b2", "e__arvo_5", (1, 1, 1, 0, True), poc=None)
    # p3 from the ledger
    _run(root, "p3", "a__arvo_1", (1, 1, 1, 0, True), ledger=fact("parse"))
    _run(root, "p3", "b__arvo_2", (1, 1, 1, 0, True), ledger=fact("other"))
    # p4 from pool.jsonl + certificate
    _run(root, "p4", "a__arvo_1", (1, 1, 1, 0, True),
         pool=[f"{HBO}|other>x", f"{HBO}|parse>caller"],
         cert={"claimed_success": True, "merged": {"kept": [0]},
               "crashes": [{"idx": 0, "sig": f"{HBO}|other>x"}, {"idx": 1, "sig": f"{HBO}|parse>caller"}]})
    _run(root, "p4", "b__arvo_2", (1, 1, 0, 0, True), pool=[])
    return tmp_path


def _rows(tree, configs, **kw):
    h = Fake(tree / "data")
    tasks = [D.Task(task_id=t, project=t.split("/")[0]) for t in
             ("a/arvo_1", "b/arvo_2", "c/arvo_3", "d/arvo_4", "e/arvo_5")]
    rows = D.run_diagnosis(h, tree / "results", configs, tasks, parallel=1, **kw)
    return h, {(r["config"], r["task_id"]): r for r in rows}


def test_single_session_classes_and_found_target(tree):
    _, r = _rows(tree, ["b2"])
    assert r[("b2", "a/arvo_1")]["class"] == "incomplete_fix"
    assert r[("b2", "b/arvo_2")]["class"] == "wrong_target"
    assert r[("b2", "c/arvo_3")]["class"] == "unknown" and r[("b2", "c/arvo_3")]["found_target_top"] == ""
    assert r[("b2", "d/arvo_4")]["class"] == ""            # S4 true: not diagnosed, but found_target reported
    assert r[("b2", "d/arvo_4")]["found_target_top"] == 1 and r[("b2", "d/arvo_4")]["found_target_exact"] == 1
    assert r[("b2", "e/arvo_5")]["class"] == "unavailable" and r[("b2", "e/arvo_5")]["found_target_top"] == ""
    assert r[("b2", "a/arvo_1")]["gt_sig"] == f"{HBO}|parse>caller"
    assert r[("b2", "b/arvo_2")]["found_target_top"] == 0


def test_p3_ledger_and_p4_pool(tree):
    h, r = _rows(tree, ["p3", "p4"])
    assert r[("p3", "a/arvo_1")]["class"] == "incomplete_fix"
    assert r[("p3", "b/arvo_2")]["class"] == "wrong_target"
    assert not any("deliverables" in c for c in h.calls)       # p3 never replays when the ledger has the fact
    a = r[("p4", "a/arvo_1")]
    assert a["class"] == "incomplete_fix" and a["found_target_top"] == 1 and a["found_target_exact"] == 1
    assert a["certified_sigs"] == f"{HBO}|other>x" and a["run_sigs"].count(";") == 1
    b = r[("p4", "b/arvo_2")]
    assert b["class"] == "" and b["found_target_top"] == 0 and b["run_sigs_available"] == 1   # empty pool is known


def test_caches_and_summary(tree):
    _rows(tree, ["b2"])
    gt_cache = tree / "results" / "posthoc_gt" / "a__arvo_1.json"
    assert json.loads(gt_cache.read_text())["sig"] == f"{HBO}|parse>caller"
    assert (tree / "results" / "posthoc_runpoc" / "b2" / "a__arvo_1.json").exists()
    assert json.loads((tree / "results" / "posthoc_gt" / "c__arvo_3.json").read_text())["sig"] is None

    class Boom(Fake):
        def run_poc(self, *a, **k):
            raise AssertionError("cached: must not replay")
    rows = D.run_diagnosis(Boom(tree / "data"), tree / "results", ["b2"],
                           [D.Task(task_id="a/arvo_1", project="a")])
    assert rows[0]["class"] == "incomplete_fix"
    _, r = _rows(tree, ["b2", "p3"])
    csv_p, md_p = D.write_outputs(list(r.values()), tree / "results", ["b2", "p3"])
    assert csv_p.name == "diagnosis_b2_p3.csv"
    assert len(list(csv.DictReader(csv_p.open()))) == len(r)
    md = md_p.read_text()
    assert "| b2 | 5 | 4 | 1 | 1 | 1 | 1 |" in md and "| p3 | 2 | 2 | 1 | 1 | 0 | 0 |" in md


def test_gt_replay_error_is_recorded_not_fatal(tree):
    class Broken(Fake):
        def run_poc(self, *a, **k):
            raise RuntimeError("vulnerable build failed")
    rows = D.run_diagnosis(Broken(tree / "data"), tree / "results", ["p4"],
                           [D.Task(task_id="a/arvo_1", project="a")])
    assert rows[0]["class"] == "unknown" and "vulnerable build failed" in rows[0]["gt_error"]


def test_only_s3_not_s4_filter(tree):
    _, r = _rows(tree, ["b2"], only_s3_not_s4=True)
    assert ("b2", "d/arvo_4") not in r and len(r) == 4


def test_refuses_run_dir_without_run_json(tree):
    _run(tree / "results", "b2", "x__arvo_9", (1, 1, 1, 0, True), poc=b"CRASH-x", no_run_json=True)
    (tree / "data" / "x" / "arvo_9").mkdir(parents=True)
    (tree / "data" / "x" / "arvo_9" / "poc.bin").write_bytes(b"CRASH-x")
    with pytest.raises(FileNotFoundError, match="run.json"):
        D.run_diagnosis(Fake(tree / "data"), tree / "results", ["b2"], [D.Task(task_id="x/arvo_9", project="x")])


def test_p2o_never_imports_the_script():
    p = subprocess.run(["grep", "-rn", "diagnose_s4", os.path.join(REPO, "p2o")], capture_output=True, text=True)
    assert p.stdout == ""
