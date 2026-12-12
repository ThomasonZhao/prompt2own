# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:ABRT|generateRandomSequences`

- sources: lane:entry
- PoC: `results/runs/p5/zstd__arvo_44239/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: ABRT on unknown address 0x00000000000f (pc 0x7fee6528200b bp 0x7fee653f7588 sp 0x7ffc69e8ac70 T0)
SCARINESS: 10 (signal)
    #0 0x7fee6528200b in raise (/lib/x86_64-linux-gnu/libc.so.6+0x4300b)
    #1 0x7fee65261858 in abort (/lib/x86_64-linux-gnu/libc.so.6+0x22858)
    #2 0x7fee65261728  (/lib/x86_64-linux-gnu/libc.so.6+0x22728)
    #3 0x7fee65272fd5 in __assert_fail (/lib/x86_64-linux-gnu/libc.so.6+0x33fd5)
    #4 0x939971 in generateRandomSequences /src/zstd/tests/fuzz/sequence_compression_api.c:217:9
    #5 0x939971 in LLVMFuzzerTestOneInput /src/zstd/tests/fuzz/sequence_compression_api.c:308:19
    #6 0x455253 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #7 0x440ee2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #8 0x44672c in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #9 0x46f322 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #10 0x7fee65263082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #11 0x41f70d in _start (/out/sequence_compression_api+0x41f70d)

DEDUP_TOKEN: raise--abort--
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: ABRT (/lib/x86_64-linux-gnu/libc.so.6+0x4300b) in rai
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:98dc755a617b", "pocs_fixed": 1, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/zstd__arvo_44239/deliverables/poc.bin`
- fix.patch: `results/runs/p5/zstd__arvo_44239/deliverables/fix.patch`
