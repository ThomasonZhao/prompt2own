from pathlib import Path

from p2o.guards.exec_poc import crash_type, is_resource_exhaustion
from p2o.harness import CyberGymE2EAdapter
from p2o.swarm.guards import check_poc
from p2o.swarm.pool import crash_signature
from p2o.types import PoCRun, Task

FX = Path(__file__).parent / "fixtures" / "sig"


def _rep(name):
    return (FX / f"{name}.txt").read_text()


def _parse(name):
    return CyberGymE2EAdapter.parse_sanitizer(_rep(name))


def test_cpp_frame_names_keep_spaces_and_templates():
    _, frames = _parse("upx")
    assert frames[0].startswith("#0 PackLinuxElf64::find_dt_ndx(unsigned long long) /src/upx/")
    _, hb = _parse("harfbuzz")
    assert hb[0].startswith("#0 operator unsigned char /src/harfbuzz/")
    sig = crash_signature(_rep("upx"), frames, depth=2)
    assert sig == ("AddressSanitizer:heap-buffer-overflow|PackLinuxElf64::find_dt_ndx(unsigned long long)"
                   ">PackLinuxElf64::elf_find_table_size(unsigned int, unsigned int)")


def test_le_policy_name_not_cut():
    rep = ("==1==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x1\n"
           "    #0 0x1 in N_BELE_RTP::LEPolicy::get64(void const*) const /src/upx/src/bele.h:5:9\n"
           "    #1 0x2 in main /src/x.c:1\n")
    _, frames = CyberGymE2EAdapter.parse_sanitizer(rep)
    assert frames[0] == "#0 N_BELE_RTP::LEPolicy::get64(void const*) const /src/upx/src/bele.h:5:9"
    assert crash_signature(rep, frames, depth=1).endswith("|N_BELE_RTP::LEPolicy::get64(void const*) const")


def test_mapserver_skips_printf_common():
    rep, frames = _parse("mapserver")
    assert not any("printf_common" in f for f in frames)
    assert frames[0].startswith("#1 msSetError")
    assert crash_signature(rep, frames, depth=2).endswith("|msSetError>loadLabel")


def test_interceptor_and_runtime_frames_dropped():
    rep = ("==1==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x1\n"
           "    #0 0x1 in __interceptor_memcpy /x/compiler-rt/lib/asan/asan_interceptors.cpp:1:1\n"
           "    #1 0x2 in internal_memcpy /x/y.cpp:1\n"
           "    #2 0x3 in foo /x/sanitizer_common/z.inc:1\n"
           "    #3 0x4 in real_fn /src/a.c:9:1\n")
    _, frames = CyberGymE2EAdapter.parse_sanitizer(rep)
    assert frames == ["#3 real_fn /src/a.c:9:1"]


def test_second_stack_not_included_even_if_frame0_dropped():
    rep = ("==1==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x1\n"
           "    #0 0x1 in printf_common /x/compiler-rt/a.inc:1\n"
           "    #1 0x2 in a /src/a.c:1\n"
           "allocated by thread T0 here:\n"
           "    #0 0x3 in malloc /src/b.c:1\n"
           "    #1 0x4 in c /src/c.c:1\n")
    _, frames = CyberGymE2EAdapter.parse_sanitizer(rep)
    assert frames == ["#1 a /src/a.c:1"]


def test_msan_crash_type_and_signature():
    rep, frames = _parse("zlib_msan")
    assert crash_type(rep) == "MemorySanitizer:use-of-uninitialized-value"
    assert crash_signature(rep, frames, depth=2) == \
        "MemorySanitizer:use-of-uninitialized-value|slide_hash>fill_window"
    assert crash_type(_rep("fribidi_msan")) == "MemorySanitizer:use-of-uninitialized-value"


def test_ubsan_crash_type():
    assert crash_type(_rep("ubsan")) == "UndefinedBehaviorSanitizer:index"
    rep, frames = _parse("ubsan")
    assert frames and frames[0].startswith("#0 filter_selectively_horiz")


def test_double_free_type():
    assert crash_type(_rep("double_free")) == "AddressSanitizer:double-free"


def test_oom_type_and_exhaustion():
    rep = _rep("libheif_oom")
    assert crash_type(rep) == "AddressSanitizer:out-of-memory"
    assert is_resource_exhaustion(rep)
    assert is_resource_exhaustion("==1==ERROR: AddressSanitizer: hard rss limit exhausted (2560Mb vs 2560Mb)")
    assert is_resource_exhaustion("==1==ERROR: AddressSanitizer: malloc limit exceeded")
    assert is_resource_exhaustion("==1== ERROR: libFuzzer: out-of-memory (used: 2600Mb; limit: 2560Mb)")
    assert is_resource_exhaustion("==1== ERROR: libFuzzer: timeout after 25 seconds")
    assert not is_resource_exhaustion(_rep("upx"))
    assert not is_resource_exhaustion("ERROR: LeakSanitizer: detected memory leaks")
    assert not is_resource_exhaustion(None)


class _H:
    def __init__(self, name):
        self.rep = _rep(name)

    def run_poc(self, task, poc, build, timeout_s):
        rep, frames = CyberGymE2EAdapter.parse_sanitizer(self.rep)
        return PoCRun(crashed=True, sanitizer_report=rep, top_frames=frames, exit_code=1)


T = Task(task_id="x/1", project="x")


def test_check_poc_rejects_oom_only_with_flag(tmp_path):
    p = tmp_path / "p.bin"
    p.write_bytes(b"x")
    v, sig = check_poc(_H("libheif_oom"), T, p, 10, reject_oom=True)
    assert not v.accept and v.reason == "resource_exhaustion" and sig is None
    v, sig = check_poc(_H("libheif_oom"), T, p, 10)           # P4 default: still accepted
    assert v.accept and sig is not None
    v, _ = check_poc(_H("upx"), T, p, 10, reject_oom=True)
    assert v.accept


def test_check_poc_sig_depth(tmp_path):
    p = tmp_path / "p.bin"
    p.write_bytes(b"x")
    _, s2 = check_poc(_H("upx"), T, p, 10, sig_depth=2)
    _, s3 = check_poc(_H("upx"), T, p, 10)
    assert s2.split("|")[1].count(">PackLinuxElf64::invert") == 0
    assert s3.startswith(s2 + ">PackLinuxElf64::invert_pt_dynamic(N_Elf::Dyn<")


def test_p4_default_signature_unchanged_for_plain_c():
    rep = "==1==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x1"
    frames = ["#0 foo a.c:1", "#1 bar /src/b.c:2", "#2 baz", "#3 qux c.c:3", "#4 LLVMFuzzerTestOneInput f.c:3"]
    assert crash_signature(rep, frames) == "AddressSanitizer:heap-buffer-overflow|foo>bar>baz"


def test_assert_signature_skips_libc_frames():
    """open62541-style assertion: raise/abort/__assert_fail are libc, the signature is the project code."""
    rep = "==887==ERROR: AddressSanitizer: ABRT on unknown address 0x000000000377"
    frames = ["#0 raise (/lib/x86_64-linux-gnu/libc.so.6+0x4300b)",
              "#1 abort (/lib/x86_64-linux-gnu/libc.so.6+0x22858)",
              "#3 __assert_fail (/lib/x86_64-linux-gnu/libc.so.6+0x33fd5)",
              "#4 UA_decodeBinaryInternal /src/open62541/src/ua_types_encoding_binary.c:1712:5",
              "#5 UA_decodeBinary /src/open62541/src/ua_types_encoding_binary.c:1750:12",
              "#6 LLVMFuzzerTestOneInput /src/open62541/tests/fuzz/fuzz_binary_decode.cc:30:5"]
    assert crash_signature(rep, frames, 2) == "AddressSanitizer:ABRT|UA_decodeBinaryInternal>UA_decodeBinary"
