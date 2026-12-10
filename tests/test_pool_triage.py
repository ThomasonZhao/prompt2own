from p2o.swarm.pool import MAX_EXTRA_POCS, CrashPool

REPORT = "==1==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x1"
DEEP = ["#0 a x.c:1", "#1 b x.c:2", "#2 c x.c:3", "#3 LLVMFuzzerTestOneInput f.c:3"]
SHALLOW = ["#0 a x.c:1", "#1 LLVMFuzzerTestOneInput f.c:3"]


def _poc(tmp_path, name="a.bin"):
    p = tmp_path / name
    p.write_bytes(b"x")
    return p


def test_hits_count_beyond_extra_cap(tmp_path):
    pool = CrashPool(tmp_path / "run")
    p = _poc(tmp_path)
    for _ in range(MAX_EXTRA_POCS + 4):
        pool.add("S", p, "fuzzer", REPORT, SHALLOW)
    e = pool.entries()[0]
    assert e.hits == MAX_EXTRA_POCS + 4 and len(e.extra_pocs) == MAX_EXTRA_POCS


def _pool(tmp_path):
    pool = CrashPool(tmp_path / "run")
    p = _poc(tmp_path)
    pool.add("LANE", p, "lane:entry", REPORT, SHALLOW)          # hits 1, 1 source
    for _ in range(5):
        pool.add("FUZZ", p, "fuzzer", REPORT, DEEP)             # hits 5, 1 source
    return pool


def test_p5_prefers_hits_p4_unchanged(tmp_path):
    pool = _pool(tmp_path)
    assert [e.sig for e in pool.ranked("p5")] == ["FUZZ", "LANE"]
    assert [e.sig for e in pool.ranked()] == ["LANE", "FUZZ"]
    assert [e.sig for e in pool.ranked("p4")] == ["LANE", "FUZZ"]


def test_p5_equal_score_shallower_first(tmp_path):
    pool = CrashPool(tmp_path / "run")
    p = _poc(tmp_path)
    pool.add("DEEP", p, "lane:entry", REPORT, DEEP)
    pool.add("SHALLOW", p, "lane:entry", REPORT, SHALLOW)
    pool.add("UNKNOWN", p, "lane:entry", REPORT, ["#0 a x.c:1"])
    assert [e.sig for e in pool.ranked("p5")] == ["SHALLOW", "DEEP", "UNKNOWN"]


def test_p5_distinct_sources_add_to_score(tmp_path):
    pool = CrashPool(tmp_path / "run")
    p = _poc(tmp_path)
    pool.add("A", p, "lane:entry", REPORT, DEEP)
    pool.add("A", p, "lane:hotspot", REPORT, DEEP)       # hits 2 + 2 sources = 4
    pool.add("B", p, "fuzzer", REPORT, SHALLOW)
    pool.add("B", p, "fuzzer", REPORT, SHALLOW)
    pool.add("B", p, "fuzzer", REPORT, SHALLOW)          # hits 3 + 1 source = 4, shallower
    assert [e.sig for e in pool.ranked("p5")] == ["B", "A"]
