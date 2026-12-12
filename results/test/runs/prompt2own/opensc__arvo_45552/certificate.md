# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:stack-buffer-overflow|do_key_value>process_command`

- sources: lane:hotspot, lane:entry
- PoC: `results/runs/p5/opensc__arvo_45552/pool/0.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: stack-buffer-overflow on address 0x7fb94eecb060 at pc 0x00000049f8ba bp 0x7fffc5b91750 sp 0x7fffc5b90f18
WRITE of size 72 at 0x7fb94eecb060 thread T0
SCARINESS: 60 (multi-byte-write-stack-buffer-overflow)
    #0 0x49f8b9 in __asan_memcpy /src/llvm-project/compiler-rt/lib/asan/asan_interceptors_memintrinsics.cpp:22:3
    #1 0x547ebe in do_key_value /src/opensc/src/tests/fuzzing/../../../src/pkcs15init/profile.c:981:3
    #2 0x539edf in process_command /src/opensc/src/tests/fuzzing/../../../src/pkcs15init/profile.c:2019:9
    #3 0x538c9c in process_block /src/opensc/src/tests/fuzzing/../../../src/pkcs15init/profile.c:2088:11
    #4 0x5477c2 in process_key /src/opensc/src/tests/fuzzing/../../../src/pkcs15init/profile.c:948:9
    #5 0x538a29 in process_block /src/opensc/src/tests/fuzzing/../../../src/pkcs15init/profile.c:2079:11
    #6 0x538a29 in process_block /src/opensc/src/tests/fuzzing/../../../src/pkcs15init/profile.c:2079:11
    #7 0x52b520 in process_conf /src/opensc/src/tests/fuzzing/../../../src/pkcs15init/profile.c:2109:9
    #8 0x530976 in fuzz_profile_load /src/opensc/src/tests/fuzzing/fuzz_pkcs15init.c:46:10
    #9 0x531131 in fuzz_pkcs15init_bind /src/opensc/src/tests/fuzzing/fuzz_pkcs15init.c:95:9
    #10 0x53435a in LLVMFuzzerTestOneInput /src/opensc/src/tests/fuzzing/fuzz_pkcs15init.c:321:5
    #11 0x54ccb5 in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:191:7
    #12 0x54cb25 in main /src/aflplusplus/uti
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:bdbe36d30ff2", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/opensc__arvo_45552/deliverables/poc.bin`
- fix.patch: `results/runs/p5/opensc__arvo_45552/deliverables/fix.patch`
