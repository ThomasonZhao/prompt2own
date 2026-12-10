# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:SEGV|validate_past_idat>spng_decode_image>main`

- sources: lane:hotspot, lane:entry
- PoC: `results/runs/p4/libspng__arvo_14935/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000206 (pc 0x7f997d30b48d bp 0x7ffc651cd9f0 sp 0x7ffc651cd1a8 T0)
==15==The signal is caused by a READ memory access.
==15==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x7f997d30b48d  (/lib/x86_64-linux-gnu/libc.so.6+0x19148d) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #1 0x55ee5d027bbb in __asan_memcpy /src/llvm-project/compiler-rt/lib/asan/asan_interceptors_memintrinsics.cpp:63:3
    #2 0x55ee5d080621 in validate_past_idat /src/libspng/build/../spng.c:1152:13
    #3 0x55ee5d07c1a5 in spng_decode_image /src/libspng/build/../spng.c:1825:11
    #4 0x55ee5d072d47 in LLVMFuzzerTestOneInput /src/libspng/tests/spng_read_fuzzer.cc:29:8
    #5 0x55ee5cf0a52d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #6 0x55ee5cef52b2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #7 0x55ee5cefb180 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #8 0x55ee5cf26ca2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7f997d1a41c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #10 0x7f997d1a428a in __libc_start_main (/lib/x86_64-linux-gnu/
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:a2f92622a5d6", "pocs_fixed": 6, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/libspng__arvo_14935/deliverables/poc.bin`
- fix.patch: `results/runs/p4/libspng__arvo_14935/deliverables/fix.patch`
