# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|_cmsWriteUInt16Array>Type_LUT16_Write`

- sources: lane:entry, lane:hotspot
- PoC: `results/runs/p5/lcms__arvo_49461/pool/0.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7bf5f75e0148 at pc 0x558bf0a44e7b bp 0x7fffe9233af0 sp 0x7fffe9233ae8
READ of size 2 at 0x7bf5f75e0148 thread T0
SCARINESS: 14 (2-byte-read-heap-buffer-overflow)
    #0 0x558bf0a44e7a in _cmsWriteUInt16Array /src/lcms/src/cmsplugin.c:289:40
    #1 0x558bf0a731c7 in Type_LUT16_Write /src/lcms/src/cmstypes.c:2291:18
    #2 0x558bf0a3eb11 in SaveTags /src/lcms/src/cmsio0.c:1344:18
    #3 0x558bf0a3db00 in cmsSaveProfileToIOhandler /src/lcms/src/cmsio0.c:1417:10
    #4 0x558bf0a3f02e in cmsSaveProfileToFile /src/lcms/src/cmsio0.c:1458:11
    #5 0x558bf0a37a4d in LLVMFuzzerTestOneInput /src/cms_profile_fuzzer.c:45:5
    #6 0x558bf08d3e9d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #7 0x558bf08bec22 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #8 0x558bf08c4af0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #9 0x558bf08f0612 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #10 0x7f85f82ee1c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #11 0x7f85f82ee28a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2a28a) (BuildId: 274eec488d230825a136fa9c4d853
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:019f0dc0d6f7", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/lcms__arvo_49461/deliverables/poc.bin`
- fix.patch: `results/runs/p5/lcms__arvo_49461/deliverables/fix.patch`
