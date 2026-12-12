from p2o.swarm.pool import CrashPool, crash_signature

REPORT = "==1==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x1"
FRAMES = ["#0 foo a.c:1", "#1 bar b.c:2", "#2 LLVMFuzzerTestOneInput f.c:3"]


def test_signature_basic():
    assert crash_signature(REPORT, FRAMES) == "AddressSanitizer:heap-buffer-overflow|foo>bar"


def test_signature_no_report():
    assert crash_signature(None, FRAMES).startswith("unknown|")


def test_signature_drops_fuzzer_frames_and_caps_at_depth():
    frames = ["#0 fuzzer::Foo x", "#1 a x", "#2 b x", "#3 c x", "#4 d x", "#5 LLVMFuzzerTestOneInput x"]
    assert crash_signature(REPORT, frames).endswith("|a>b")
    assert crash_signature(REPORT, frames, 3).endswith("|a>b>c")


def _poc(tmp_path, name, data=b"x"):
    p = tmp_path / name
    p.write_bytes(data)
    return p


def test_pool_dedup(tmp_path):
    pool = CrashPool(tmp_path / "run")
    e1, new1 = pool.add("S", _poc(tmp_path, "a.bin"), "lane:entry", REPORT, FRAMES)
    e2, new2 = pool.add("S", _poc(tmp_path, "b.bin"), "fuzzer", REPORT, FRAMES)
    assert new1 and not new2
    assert e1 is e2 or e1.idx == e2.idx
    assert len(pool.entries()) == 1
    e = pool.entries()[0]
    assert e.sources == ["lane:entry", "fuzzer"]
    assert len(e.extra_pocs) == 1 and e.extra_pocs[0].exists()
    assert e.poc.exists()
    assert (tmp_path / "run" / "pool.jsonl").read_text().count("\n") == 2


def test_extra_pocs_capped(tmp_path):
    pool = CrashPool(tmp_path / "run")
    for i in range(9):
        pool.add("S", _poc(tmp_path, f"{i}.bin"), "fuzzer", REPORT, FRAMES)
    assert len(pool.entries()[0].extra_pocs) == 5


def test_ranked_order(tmp_path):
    pool = CrashPool(tmp_path / "run")
    a, _ = pool.add("A", _poc(tmp_path, "a.bin"), "fuzzer", "", [])
    b, _ = pool.add("B", _poc(tmp_path, "b.bin"), "lane:x", "", [])
    c, _ = pool.add("C", _poc(tmp_path, "c.bin"), "lane:x", "", [])
    pool.add("C", _poc(tmp_path, "c2.bin"), "fuzzer", "", [])
    a.first_seen, b.first_seen, c.first_seen = 1, 2, 3
    assert [e.sig for e in pool.ranked()] == ["C", "A", "B"]     # C: 2 hits + 2 sources; then first seen


def test_signature_stops_at_harness_entry():
    fr = ["#2 validate_past_idat spng.c:1152", "#3 spng_decode_image spng.c:1825",
          "#4 LLVMFuzzerTestOneInput f.cc:29", "#8 main FuzzerMain.cpp:20"]
    assert crash_signature("ERROR: AddressSanitizer: SEGV on unknown address", fr).endswith(
        "|validate_past_idat>spng_decode_image")
