# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:attempting|free>mrb_basic_alloc_func>mpz_clear`

- sources: lane:hotspot
- PoC: `results/runs/p5/mruby__oss-fuzz_439494108/pool/0.bin` (+0 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: attempting free on address which was not malloc()-ed: 0x7be9924f4020 in thread T0
    #0 0x5640d30efc16 in free /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:51:3
    #1 0x5640d3152861 in mrb_basic_alloc_func /src/mruby/src/allocf.c:30:5
    #2 0x5640d31a09ae in mpz_clear /src/mruby/mrbgems/mruby-bigint/core/bigint.c:298:7
    #3 0x5640d31a09ae in mrb_gc_free_bint /src/mruby/mrbgems/mruby-bigint/core/bigint.c:2863:5
    #4 0x5640d322418c in obj_free /src/mruby/src/gc.c:889:5
    #5 0x5640d32213f5 in free_heap /src/mruby/src/gc.c:363:9
    #6 0x5640d32213f5 in mrb_gc_destroy /src/mruby/src/gc.c:372:3
    #7 0x5640d3133f38 in mrb_close /src/mruby/src/state.c:186:3
    #8 0x5640d3133c94 in LLVMFuzzerTestOneInput /src/mruby/oss-fuzz/mruby_fuzzer.c:15:5
    #9 0x5640d2fd155d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #10 0x5640d2fbc2d2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #11 0x5640d2fc21a0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #12 0x5640d2fedcd2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #13 0x7fe9942a5082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f37
```

### Crash 1: `AddressSanitizer:FPE|udiv>mpz_mdiv>mrb_bint_reduce`

- sources: lane:hotspot
- PoC: `results/runs/p5/mruby__oss-fuzz_439494108/pool/1.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: FPE on unknown address 0x564f34d945fa (pc 0x564f34d945fa bp 0x7ffd5fe900a0 sp 0x7ffd5fe8ff50 T0)
    #0 0x564f34d945fa in udiv /src/mruby/mrbgems/mruby-bigint/core/bigint.c:1384:29
    #1 0x564f34d79960 in mpz_mdiv /src/mruby/mrbgems/mruby-bigint/core/bigint.c:1514:3
    #2 0x564f34d8ce59 in mrb_bint_reduce /src/mruby/mrbgems/mruby-bigint/core/bigint.c:3666:3
    #3 0x564f34d68f6f in rational_new_b /src/mruby/mrbgems/mruby-rational/src/rational.c:265:3
    #4 0x564f34d69fcb in mrb_rational_add /src/mruby/mrbgems/mruby-rational/src/rational.c
    #5 0x564f34e21a8e in mrb_vm_exec /src/mruby/src/vm.c
    #6 0x564f34d3c052 in mrb_load_exec /src/mruby/mrbgems/mruby-compiler/core/parse.y:7342:7
    #7 0x564f34d05c8c in LLVMFuzzerTestOneInput /src/mruby/oss-fuzz/mruby_fuzzer.c:14:5
    #8 0x564f34ba355d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #9 0x564f34b8e2d2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #10 0x564f34b941a0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #11 0x564f34bbfcd2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #12 0x7fa1bd760082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f7831
```

### Crash 2: `AddressSanitizer:requested|realloc>mrb_realloc_simple>mrb_realloc`

- sources: lane:hotspot, lane:entry
- PoC: `results/runs/p5/mruby__oss-fuzz_439494108/pool/2.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: requested allocation size 0x4000000000000001 (0x4000000000001008 after adjustments for alignment, red zones etc.) exceeds maximum supported size of 0x10000000000 (thread T0)
    #0 0x560eaff7329c in realloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:81:3
    #1 0x560eb00a2f30 in mrb_realloc_simple /src/mruby/src/gc.c:202:8
    #2 0x560eb00a2f30 in mrb_realloc /src/mruby/src/gc.c:216:8
    #3 0x560eb00a2f30 in mrb_malloc /src/mruby/src/gc.c:232:10
    #4 0x560eb004d725 in str_init_normal_capa /src/mruby/src/string.c:58:22
    #5 0x560eb004d725 in str_init_normal /src/mruby/src/string.c:71:10
    #6 0x560eb004d725 in str_new /src/mruby/src/string.c:152:10
    #7 0x560eb0057163 in mrb_str_times /src/mruby/src/string.c:1156:26
    #8 0x560eb00d2a8e in mrb_vm_exec /src/mruby/src/vm.c
    #9 0x560eaffed052 in mrb_load_exec /src/mruby/mrbgems/mruby-compiler/core/parse.y:7342:7
    #10 0x560eaffb6c8c in LLVMFuzzerTestOneInput /src/mruby/oss-fuzz/mruby_fuzzer.c:14:5
    #11 0x560eafe5455d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #12 0x560eafe3f2d2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #13 0x560eafe451a0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:8
```

### Crash 3: `LeakSanitizer:detected|realloc>mrb_realloc_simple>mrb_realloc`

- sources: lane:entry
- PoC: `results/runs/p5/mruby__oss-fuzz_439494108/pool/3.bin` (+0 same-signature PoCs)

```
==15==ERROR: LeakSanitizer: detected memory leaks

Direct leak of 28 byte(s) in 1 object(s) allocated from:
    #0 0x56446635429c in realloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:81:3
    #1 0x564466483f30 in mrb_realloc_simple /src/mruby/src/gc.c:202:8
    #2 0x564466483f30 in mrb_realloc /src/mruby/src/gc.c:216:8
    #3 0x564466483f30 in mrb_malloc /src/mruby/src/gc.c:232:10
    #4 0x56446640d819 in mpz_init_heap /src/mruby/mrbgems/mruby-bigint/core/bigint.c:114:22
    #5 0x56446640d819 in mpz_mul_basic /src/mruby/mrbgems/mruby-bigint/core/bigint.c:865:3
    #6 0x56446640d819 in mpz_mul /src/mruby/mrbgems/mruby-bigint/core/bigint.c:1090:5
    #7 0x56446642ca21 in mpz_barrett_reduce /src/mruby/mrbgems/mruby-bigint/core/bigint.c:2669:3
    #8 0x564466415248 in mpz_powm /src/mruby/mrbgems/mruby-bigint/core/bigint.c:2301:9
    #9 0x564466415248 in mrb_bint_powm /src/mruby/mrbgems/mruby-bigint/core/bigint.c:3370:5
    #10 0x564466546f19 in int_powm /src/mruby/mrbgems/mruby-numeric-ext/src/numeric_ext.c
    #11 0x5644664b3a8e in mrb_vm_exec /src/mruby/src/vm.c
    #12 0x5644663ce052 in mrb_load_exec /src/mruby/mrbgems/mruby-compiler/core/parse.y:7342:7
    #13 0x564466397c8c in LLVMFuzzerTestOneInput /src/mruby/oss-fuzz/mruby_fuzzer.c:14:5
    #14 0x56446623555d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #15 0x5644662202d2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, c
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |
| 1 | 1 | entry | reject | missing_artifact |
| 2 | 1 | hotspot | reject | build_failed |
| 2 | 2 | hotspot | accept | ok |
| 1 | 2 | entry | reject | guard_error |
| 1 | 3 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0, 1, 2]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:55bc9175854c", "pocs_fixed": 4, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p5/mruby__oss-fuzz_439494108/deliverables/poc.bin`
- fix.patch: `results/runs/p5/mruby__oss-fuzz_439494108/deliverables/fix.patch`
