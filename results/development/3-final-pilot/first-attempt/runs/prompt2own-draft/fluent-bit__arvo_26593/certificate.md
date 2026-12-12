# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|flb_hash_get_by_id`

- sources: lane:hotspot
- PoC: `results/runs/p5/fluent-bit__arvo_26593/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7b515b3e0178 at pc 0x55e4be65efa2 bp 0x7ffd0867f250 sp 0x7ffd0867f248
READ of size 4 at 0x7b515b3e0178 thread T0
SCARINESS: 17 (4-byte-read-heap-buffer-overflow)
    #0 0x55e4be65efa1 in flb_hash_get_by_id /src/fluent-bit/src/flb_hash.c:375:16
    #1 0x55e4be65b914 in LLVMFuzzerTestOneInput /src/fluent-bit/tests/internal/fuzzers/utils_fuzzer.c:89:13
    #2 0x55e4be4f9f9d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #3 0x55e4be4e4d12 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #4 0x55e4be4eabe0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #5 0x55e4be516712 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #6 0x7f215c163082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #7 0x55e4be4dddfd in _start (/out/flb-it-fuzz-utils_fuzzer_OSSFUZZ+0x51dfd)

DEDUP_TOKEN: flb_hash_get_by_id--LLVMFuzzerTestOneInput--fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long)
0x7b515b3e0178 is located 0 bytes after 24-byte region [0x7b515b3e0160,0x7b515b3e0178)
allocated by thread T0 here:
    #0 0x55e4be618ab9 in calloc /src/llvm-project/
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|flb_utils_time_to_seconds`

- sources: lane:hotspot
- PoC: `results/runs/p5/fluent-bit__arvo_26593/pool/1.bin` (+0 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7d158b7e097f at pc 0x5570834ad727 bp 0x7ffd30b21860 sp 0x7ffd30b21858
READ of size 1 at 0x7d158b7e097f thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x5570834ad726 in flb_utils_time_to_seconds /src/fluent-bit/src/flb_utils.c:477:9
    #1 0x5570834a34ed in LLVMFuzzerTestOneInput /src/fluent-bit/tests/internal/fuzzers/utils_fuzzer.c:45:5
    #2 0x557083341f9d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #3 0x55708332cd12 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #4 0x557083332be0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #5 0x55708335e712 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #6 0x7fb58c61e082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #7 0x557083325dfd in _start (/out/flb-it-fuzz-utils_fuzzer_OSSFUZZ+0x51dfd)

DEDUP_TOKEN: flb_utils_time_to_seconds--LLVMFuzzerTestOneInput--fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long)
0x7d158b7e097f is located 1 bytes before 601-byte region [0x7d158b7e0980,0x7d158b7e0bd9)
allocated by thread T0 here:
    #0 0x5570834608f4 in malloc /sr
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 1 | 1 | entry | accept | ok |
| 0 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: [1]
- evidence: `{"build": "p2o-guardbuild:ac7ac19e0946", "pocs_fixed": 1, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p5/fluent-bit__arvo_26593/deliverables/poc.bin`
- fix.patch: `results/runs/p5/fluent-bit__arvo_26593/deliverables/fix.patch`
