# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `unknown|get_adjacent_run>fribidi_get_par_embedding_levels_ex`

- sources: lane:entry, lane:hotspot, fuzzer
- PoC: `results/runs/p4/fribidi__arvo_34695/pool/0.bin` (+5 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x55763faf6a4c in get_adjacent_run /work/build/../../src/fribidi/lib/fribidi-bidi.c:152:20
    #1 0x55763faf6a4c in fribidi_get_par_embedding_levels_ex /work/build/../../src/fribidi/lib/fribidi-bidi.c:1221:18
    #2 0x55763faed069 in LLVMFuzzerTestOneInput /work/build/../../src/fribidi/bin/fribidi-fuzzer.c:43:24
    #3 0x55763f9d6f3d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #4 0x55763f9c1cc2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #5 0x55763f9c7b90 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #6 0x55763f9f36b2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #7 0x7f18663121c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #8 0x7f186631228a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2a28a) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #9 0x55763f9bada4 in _start (/out/fribidi-fuzzer+0x49da4)

DEDUP_TOKEN: get_adjacent_run--fribidi_get_par_embedding_levels_ex--LLVMFuzzerTestOneInput
  Uninitialized value was created by a heap deallocation
    #0 0x55763fa85a90 in free /src/llvm-project/compiler-rt/lib/msan/msan_intercep
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | reject | poc_still_crashes |
| 0 | 2 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:fed132faaadd", "pocs_fixed": 6, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/fribidi__arvo_34695/deliverables/poc.bin`
- fix.patch: `results/runs/p4/fribidi__arvo_34695/deliverables/fix.patch`
