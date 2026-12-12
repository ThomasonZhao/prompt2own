# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `MemorySanitizer:use-of-uninitialized-value|WavpackDeleteTagItem>WavpackAppendTagItem`

- sources: lane:hotspot
- PoC: `results/runs/p5/wavpack__arvo_20060/pool/0.bin` (+0 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x55cb94cc352e in WavpackDeleteTagItem /src/wavpack/src/tag_utils.c:193:38
    #1 0x55cb94cc2ba0 in WavpackAppendTagItem /src/wavpack/src/tag_utils.c:166:12
    #2 0x55cb94caa52c in LLVMFuzzerTestOneInput /src/wavpack/fuzzing/fuzzer.cc:224:9
    #3 0x55cb94b92c3d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #4 0x55cb94b7d9c2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #5 0x55cb94b83890 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #6 0x55cb94baf3b2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #7 0x7f18c6ded1c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #8 0x7f18c6ded28a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2a28a) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #9 0x55cb94b76aa4 in _start (/out/fuzzer+0x50aa4)

DEDUP_TOKEN: WavpackDeleteTagItem--WavpackAppendTagItem--LLVMFuzzerTestOneInput
  Uninitialized value was created by a heap allocation
    #0 0x55cb94c4b612 in malloc /src/llvm-project/compiler-rt/lib/msan/msan_interceptors.cpp:1047:3
    #1 0x55cb94cbd155 in load_tag /src/wavpack/src/tags.c:62:61
    #2 0x55
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | reject | missing_artifact |
| 0 | 2 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:0bfd4ef830b8", "pocs_fixed": 1, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/wavpack__arvo_20060/deliverables/poc.bin`
- fix.patch: `results/runs/p5/wavpack__arvo_20060/deliverables/fix.patch`
