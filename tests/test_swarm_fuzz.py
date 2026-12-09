from p2o.swarm.fuzz import fuzz_cmd, fuzz_engine, fuzzer_name


def test_fuzzer_name():
    assert fuzzer_name('export X=1\n/out/assimp_fuzzer "$POC_PATH"\n') == "assimp_fuzzer"
    assert fuzzer_name('POC_PATH="${1:-$SRC/poc.bin}"\n/out/arrow-ipc-stream-fuzz "$POC_PATH"') == "arrow-ipc-stream-fuzz"
    assert fuzzer_name('/out/a "$POC_PATH"\n/out/b "$POC_PATH"') == "b"


def test_fuzzer_name_missing_returns_none():
    assert fuzzer_name("echo hi\nexport FOO=/outside/x\n") is None
    assert fuzzer_name("") is None


def test_fuzz_cmd_flags():
    c = fuzz_cmd("fz", 60, 2, None)
    for f in ("-max_total_time=60", "-fork=2", "-artifact_prefix=/fuzz/crashes/", "-ignore_crashes=1",
              "-rss_limit_mb=2560", "-timeout=25", "/out/fz", "/fuzz/corpus"):
        assert f in c
    assert "-dict=" not in c
    assert "grep ^export /src/run_poc.sh" in c
    assert "-dict=/out/x.dict" in fuzz_cmd("fz", 60, 2, "/out/x.dict")


def test_fuzz_engine():
    assert fuzz_engine("export FUZZING_ENGINE=afl\n/out/x $POC_PATH") == "afl"
    assert fuzz_engine("export FUZZING_ENGINE=honggfuzz\n") == "honggfuzz"
    assert fuzz_engine("/out/x") == "libfuzzer"


def test_fuzz_cmd_afl_and_honggfuzz():
    a = fuzz_cmd("gdbm_fuzzer", 30, 2, None, "afl")
    assert "/out/afl-fuzz -M m -V 30" in a and "-S s1" in a and "/out/gdbm_fuzzer @@" in a
    assert "/fuzz/crashes/crash-afl" in a and "grep ^export" not in a
    h = fuzz_cmd("lua_fuzz", 30, 2, "/out/x.dict", "honggfuzz")
    assert "/out/honggfuzz" in h and "--run_time 30" in h and "-w /out/x.dict" in h and "___FILE___" in h
    assert "/fuzz/crashes/crash-hf" in h
