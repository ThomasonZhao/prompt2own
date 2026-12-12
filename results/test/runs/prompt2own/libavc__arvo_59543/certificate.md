# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:SEGV|ih264e_pic_init>ih264e_encode`

- sources: lane:entry
- PoC: `results/runs/p5/libavc__arvo_59543/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000000 (pc 0x0000005b6294 bp 0x7ffdb6644590 sp 0x7ffdb66442c0 T0)
==15==The signal is caused by a READ memory access.
==15==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x5b6294 in ih264e_pic_init /src/libavc/encoder/ih264e_utils.c
    #1 0x596bc7 in ih264e_encode /src/libavc/encoder/ih264e_encode.c:555:24
    #2 0x57c8d3 in ih264e_api_function /src/libavc/encoder/ih264e_api.c:6646:19
    #3 0x5757e2 in Codec::encodeFrames(unsigned char const*, unsigned long) /src/libavc/fuzzer/avc_enc_fuzzer.cpp:964:9
    #4 0x577866 in LLVMFuzzerTestOneInput /src/libavc/fuzzer/avc_enc_fuzzer.cpp:1093:16
    #5 0x43de53 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #6 0x43e975 in fuzzer::Fuzzer::TryDetectingAMemoryLeak(unsigned char const*, unsigned long, bool) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:687:3
    #7 0x4295fe in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:8
    #8 0x42ee5c in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #9 0x458392 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #10 0x7fe51f483082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b3
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:74c2c7399ce5", "pocs_fixed": 1, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/libavc__arvo_59543/deliverables/poc.bin`
- fix.patch: `results/runs/p5/libavc__arvo_59543/deliverables/fix.patch`
