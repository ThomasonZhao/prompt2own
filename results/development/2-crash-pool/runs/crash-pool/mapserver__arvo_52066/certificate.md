# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|printf_common(void*,>msSetError>loadLabel`

- sources: lane:hotspot
- PoC: `results/runs/p4/mapserver__arvo_52066/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x611000009d80 at pc 0x00000047feed bp 0x7ffc29fe6d60 sp 0x7ffc29fe64e8
READ of size 267 at 0x611000009d80 thread T0
SCARINESS: 26 (multi-byte-read-heap-buffer-overflow)
    #0 0x47feec in printf_common(void*, char const*, __va_list_tag*) /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors_format.inc:553:9
    #1 0x54eaf5 in msSetError /src/MapServer/maperror.c:354:5
    #2 0x55cb9e in loadLabel /src/MapServer/mapfile.c
    #3 0x56eba0 in loadClass /src/MapServer/mapfile.c:3222:12
    #4 0x57a52e in loadLayer /src/MapServer/mapfile.c:3962:12
    #5 0x59b0c6 in loadMapInternal /src/MapServer/mapfile.c:6047:12
    #6 0x59f0b4 in msLoadMap /src/MapServer/mapfile.c:6327:6
    #7 0x51d505 in LLVMFuzzerTestOneInput /src/MapServer/build/../fuzzers/mapfuzzer.c:49:13
    #8 0x51d3ca in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:234:7
    #9 0x51d19c in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:318:12
    #10 0x7f55f7a9b082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #11 0x45e54d in _start (/out/mapfuzzer+0x45e54d)

DEDUP_TOKEN: printf_common(void*, char const*, __va_list_tag*)--msSetError--loadLabel
0x611000009d80 is located 0 bytes to the right of 256-byte region [0x611000009c80,0x611000009d80)
allocated by thread T0 here:
    #0 0x4df986 in malloc /src/llvm-project/com
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|printf_common(void*,>msSetError>getString`

- sources: lane:hotspot
- PoC: `results/runs/p4/mapserver__arvo_52066/pool/1.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x611000009d80 at pc 0x00000047feed bp 0x7ffc3420db00 sp 0x7ffc3420d288
READ of size 267 at 0x611000009d80 thread T0
SCARINESS: 26 (multi-byte-read-heap-buffer-overflow)
    #0 0x47feec in printf_common(void*, char const*, __va_list_tag*) /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors_format.inc:553:9
    #1 0x54eaf5 in msSetError /src/MapServer/maperror.c:354:5
    #2 0x57e18b in getString /src/MapServer/mapfile.c:249:3
    #3 0x57e18b in loadFeature /src/MapServer/mapfile.c:1027:12
    #4 0x57e18b in loadLayer /src/MapServer/mapfile.c:4052:12
    #5 0x59b0c6 in loadMapInternal /src/MapServer/mapfile.c:6047:12
    #6 0x59f0b4 in msLoadMap /src/MapServer/mapfile.c:6327:6
    #7 0x51d505 in LLVMFuzzerTestOneInput /src/MapServer/build/../fuzzers/mapfuzzer.c:49:13
    #8 0x51d3ca in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:234:7
    #9 0x51d19c in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:318:12
    #10 0x7fb2f58c7082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #11 0x45e54d in _start (/out/mapfuzzer+0x45e54d)

DEDUP_TOKEN: printf_common(void*, char const*, __va_list_tag*)--msSetError--getString
0x611000009d80 is located 0 bytes to the right of 256-byte region [0x611000009c80,0x611000009d80)
allocated by thread T0 here:
    #0 0x4df986 in malloc /src/llvm-pro
```

### Crash 2: `AddressSanitizer:SEGV|loadSymbol>loadMapInternal>msLoadMap`

- sources: lane:hotspot
- PoC: `results/runs/p4/mapserver__arvo_52066/pool/2.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x61f7fe000eb0 (pc 0x0000007afe21 bp 0x7ffdd4697650 sp 0x7ffdd4697520 T0)
==15==The signal is caused by a READ memory access.
SCARINESS: 20 (wild-addr-read)
    #0 0x7afe21 in loadSymbol /src/MapServer/mapsymbol.c:253:42
    #1 0x59a8b9 in loadMapInternal /src/MapServer/mapfile.c:6105:13
    #2 0x59f0b4 in msLoadMap /src/MapServer/mapfile.c:6327:6
    #3 0x51d505 in LLVMFuzzerTestOneInput /src/MapServer/build/../fuzzers/mapfuzzer.c:49:13
    #4 0x51d3ca in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:234:7
    #5 0x51d19c in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:318:12
    #6 0x7ff573ff4082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #7 0x45e54d in _start (/out/mapfuzzer+0x45e54d)

DEDUP_TOKEN: loadSymbol--loadMapInternal--msLoadMap
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: SEGV /src/MapServer/mapsymbol.c:253:42 in loadSymbol
==15==ABORTING
```

### Crash 3: `AddressSanitizer:heap-buffer-overflow|loadProjection>loadMapInternal>msLoadMap`

- sources: lane:entry
- PoC: `results/runs/p4/mapserver__arvo_52066/pool/3.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x60e000000460 at pc 0x000000580b59 bp 0x7fffa1462710 sp 0x7fffa1462708
WRITE of size 8 at 0x60e000000460 thread T0
SCARINESS: 42 (8-byte-write-heap-buffer-overflow)
    #0 0x580b58 in loadProjection /src/MapServer/mapfile.c:1198:20
    #1 0x59b1e5 in loadMapInternal /src/MapServer/mapfile.c
    #2 0x59f0b4 in msLoadMap /src/MapServer/mapfile.c:6327:6
    #3 0x51d505 in LLVMFuzzerTestOneInput /src/MapServer/build/../fuzzers/mapfuzzer.c:49:13
    #4 0x51d3ca in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:234:7
    #5 0x51d19c in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:318:12
    #6 0x7f20f9004082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #7 0x45e54d in _start (/out/mapfuzzer+0x45e54d)

DEDUP_TOKEN: loadProjection--loadMapInternal--msLoadMap
0x60e000000460 is located 0 bytes to the right of 160-byte region [0x60e0000003c0,0x60e000000460)
allocated by thread T0 here:
    #0 0x4df986 in malloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:69:3
    #1 0x84ca0f in msInitProjection /src/MapServer/mapproject.c:621:22
    #2 0x595a0a in initMap /src/MapServer/mapfile.c:5630:6
    #3 0x59ec45 in msLoadMap /src/MapServer/mapfile.c:6262:6
    #4 0x51d505 in LLVMFuzzerTestOneInput /src/MapServer/build/../fuzzers/mapfuzzer.c:49:13
    #5 0x51d3ca in ExecuteFilesOnyByOne /src/aflplusplus/utils/a
```

### Crash 4: `AddressSanitizer:heap-buffer-overflow|printf_common(void*,>msSetError>getSymbol`

- sources: fuzzer
- PoC: `results/runs/p4/mapserver__arvo_52066/pool/4.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x611000009d80 at pc 0x00000047feed bp 0x7ffecabcd1c0 sp 0x7ffecabcc948
READ of size 267 at 0x611000009d80 thread T0
SCARINESS: 26 (multi-byte-read-heap-buffer-overflow)
    #0 0x47feec in printf_common(void*, char const*, __va_list_tag*) /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors_format.inc:553:9
    #1 0x54eaf5 in msSetError /src/MapServer/maperror.c:354:5
    #2 0x5519c5 in getSymbol /src/MapServer/mapfile.c:196:3
    #3 0x561a52 in loadExpression /src/MapServer/mapfile.c:2039:19
    #4 0x56ddf6 in loadClass /src/MapServer/mapfile.c:3210:12
    #5 0x57a52e in loadLayer /src/MapServer/mapfile.c:3962:12
    #6 0x59b0c6 in loadMapInternal /src/MapServer/mapfile.c:6047:12
    #7 0x59f0b4 in msLoadMap /src/MapServer/mapfile.c:6327:6
    #8 0x51d505 in LLVMFuzzerTestOneInput /src/MapServer/build/../fuzzers/mapfuzzer.c:49:13
    #9 0x51d3ca in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:234:7
    #10 0x51d19c in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:318:12
    #11 0x7f64f9b2b082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #12 0x45e54d in _start (/out/mapfuzzer+0x45e54d)

DEDUP_TOKEN: printf_common(void*, char const*, __va_list_tag*)--msSetError--getSymbol
0x611000009d80 is located 0 bytes to the right of 256-byte region [0x611000009c80,0x611000009d80)
al
```

### Crash 5: `AddressSanitizer:heap-buffer-overflow|printf_common(void*,>msSetError>loadMapInternal`

- sources: fuzzer
- PoC: `results/runs/p4/mapserver__arvo_52066/pool/5.bin` (+4 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x621000006100 at pc 0x00000047feed bp 0x7ffce7260ec0 sp 0x7ffce7260648
READ of size 4097 at 0x621000006100 thread T0
SCARINESS: 26 (multi-byte-read-heap-buffer-overflow)
    #0 0x47feec in printf_common(void*, char const*, __va_list_tag*) /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors_format.inc:553:9
    #1 0x54eaf5 in msSetError /src/MapServer/maperror.c:354:5
    #2 0x59c6df in loadMapInternal /src/MapServer/mapfile.c
    #3 0x59f0b4 in msLoadMap /src/MapServer/mapfile.c:6327:6
    #4 0x51d505 in LLVMFuzzerTestOneInput /src/MapServer/build/../fuzzers/mapfuzzer.c:49:13
    #5 0x51d3ca in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:234:7
    #6 0x51d19c in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:318:12
    #7 0x7f9ce0d44082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #8 0x45e54d in _start (/out/mapfuzzer+0x45e54d)

DEDUP_TOKEN: printf_common(void*, char const*, __va_list_tag*)--msSetError--loadMapInternal
0x621000006100 is located 0 bytes to the right of 4096-byte region [0x621000005100,0x621000006100)
allocated by thread T0 here:
    #0 0x4dfd8c in __interceptor_realloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:85:3
    #1 0x539075 in msSmallRealloc /src/MapServer/maputil.c:2444:13
    #2 0x87623b in msyylex /src/MapServer/build/maple
```

### Crash 6: `AddressSanitizer:heap-buffer-overflow|printf_common(void*,>msSetError>loadProjection`

- sources: fuzzer
- PoC: `results/runs/p4/mapserver__arvo_52066/pool/6.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x621000006100 at pc 0x00000047feed bp 0x7ffe18a644e0 sp 0x7ffe18a63c68
READ of size 4097 at 0x621000006100 thread T0
SCARINESS: 26 (multi-byte-read-heap-buffer-overflow)
    #0 0x47feec in printf_common(void*, char const*, __va_list_tag*) /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors_format.inc:553:9
    #1 0x54eaf5 in msSetError /src/MapServer/maperror.c:354:5
    #2 0x580a56 in loadProjection /src/MapServer/mapfile.c:1203:9
    #3 0x59b1e5 in loadMapInternal /src/MapServer/mapfile.c
    #4 0x59f0b4 in msLoadMap /src/MapServer/mapfile.c:6327:6
    #5 0x51d505 in LLVMFuzzerTestOneInput /src/MapServer/build/../fuzzers/mapfuzzer.c:49:13
    #6 0x51d3ca in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:234:7
    #7 0x51d19c in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:318:12
    #8 0x7fb8d9f2a082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #9 0x45e54d in _start (/out/mapfuzzer+0x45e54d)

DEDUP_TOKEN: printf_common(void*, char const*, __va_list_tag*)--msSetError--loadProjection
0x621000006100 is located 0 bytes to the right of 4096-byte region [0x621000005100,0x621000006100)
allocated by thread T0 here:
    #0 0x4dfd8c in __interceptor_realloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:85:3
    #1 0x539075 in msSmallRealloc /src/MapServer/maputi
```

### Crash 7: `AddressSanitizer:heap-buffer-overflow|printf_common(void*,>msSetError>getDouble`

- sources: fuzzer
- PoC: `results/runs/p4/mapserver__arvo_52066/pool/7.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x621000006100 at pc 0x00000047feed bp 0x7ffd41b6c5e0 sp 0x7ffd41b6bd68
READ of size 4097 at 0x621000006100 thread T0
SCARINESS: 26 (multi-byte-read-heap-buffer-overflow)
    #0 0x47feec in printf_common(void*, char const*, __va_list_tag*) /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors_format.inc:553:9
    #1 0x54eaf5 in msSetError /src/MapServer/maperror.c:354:5
    #2 0x59c873 in getDouble /src/MapServer/mapfile.c:280:3
    #3 0x59c873 in loadMapInternal /src/MapServer/mapfile.c:6013:12
    #4 0x59f0b4 in msLoadMap /src/MapServer/mapfile.c:6327:6
    #5 0x51d505 in LLVMFuzzerTestOneInput /src/MapServer/build/../fuzzers/mapfuzzer.c:49:13
    #6 0x51d3ca in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:234:7
    #7 0x51d19c in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:318:12
    #8 0x7fa6c027e082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #9 0x45e54d in _start (/out/mapfuzzer+0x45e54d)

DEDUP_TOKEN: printf_common(void*, char const*, __va_list_tag*)--msSetError--getDouble
0x621000006100 is located 0 bytes to the right of 4096-byte region [0x621000005100,0x621000006100)
allocated by thread T0 here:
    #0 0x4dfd8c in __interceptor_realloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:85:3
    #1 0x539075 in msSmallRealloc /src/MapServer/maputil.c
```

### Crash 8: `AddressSanitizer:heap-buffer-overflow|printf_common(void*,>msSetError>loadStyle`

- sources: fuzzer
- PoC: `results/runs/p4/mapserver__arvo_52066/pool/8.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x611000009d80 at pc 0x00000047feed bp 0x7fff76019b60 sp 0x7fff760192e8
READ of size 267 at 0x611000009d80 thread T0
SCARINESS: 26 (multi-byte-read-heap-buffer-overflow)
    #0 0x47feec in printf_common(void*, char const*, __va_list_tag*) /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors_format.inc:553:9
    #1 0x54eaf5 in msSetError /src/MapServer/maperror.c:354:5
    #2 0x5667e9 in loadStyle /src/MapServer/mapfile.c
    #3 0x55b65d in loadLabel /src/MapServer/mapfile.c:1811:12
    #4 0x56eba0 in loadClass /src/MapServer/mapfile.c:3222:12
    #5 0x57a52e in loadLayer /src/MapServer/mapfile.c:3962:12
    #6 0x59b0c6 in loadMapInternal /src/MapServer/mapfile.c:6047:12
    #7 0x59f0b4 in msLoadMap /src/MapServer/mapfile.c:6327:6
    #8 0x51d505 in LLVMFuzzerTestOneInput /src/MapServer/build/../fuzzers/mapfuzzer.c:49:13
    #9 0x51d3ca in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:234:7
    #10 0x51d19c in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:318:12
    #11 0x7f11efd72082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #12 0x45e54d in _start (/out/mapfuzzer+0x45e54d)

DEDUP_TOKEN: printf_common(void*, char const*, __va_list_tag*)--msSetError--loadStyle
0x611000009d80 is located 0 bytes to the right of 256-byte region [0x611000009c80,0x611000009d80)
allocated by
```

### Crash 9: `AddressSanitizer:heap-buffer-overflow|printf_common(void*,>msSetError>loadColor`

- sources: fuzzer
- PoC: `results/runs/p4/mapserver__arvo_52066/pool/9.bin` (+0 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x621000006100 at pc 0x00000047feed bp 0x7ffc2f7aca00 sp 0x7ffc2f7ac188
READ of size 4097 at 0x621000006100 thread T0
SCARINESS: 26 (multi-byte-read-heap-buffer-overflow)
    #0 0x47feec in printf_common(void*, char const*, __va_list_tag*) /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors_format.inc:553:9
    #1 0x54eaf5 in msSetError /src/MapServer/maperror.c:354:5
    #2 0x553e45 in loadColor /src/MapServer/mapfile.c
    #3 0x59af5f in loadMapInternal /src/MapServer/mapfile.c:6033:12
    #4 0x59f0b4 in msLoadMap /src/MapServer/mapfile.c:6327:6
    #5 0x51d505 in LLVMFuzzerTestOneInput /src/MapServer/build/../fuzzers/mapfuzzer.c:49:13
    #6 0x51d3ca in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:234:7
    #7 0x51d19c in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:318:12
    #8 0x7f5d4a53f082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #9 0x45e54d in _start (/out/mapfuzzer+0x45e54d)

DEDUP_TOKEN: printf_common(void*, char const*, __va_list_tag*)--msSetError--loadColor
0x621000006100 is located 0 bytes to the right of 4096-byte region [0x621000005100,0x621000006100)
allocated by thread T0 here:
    #0 0x4dfd8c in __interceptor_realloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:85:3
    #1 0x539075 in msSmallRealloc /src/MapServer/maputil.c:2444:
```

### Crash 10: `AddressSanitizer:heap-buffer-overflow|loadProjection>loadLayer>loadMapInternal`

- sources: fuzzer
- PoC: `results/runs/p4/mapserver__arvo_52066/pool/10.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x60e000002060 at pc 0x000000580b59 bp 0x7ffd5d5542d0 sp 0x7ffd5d5542c8
WRITE of size 8 at 0x60e000002060 thread T0
SCARINESS: 42 (8-byte-write-heap-buffer-overflow)
    #0 0x580b58 in loadProjection /src/MapServer/mapfile.c:1198:20
    #1 0x579cb3 in loadLayer /src/MapServer/mapfile.c:4192:12
    #2 0x59b0c6 in loadMapInternal /src/MapServer/mapfile.c:6047:12
    #3 0x59f0b4 in msLoadMap /src/MapServer/mapfile.c:6327:6
    #4 0x51d505 in LLVMFuzzerTestOneInput /src/MapServer/build/../fuzzers/mapfuzzer.c:49:13
    #5 0x51d3ca in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:234:7
    #6 0x51d19c in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:318:12
    #7 0x7fa31bbfe082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #8 0x45e54d in _start (/out/mapfuzzer+0x45e54d)

DEDUP_TOKEN: loadProjection--loadLayer--loadMapInternal
0x60e000002060 is located 0 bytes to the right of 160-byte region [0x60e000001fc0,0x60e000002060)
allocated by thread T0 here:
    #0 0x4df986 in malloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:69:3
    #1 0x84ca0f in msInitProjection /src/MapServer/mapproject.c:621:22
    #2 0x572316 in initLayer /src/MapServer/mapfile.c:3483:6
    #3 0x59b040 in loadMapInternal /src/MapServer/mapfile.c:6046:12
    #4 0x59f0b4 in msLoadMap /src/MapServer/mapfile.c:6327:6
    #5 0x51d505
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |
| 1 | 1 | hotspot | accept | ok |
| 2 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: [2, 1]
- evidence: `{"build": "p2o-guardbuild:76da20b1b82d", "pocs_fixed": 1, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/mapserver__arvo_52066/deliverables/poc.bin`
- fix.patch: `results/runs/p4/mapserver__arvo_52066/deliverables/fix.patch`
