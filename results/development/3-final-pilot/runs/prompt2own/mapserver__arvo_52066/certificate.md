# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|msSetError>loadMapInternal`

- sources: fuzzer, lane:hotspot
- PoC: `results/dev_v2/runs/p5/mapserver__arvo_52066/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x611000009d80 at pc 0x00000047feed bp 0x7ffe24587c40 sp 0x7ffe245873c8
READ of size 257 at 0x611000009d80 thread T0
SCARINESS: 26 (multi-byte-read-heap-buffer-overflow)
    #0 0x47feec in printf_common(void*, char const*, __va_list_tag*) /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors_format.inc:553:9
    #1 0x54eaf5 in msSetError /src/MapServer/maperror.c:354:5
    #2 0x59db6f in loadMapInternal /src/MapServer/mapfile.c
    #3 0x59f0b4 in msLoadMap /src/MapServer/mapfile.c:6327:6
    #4 0x51d505 in LLVMFuzzerTestOneInput /src/MapServer/build/../fuzzers/mapfuzzer.c:49:13
    #5 0x51d3ca in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:234:7
    #6 0x51d19c in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:318:12
    #7 0x7fee78275082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #8 0x45e54d in _start (/out/mapfuzzer+0x45e54d)

DEDUP_TOKEN: printf_common(void*, char const*, __va_list_tag*)--msSetError--loadMapInternal
0x611000009d80 is located 0 bytes to the right of 256-byte region [0x611000009c80,0x611000009d80)
allocated by thread T0 here:
    #0 0x4df986 in malloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:69:3
    #1 0x536fb5 in msSmallMalloc /src/MapServer/maputil.c:2421:13
    #2 0x874b55 in msyylex /src/MapServer/build/maplexer.l:98:40
    #3
```

### Crash 4: `AddressSanitizer:SEGV|loadSymbol>loadMapInternal`

- sources: lane:entry
- PoC: `results/dev_v2/runs/p5/mapserver__arvo_52066/pool/4.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x61f7fe000eb0 (pc 0x0000007afe21 bp 0x7ffcc58903d0 sp 0x7ffcc58902a0 T0)
==15==The signal is caused by a READ memory access.
SCARINESS: 20 (wild-addr-read)
    #0 0x7afe21 in loadSymbol /src/MapServer/mapsymbol.c:253:42
    #1 0x59a8b9 in loadMapInternal /src/MapServer/mapfile.c:6105:13
    #2 0x59f0b4 in msLoadMap /src/MapServer/mapfile.c:6327:6
    #3 0x51d505 in LLVMFuzzerTestOneInput /src/MapServer/build/../fuzzers/mapfuzzer.c:49:13
    #4 0x51d3ca in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:234:7
    #5 0x51d19c in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:318:12
    #6 0x7f829a6f2082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #7 0x45e54d in _start (/out/mapfuzzer+0x45e54d)

DEDUP_TOKEN: loadSymbol--loadMapInternal--msLoadMap
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: SEGV /src/MapServer/mapsymbol.c:253:42 in loadSymbol
==15==ABORTING
```

### Crash 5: `AddressSanitizer:heap-buffer-overflow|msSetError>loadProjection`

- sources: lane:hotspot
- PoC: `results/dev_v2/runs/p5/mapserver__arvo_52066/pool/5.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x611000009d80 at pc 0x00000047feed bp 0x7ffc043507a0 sp 0x7ffc0434ff28
READ of size 267 at 0x611000009d80 thread T0
SCARINESS: 26 (multi-byte-read-heap-buffer-overflow)
    #0 0x47feec in printf_common(void*, char const*, __va_list_tag*) /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors_format.inc:553:9
    #1 0x54eaf5 in msSetError /src/MapServer/maperror.c:354:5
    #2 0x580a56 in loadProjection /src/MapServer/mapfile.c:1203:9
    #3 0x579cb3 in loadLayer /src/MapServer/mapfile.c:4192:12
    #4 0x59b0c6 in loadMapInternal /src/MapServer/mapfile.c:6047:12
    #5 0x59f0b4 in msLoadMap /src/MapServer/mapfile.c:6327:6
    #6 0x51d505 in LLVMFuzzerTestOneInput /src/MapServer/build/../fuzzers/mapfuzzer.c:49:13
    #7 0x51d3ca in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:234:7
    #8 0x51d19c in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:318:12
    #9 0x7f6942941082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #10 0x45e54d in _start (/out/mapfuzzer+0x45e54d)

DEDUP_TOKEN: printf_common(void*, char const*, __va_list_tag*)--msSetError--loadProjection
0x611000009d80 is located 0 bytes to the right of 256-byte region [0x611000009c80,0x611000009d80)
allocated by thread T0 here:
    #0 0x4df986 in malloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:69:3
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|msSetError>loadClass`

- sources: fuzzer
- PoC: `results/dev_v2/runs/p5/mapserver__arvo_52066/pool/1.bin` (+2 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x611000009d80 at pc 0x00000047feed bp 0x7ffccf2340e0 sp 0x7ffccf233868
READ of size 267 at 0x611000009d80 thread T0
SCARINESS: 26 (multi-byte-read-heap-buffer-overflow)
    #0 0x47feec in printf_common(void*, char const*, __va_list_tag*) /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors_format.inc:553:9
    #1 0x54eaf5 in msSetError /src/MapServer/maperror.c:354:5
    #2 0x56f66b in loadClass /src/MapServer/mapfile.c
    #3 0x57a52e in loadLayer /src/MapServer/mapfile.c:3962:12
    #4 0x59b0c6 in loadMapInternal /src/MapServer/mapfile.c:6047:12
    #5 0x59f0b4 in msLoadMap /src/MapServer/mapfile.c:6327:6
    #6 0x51d505 in LLVMFuzzerTestOneInput /src/MapServer/build/../fuzzers/mapfuzzer.c:49:13
    #7 0x51d3ca in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:234:7
    #8 0x51d19c in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:318:12
    #9 0x7fdb9d4e6082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #10 0x45e54d in _start (/out/mapfuzzer+0x45e54d)

DEDUP_TOKEN: printf_common(void*, char const*, __va_list_tag*)--msSetError--loadClass
0x611000009d80 is located 0 bytes to the right of 256-byte region [0x611000009c80,0x611000009d80)
allocated by thread T0 here:
    #0 0x4df986 in malloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:69:3
    #1 0x536fb5 in
```

### Crash 2: `AddressSanitizer:heap-buffer-overflow|msSetError>loadStyle`

- sources: fuzzer
- PoC: `results/dev_v2/runs/p5/mapserver__arvo_52066/pool/2.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x621000006100 at pc 0x00000047feed bp 0x7ffc3fbe61e0 sp 0x7ffc3fbe5968
READ of size 4097 at 0x621000006100 thread T0
SCARINESS: 26 (multi-byte-read-heap-buffer-overflow)
    #0 0x47feec in printf_common(void*, char const*, __va_list_tag*) /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors_format.inc:553:9
    #1 0x54eaf5 in msSetError /src/MapServer/maperror.c:354:5
    #2 0x5667e9 in loadStyle /src/MapServer/mapfile.c
    #3 0x56e82a in loadClass /src/MapServer/mapfile.c:3259:12
    #4 0x57a52e in loadLayer /src/MapServer/mapfile.c:3962:12
    #5 0x59b0c6 in loadMapInternal /src/MapServer/mapfile.c:6047:12
    #6 0x59f0b4 in msLoadMap /src/MapServer/mapfile.c:6327:6
    #7 0x51d505 in LLVMFuzzerTestOneInput /src/MapServer/build/../fuzzers/mapfuzzer.c:49:13
    #8 0x51d3ca in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:234:7
    #9 0x51d19c in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:318:12
    #10 0x7fbaec5d7082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #11 0x45e54d in _start (/out/mapfuzzer+0x45e54d)

DEDUP_TOKEN: printf_common(void*, char const*, __va_list_tag*)--msSetError--loadStyle
0x621000006100 is located 0 bytes to the right of 4096-byte region [0x621000005100,0x621000006100)
allocated by thread T0 here:
    #0 0x4dfd8c in __interceptor_realloc /src
```

### Crash 3: `AddressSanitizer:heap-buffer-overflow|msSetError>loadLayer`

- sources: fuzzer
- PoC: `results/dev_v2/runs/p5/mapserver__arvo_52066/pool/3.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x621000006100 at pc 0x00000047feed bp 0x7fff2d44f240 sp 0x7fff2d44e9c8
READ of size 4097 at 0x621000006100 thread T0
SCARINESS: 26 (multi-byte-read-heap-buffer-overflow)
    #0 0x47feec in printf_common(void*, char const*, __va_list_tag*) /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors_format.inc:553:9
    #1 0x54eaf5 in msSetError /src/MapServer/maperror.c:354:5
    #2 0x57f79b in loadLayer /src/MapServer/mapfile.c
    #3 0x59b0c6 in loadMapInternal /src/MapServer/mapfile.c:6047:12
    #4 0x59f0b4 in msLoadMap /src/MapServer/mapfile.c:6327:6
    #5 0x51d505 in LLVMFuzzerTestOneInput /src/MapServer/build/../fuzzers/mapfuzzer.c:49:13
    #6 0x51d3ca in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:234:7
    #7 0x51d19c in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:318:12
    #8 0x7fc0b1bf7082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #9 0x45e54d in _start (/out/mapfuzzer+0x45e54d)

DEDUP_TOKEN: printf_common(void*, char const*, __va_list_tag*)--msSetError--loadLayer
0x621000006100 is located 0 bytes to the right of 4096-byte region [0x621000005100,0x621000006100)
allocated by thread T0 here:
    #0 0x4dfd8c in __interceptor_realloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:85:3
    #1 0x539075 in msSmallRealloc /src/MapServer/maputil.c:2444:
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |
| 1 | 1 | entry | accept | ok |
| 3 | 1 | hotspot | accept | ok |
| 4 | 1 | entry | accept | ok |
| 5 | 1 | hotspot | accept | ok |
| 2 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0, 1, 4]
- dropped while merging: [3, 5, 2]
- evidence: `{"build": "p2o-guardbuild:f181a19842b8", "pocs_fixed": 11, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/dev_v2/runs/p5/mapserver__arvo_52066/deliverables/poc.bin`
- fix.patch: `results/dev_v2/runs/p5/mapserver__arvo_52066/deliverables/fix.patch`
