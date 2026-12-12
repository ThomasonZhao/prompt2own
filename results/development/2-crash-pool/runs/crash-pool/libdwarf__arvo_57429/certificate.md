# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:attempting|free`

- sources: lane:hotspot
- PoC: `results/runs/p4/libdwarf__arvo_57429/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: attempting free on address which was not malloc()-ed: 0x7c58251e00f8 in thread T0
SCARINESS: 40 (bad-free)
    #0 0x55af03388ce6 in free /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:51:3
    #1 0x55af033cd0ad in LLVMFuzzerTestOneInput /src/libdwarf/fuzz/fuzz_die_cu_attrs.c:185:11
    #2 0x55af033cc049 in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:267:7
    #3 0x55af033cbe49 in LLVMFuzzerRunDriver /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c
    #4 0x55af033cb9eb in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:323:10
    #5 0x7ff825f1a1c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #6 0x7ff825f1a28a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2a28a) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #7 0x55af032e44e4 in _start (/out/fuzz_die_cu_attrs+0x514e4)

DEDUP_TOKEN: __interceptor_free--LLVMFuzzerTestOneInput--ExecuteFilesOnyByOne
0x7c58251e00f8 is located 24 bytes inside of 62-byte region [0x7c58251e00e0,0x7c58251e011e)
allocated by thread T0 here:
    #0 0x55af03388f84 in malloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:67:3
    #1 0x55af034b0972 in elf_load_nolibelf_section /src/libdwarf/src/lib/libdwarf/dwarf_elfread.c:239:26

DEDUP_TOKEN: __interceptor_malloc--elf_load_nolibelf_section
SUMMARY: AddressSanitizer: bad-free /src/libdwarf/fuzz/fuzz_die_cu_attrs.c:185:11 in LLVMFuzzerTestOn
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:42b2d18d99d3", "pocs_fixed": 1, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/libdwarf__arvo_57429/deliverables/poc.bin`
- fix.patch: `results/runs/p4/libdwarf__arvo_57429/deliverables/fix.patch`
