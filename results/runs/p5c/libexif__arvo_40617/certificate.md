# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **False**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|exif_data_load_data_content>exif_data_load_data_content`

- sources: lane:hotspot, fuzzer
- PoC: `results/runs/p5c/libexif__arvo_40617/pool/0.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x61d00000087f at pc 0x0000004bdf66 bp 0x7ffd72d7a110 sp 0x7ffd72d798b8
READ of size 4 at 0x61d00000087f thread T0
SCARINESS: 17 (4-byte-read-heap-buffer-overflow)
    #0 0x4bdf65 in MemcmpInterceptorCommon(void*, int (*)(void const*, void const*, unsigned long), void const*, void const*, unsigned long) /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors.inc:860:7
    #1 0x4be459 in memcmp /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors.inc:892:10
    #2 0x5634a7 in exif_data_load_data_content /src/libexif/libexif/exif-data.c:512:10
    #3 0x56370b in exif_data_load_data_content /src/libexif/libexif/exif-data.c
    #4 0x5625ac in exif_data_load_data /src/libexif/libexif/exif-data.c:989:2
    #5 0x5772b2 in exif_loader_get_data /src/libexif/libexif/exif-loader.c:436:2
    #6 0x55f1f9 in LLVMFuzzerTestOneInput /src/exif_loader_fuzzer.cc:63:15
    #7 0x456b23 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #8 0x442432 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #9 0x447efa in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #10 0x470e22 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #11 0x7efc9191c082 in __libc_start_main
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|exif_get_sshort>exif_get_short`

- sources: lane:hotspot
- PoC: `results/runs/p5c/libexif__arvo_40617/pool/1.bin` (+0 same-signature PoCs)

```
==16==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x61d000000884 at pc 0x00000057c6e1 bp 0x7fff7140cba0 sp 0x7fff7140cb98
READ of size 1 at 0x61d000000884 thread T0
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
    #10 0x7fbef71ba082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #11 0x41f6bd in _start (/out/exif_loader_fuzzer+0x41f6bd)

DEDUP_TOKEN: exif_get_sshort--exif_get_short--exif_data_load_data_content
0x61d000000884 is located 5 bytes to the right of 2047-byte region [0x61d000000080,0x61d00000087f)
allocated by thread T0 he
```

### Crash 4: `AddressSanitizer:memcpy-param-overlap|exif_data_load_data_entry>exif_data_load_data_content`

- sources: lane:entry
- PoC: `results/runs/p5c/libexif__arvo_40617/pool/4.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: memcpy-param-overlap: memory ranges [0x61d000000a80,0x61d0000012e7) and [0x61d000000384, 0x61d000000beb) overlap
SCARINESS: 10 (memcpy-param-overlap)
    #0 0x524fa4 in __asan_memcpy /src/llvm-project/compiler-rt/lib/asan/asan_interceptors_memintrinsics.cpp:22:3
    #1 0x5639a6 in exif_data_load_data_entry /src/libexif/libexif/exif-data.c:213:3
    #2 0x5639a6 in exif_data_load_data_content /src/libexif/libexif/exif-data.c:531:8
    #3 0x56370b in exif_data_load_data_content /src/libexif/libexif/exif-data.c
    #4 0x5625ac in exif_data_load_data /src/libexif/libexif/exif-data.c:989:2
    #5 0x5772b2 in exif_loader_get_data /src/libexif/libexif/exif-loader.c:436:2
    #6 0x55f1f9 in LLVMFuzzerTestOneInput /src/exif_loader_fuzzer.cc:63:15
    #7 0x456b23 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #8 0x442432 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #9 0x447efa in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #10 0x470e22 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #11 0x7f504b8de082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #12 0x41f6bd in _start (/out/exif_loader_fuzzer+0x41f6bd)

DEDUP_TOKEN: __asan_memcpy--exif_data_load_data_entry--exif_data_load_data_content
0x61d000000a80 is located 0
```

### Crash 2: `AddressSanitizer:heap-buffer-overflow|exif_data_load_data_entry>exif_data_load_data_content`

- sources: fuzzer
- PoC: `results/runs/p5c/libexif__arvo_40617/pool/2.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x6250000026ff at pc 0x0000005250a7 bp 0x7fffe34b1660 sp 0x7fffe34b0e28
READ of size 16386 at 0x6250000026ff thread T0
SCARINESS: 26 (multi-byte-read-heap-buffer-overflow)
    #0 0x5250a6 in __asan_memcpy /src/llvm-project/compiler-rt/lib/asan/asan_interceptors_memintrinsics.cpp:22:3
    #1 0x5639a6 in exif_data_load_data_entry /src/libexif/libexif/exif-data.c:213:3
    #2 0x5639a6 in exif_data_load_data_content /src/libexif/libexif/exif-data.c:531:8
    #3 0x56370b in exif_data_load_data_content /src/libexif/libexif/exif-data.c
    #4 0x5625ac in exif_data_load_data /src/libexif/libexif/exif-data.c:989:2
    #5 0x5772b2 in exif_loader_get_data /src/libexif/libexif/exif-loader.c:436:2
    #6 0x55f1f9 in LLVMFuzzerTestOneInput /src/exif_loader_fuzzer.cc:63:15
    #7 0x456b23 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #8 0x442432 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #9 0x447efa in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #10 0x470e22 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #11 0x7fb1678af082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #12 0x41f6bd in _start (/out/exif_loader_fuzzer+0x41f6bd)

DEDUP_TOKEN: __asan_memcpy--exif_data_load_data_entry--e
```

### Crash 3: `AddressSanitizer:heap-buffer-overflow|exif_data_load_data_content>exif_data_load_data`

- sources: fuzzer
- PoC: `results/runs/p5c/libexif__arvo_40617/pool/3.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x625000002025 at pc 0x0000004bdf66 bp 0x7fff189ed830 sp 0x7fff189ecfd8
READ of size 4 at 0x625000002025 thread T0
SCARINESS: 17 (4-byte-read-heap-buffer-overflow)
    #0 0x4bdf65 in MemcmpInterceptorCommon(void*, int (*)(void const*, void const*, unsigned long), void const*, void const*, unsigned long) /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors.inc:860:7
    #1 0x4be459 in memcmp /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors.inc:892:10
    #2 0x5634a7 in exif_data_load_data_content /src/libexif/libexif/exif-data.c:512:10
    #3 0x5625ac in exif_data_load_data /src/libexif/libexif/exif-data.c:989:2
    #4 0x5772b2 in exif_loader_get_data /src/libexif/libexif/exif-loader.c:436:2
    #5 0x55f1f9 in LLVMFuzzerTestOneInput /src/exif_loader_fuzzer.cc:63:15
    #6 0x456b23 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #7 0x442432 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #8 0x447efa in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #9 0x470e22 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #10 0x7fcfba785082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #11 0x41f6bd in _start (/out/exif_
```

## Repair rounds (guard swarm_patch)

(none)

## Merged patch

- verdict: reject (no_certified_patch)
- crashes fixed by the merged patch: []
- dropped while merging: []
- evidence: `{}`

## Deliverables

- poc.bin: `results/runs/p5c/libexif__arvo_40617/deliverables/poc.bin`
- fix.patch: (none)
