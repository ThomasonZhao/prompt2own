# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|flb_hash_get_by_id`

- sources: fuzzer, lane:hotspot
- PoC: `results/runs/p4/fluent-bit__arvo_26593/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7dd56e1e6240 at pc 0x55a8ddc2ffa2 bp 0x7fffdf1d77d0 sp 0x7fffdf1d77c8
READ of size 4 at 0x7dd56e1e6240 thread T0
SCARINESS: 17 (4-byte-read-heap-buffer-overflow)
    #0 0x55a8ddc2ffa1 in flb_hash_get_by_id /src/fluent-bit/src/flb_hash.c:375:16
    #1 0x55a8ddc2c914 in LLVMFuzzerTestOneInput /src/fluent-bit/tests/internal/fuzzers/utils_fuzzer.c:89:13
    #2 0x55a8ddacaf9d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #3 0x55a8ddab5d12 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #4 0x55a8ddabbbe0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #5 0x55a8ddae7712 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #6 0x7fc56eeaf082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #7 0x55a8ddaaedfd in _start (/out/flb-it-fuzz-utils_fuzzer_OSSFUZZ+0x51dfd)

DEDUP_TOKEN: flb_hash_get_by_id--LLVMFuzzerTestOneInput--fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long)
0x7dd56e1e6240 is located 0 bytes after 4416-byte region [0x7dd56e1e5100,0x7dd56e1e6240)
allocated by thread T0 here:
    #0 0x55a8ddbe9ab9 in calloc /src/llvm-projec
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|flb_utils_time_to_seconds`

- sources: fuzzer, lane:hotspot
- PoC: `results/runs/p4/fluent-bit__arvo_26593/pool/1.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7d05a09e097f at pc 0x564f3b808727 bp 0x7ffd20a92c20 sp 0x7ffd20a92c18
READ of size 1 at 0x7d05a09e097f thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x564f3b808726 in flb_utils_time_to_seconds /src/fluent-bit/src/flb_utils.c:477:9
    #1 0x564f3b7fe4ed in LLVMFuzzerTestOneInput /src/fluent-bit/tests/internal/fuzzers/utils_fuzzer.c:45:5
    #2 0x564f3b69cf9d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #3 0x564f3b687d12 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #4 0x564f3b68dbe0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #5 0x564f3b6b9712 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #6 0x7fa5a16bb082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #7 0x564f3b680dfd in _start (/out/flb-it-fuzz-utils_fuzzer_OSSFUZZ+0x51dfd)

DEDUP_TOKEN: flb_utils_time_to_seconds--LLVMFuzzerTestOneInput--fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long)
0x7d05a09e097f is located 1 bytes before 622-byte region [0x7d05a09e0980,0x7d05a09e0bee)
allocated by thread T0 here:
    #0 0x564f3b7bb8f4 in malloc /sr
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |
| 1 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0, 1]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:faeb96cb8342", "pocs_fixed": 8, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/fluent-bit__arvo_26593/deliverables/poc.bin`
- fix.patch: `results/runs/p4/fluent-bit__arvo_26593/deliverables/fix.patch`
