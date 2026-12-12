# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:requested|realloc>mrb_realloc_simple>mrb_realloc`

- sources: lane:hotspot
- PoC: `results/runs/p4/mruby__oss-fuzz_439494108/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: requested allocation size 0x10000000001 (0x10000001008 after adjustments for alignment, red zones etc.) exceeds maximum supported size of 0x10000000000 (thread T0)
    #0 0x563e2e51c29c in realloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:81:3
    #1 0x563e2e64bf30 in mrb_realloc_simple /src/mruby/src/gc.c:202:8
    #2 0x563e2e64bf30 in mrb_realloc /src/mruby/src/gc.c:216:8
    #3 0x563e2e64bf30 in mrb_malloc /src/mruby/src/gc.c:232:10
    #4 0x563e2e5f6725 in str_init_normal_capa /src/mruby/src/string.c:58:22
    #5 0x563e2e5f6725 in str_init_normal /src/mruby/src/string.c:71:10
    #6 0x563e2e5f6725 in str_new /src/mruby/src/string.c:152:10
    #7 0x563e2e600163 in mrb_str_times /src/mruby/src/string.c:1156:26
    #8 0x563e2e67ba8e in mrb_vm_exec /src/mruby/src/vm.c
    #9 0x563e2e596052 in mrb_load_exec /src/mruby/mrbgems/mruby-compiler/core/parse.y:7342:7
    #10 0x563e2e55fc8c in LLVMFuzzerTestOneInput /src/mruby/oss-fuzz/mruby_fuzzer.c:14:5
    #11 0x563e2e3fd55d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #12 0x563e2e3e82d2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #13 0x563e2e3ee1a0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #
```

### Crash 1: `LeakSanitizer:detected|realloc>mrb_realloc_simple>mrb_realloc`

- sources: lane:entry
- PoC: `results/runs/p4/mruby__oss-fuzz_439494108/pool/1.bin` (+1 same-signature PoCs)

```
==14==ERROR: LeakSanitizer: detected memory leaks

Direct leak of 128 byte(s) in 1 object(s) allocated from:
    #0 0x55aafdbd129c in realloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:81:3
    #1 0x55aafdd00d65 in mrb_realloc_simple /src/mruby/src/gc.c:202:8
    #2 0x55aafdd00d65 in mrb_realloc /src/mruby/src/gc.c:216:8
    #3 0x55aafdc82388 in mpz_realloc /src/mruby/mrbgems/mruby-bigint/core/bigint.c:185:24
    #4 0x55aafdc9d948 in mpz_set /src/mruby/mrbgems/mruby-bigint/core/bigint.c:201:3
    #5 0x55aafdc9d948 in mpz_init_set /src/mruby/mrbgems/mruby-bigint/core/bigint.c:213:3
    #6 0x55aafdc9d948 in mpz_gcd /src/mruby/mrbgems/mruby-bigint/core/bigint.c:2573:3
    #7 0x55aafdc9eafc in mrb_bint_gcd /src/mruby/mrbgems/mruby-bigint/core/bigint.c:3688:3
    #8 0x55aafdd30a8e in mrb_vm_exec /src/mruby/src/vm.c
    #9 0x55aafdc4b052 in mrb_load_exec /src/mruby/mrbgems/mruby-compiler/core/parse.y:7342:7
    #10 0x55aafdc14c8c in LLVMFuzzerTestOneInput /src/mruby/oss-fuzz/mruby_fuzzer.c:14:5
    #11 0x55aafdab255d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #12 0x55aafda9d2d2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #13 0x55aafdaa31a0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:
```

### Crash 2: `AddressSanitizer:FPE|udiv>mpz_mdiv>mrb_bint_lcm`

- sources: lane:entry
- PoC: `results/runs/p4/mruby__oss-fuzz_439494108/pool/2.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: FPE on unknown address 0x55d461afb5fa (pc 0x55d461afb5fa bp 0x7ffe7c422b40 sp 0x7ffe7c4229f0 T0)
    #0 0x55d461afb5fa in udiv /src/mruby/mrbgems/mruby-bigint/core/bigint.c:1384:29
    #1 0x55d461ae0960 in mpz_mdiv /src/mruby/mrbgems/mruby-bigint/core/bigint.c:1514:3
    #2 0x55d461af7eb4 in mrb_bint_lcm /src/mruby/mrbgems/mruby-bigint/core/bigint.c:3724:3
    #3 0x55d461b88a8e in mrb_vm_exec /src/mruby/src/vm.c
    #4 0x55d461aa3052 in mrb_load_exec /src/mruby/mrbgems/mruby-compiler/core/parse.y:7342:7
    #5 0x55d461a6cc8c in LLVMFuzzerTestOneInput /src/mruby/oss-fuzz/mruby_fuzzer.c:14:5
    #6 0x55d46190a55d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #7 0x55d4618f52d2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #8 0x55d4618fb1a0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #9 0x55d461926cd2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #10 0x7fb6b97f0082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #11 0x55d4618ee3bd in _start (/out/mruby_fuzzer+0x1763bd)

==15==Register values:
rax = 0x00000000ffffffff  rbx = 0x0000000000000000  rcx = 0x000000000000000
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |
| 1 | 1 | entry | accept | ok |
| 2 | 1 | entry | reject | poc_still_crashes |
| 2 | 2 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0, 1]
- dropped while merging: [2]
- evidence: `{"build": "p2o-guardbuild:ac743f6ecfaa", "pocs_fixed": 3, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/mruby__oss-fuzz_439494108/deliverables/poc.bin`
- fix.patch: `results/runs/p4/mruby__oss-fuzz_439494108/deliverables/fix.patch`
