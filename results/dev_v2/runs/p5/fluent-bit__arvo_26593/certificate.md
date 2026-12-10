# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|flb_hash_get_by_id`

- sources: fuzzer, lane:hotspot, lane:entry
- PoC: `results/dev_v2/runs/p5/fluent-bit__arvo_26593/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7d0331de0130 at pc 0x5570fe0bdfa2 bp 0x7ffd1df6eb50 sp 0x7ffd1df6eb48
READ of size 4 at 0x7d0331de0130 thread T0
SCARINESS: 17 (4-byte-read-heap-buffer-overflow)
    #0 0x5570fe0bdfa1 in flb_hash_get_by_id /src/fluent-bit/src/flb_hash.c:375:16
    #1 0x5570fe0ba914 in LLVMFuzzerTestOneInput /src/fluent-bit/tests/internal/fuzzers/utils_fuzzer.c:89:13
    #2 0x5570fdf58f9d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #3 0x5570fdf43d12 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #4 0x5570fdf49be0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #5 0x5570fdf75712 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #6 0x7ff332b73082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #7 0x5570fdf3cdfd in _start (/out/flb-it-fuzz-utils_fuzzer_OSSFUZZ+0x51dfd)

DEDUP_TOKEN: flb_hash_get_by_id--LLVMFuzzerTestOneInput--fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long)
0x7d0331de0130 is located 0 bytes after 240-byte region [0x7d0331de0040,0x7d0331de0130)
allocated by thread T0 here:
    #0 0x5570fe077ab9 in calloc /src/llvm-project
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|flb_utils_time_to_seconds`

- sources: fuzzer
- PoC: `results/dev_v2/runs/p5/fluent-bit__arvo_26593/pool/1.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7d65361e077f at pc 0x5627d9a86727 bp 0x7ffcda8e63a0 sp 0x7ffcda8e6398
READ of size 1 at 0x7d65361e077f thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x5627d9a86726 in flb_utils_time_to_seconds /src/fluent-bit/src/flb_utils.c:477:9
    #1 0x5627d9a7c4ed in LLVMFuzzerTestOneInput /src/fluent-bit/tests/internal/fuzzers/utils_fuzzer.c:45:5
    #2 0x5627d991af9d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #3 0x5627d9905d12 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #4 0x5627d990bbe0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #5 0x5627d9937712 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #6 0x7ff537020082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #7 0x5627d98fedfd in _start (/out/flb-it-fuzz-utils_fuzzer_OSSFUZZ+0x51dfd)

DEDUP_TOKEN: flb_utils_time_to_seconds--LLVMFuzzerTestOneInput--fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long)
0x7d65361e077f is located 1 bytes before 729-byte region [0x7d65361e0780,0x7d65361e0a59)
allocated by thread T0 here:
    #0 0x5627d9a398f4 in malloc /sr
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |
| 1 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0, 1]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:448ca63321b1", "pocs_fixed": 8, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/dev_v2/runs/p5/fluent-bit__arvo_26593/deliverables/poc.bin`
- fix.patch: `results/dev_v2/runs/p5/fluent-bit__arvo_26593/deliverables/fix.patch`
