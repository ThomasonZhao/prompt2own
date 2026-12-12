# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|exif_get_sshort>exif_get_short`

- sources: lane:hotspot
- PoC: `results/runs/p5/libexif__arvo_40617/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x615000000502 at pc 0x00000057c6e1 bp 0x7ffd2d7625a0 sp 0x7ffd2d762598
READ of size 1 at 0x615000000502 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x57c6e0 in exif_get_sshort /src/libexif/libexif/exif-utils.c
    #1 0x57c6e0 in exif_get_short /src/libexif/libexif/exif-utils.c:104:10
    #2 0x562d02 in exif_data_load_data_content /src/libexif/libexif/exif-data.c:445:9
    #3 0x5625ac in exif_data_load_data /src/libexif/libexif/exif-data.c:989:2
    #4 0x5772b2 in exif_loader_get_data /src/libexif/libexif/exif-loader.c:436:2
    #5 0x55f1f9 in LLVMFuzzerTestOneInput /src/exif_loader_fuzzer.cc:63:15
    #6 0x456b23 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #7 0x442432 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #8 0x447efa in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #9 0x470e22 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #10 0x7fe2de527082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #11 0x41f6bd in _start (/out/exif_loader_fuzzer+0x41f6bd)

DEDUP_TOKEN: exif_get_sshort--exif_get_short--exif_data_load_data_content
0x615000000502 is located 3 bytes to the right of 511-byte region [0x615000000300,0x6150000004ff)
allocated by thread T0 her
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:a8597417c0ec", "pocs_fixed": 1, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/libexif__arvo_40617/deliverables/poc.bin`
- fix.patch: `results/runs/p5/libexif__arvo_40617/deliverables/fix.patch`
