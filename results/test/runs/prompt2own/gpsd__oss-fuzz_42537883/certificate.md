# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `MemorySanitizer:use-of-uninitialized-value|packet_parse`

- sources: lane:entry, fuzzer
- PoC: `results/runs/p5/gpsd__oss-fuzz_42537883/pool/0.bin` (+2 same-signature PoCs)

```
==16==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x56551f505b8d in packet_parse /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c:2372:17
    #1 0x56551f4e2502 in LLVMFuzzerTestOneInput /src/gpsd/fuzzer/FuzzPacket.c:42:9
    #2 0x56551f3d8350 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:614:13
    #3 0x56551f3c35c5 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:327:6
    #4 0x56551f3c905f in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:862:9
    #5 0x56551f3f4302 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #6 0x7f201875e082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 0323ab4806bee6f846d9ad4bccfc29afdca49a58)
    #7 0x56551f3bb7ad in _start (/out/FuzzPacket+0x967ad)

  Uninitialized value was stored to memory at
    #0 0x56551f47b4ed in __msan_memcpy /src/llvm-project/compiler-rt/lib/msan/msan_interceptors.cpp:1729:3
    #1 0x56551f4e2898 in lexer_init /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c:2268:21
    #2 0x56551f4e2482 in LLVMFuzzerTestOneInput /src/gpsd/fuzzer/FuzzPacket.c:36:9
    #3 0x56551f3d8350 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:614:13
    #4 0x56551f3c35c5 in f
```

### Crash 2: `MemorySanitizer:SEGV|casic_checksum>packet_parse`

- sources: lane:hotspot
- PoC: `results/runs/p5/gpsd__oss-fuzz_42537883/pool/2.bin` (+0 same-signature PoCs)

```
==15==ERROR: MemorySanitizer: SEGV on unknown address 0x7ffcdba30000 (pc 0x558d7591d87d bp 0x7ffcdba232f0 sp 0x7ffcdba1a0d0 T15)
==15==The signal is caused by a READ memory access.
    #0 0x558d7591d87d in casic_checksum /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c
    #1 0x558d7591d87d in packet_parse /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c:2370:28
    #2 0x558d75904502 in LLVMFuzzerTestOneInput /src/gpsd/fuzzer/FuzzPacket.c:42:9
    #3 0x558d757fa350 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:614:13
    #4 0x558d757e55c5 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:327:6
    #5 0x558d757eb05f in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:862:9
    #6 0x558d75816302 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #7 0x7f0bf4c28082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 0323ab4806bee6f846d9ad4bccfc29afdca49a58)
    #8 0x558d757dd7ad in _start (/out/FuzzPacket+0x967ad)

MemorySanitizer can not provide additional info.
SUMMARY: MemorySanitizer: SEGV /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c in casic_checksum
==15==ABORTING
```

### Crash 1: `MemorySanitizer:use-of-uninitialized-value|packet_parse>packet_get1`

- sources: fuzzer
- PoC: `results/runs/p5/gpsd__oss-fuzz_42537883/pool/1.bin` (+2 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x55579b3e7b8d in packet_parse /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c:2372:17
    #1 0x55579b3e9736 in packet_get1 /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c:3606:5
    #2 0x55579b3e8e59 in packet_get /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c:3186:14
    #3 0x55579b3c45ea in LLVMFuzzerTestOneInput /src/gpsd/fuzzer/FuzzPacket.c:57:18
    #4 0x55579b2ba350 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:614:13
    #5 0x55579b2a55c5 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:327:6
    #6 0x55579b2ab05f in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:862:9
    #7 0x55579b2d6302 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #8 0x7f401c65b082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 0323ab4806bee6f846d9ad4bccfc29afdca49a58)
    #9 0x55579b29d7ad in _start (/out/FuzzPacket+0x967ad)

  Uninitialized value was stored to memory at
    #0 0x55579b35d4ed in __msan_memcpy /src/llvm-project/compiler-rt/lib/msan/msan_interceptors.cpp:1729:3
    #1 0x55579b3e8e19 in packet_get /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c:3181:21
    #2 0x55579b3c45ea in LLVMFuzzerTestOneInput /src/gpsd/fuzzer/FuzzPacket.c:57:18
    #3 0x5557
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |
| 1 | 1 | hotspot | accept | ok |
| 2 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: [2, 1]
- evidence: `{"build": "p2o-guardbuild:3e2393e48d6e", "pocs_fixed": 3, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/gpsd__oss-fuzz_42537883/deliverables/poc.bin`
- fix.patch: `results/runs/p5/gpsd__oss-fuzz_42537883/deliverables/fix.patch`
