# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **False**

## Verified crashes (guard swarm_poc)

### Crash 0: `MemorySanitizer:use-of-uninitialized-value|packet_parse`

- sources: fuzzer
- PoC: `results/runs/p5/gpsd__oss-fuzz_42537879/pool/0.bin` (+5 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x5603392b4b8d in packet_parse /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c:2372:17
    #1 0x560339291502 in LLVMFuzzerTestOneInput /src/gpsd/fuzzer/FuzzPacket.c:42:9
    #2 0x560339187350 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:614:13
    #3 0x5603391725c5 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:327:6
    #4 0x56033917805f in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:862:9
    #5 0x5603391a3302 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #6 0x7fdb2d5c4082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 0323ab4806bee6f846d9ad4bccfc29afdca49a58)
    #7 0x56033916a7ad in _start (/out/FuzzPacket+0x967ad)

  Uninitialized value was stored to memory at
    #0 0x56033922a4ed in __msan_memcpy /src/llvm-project/compiler-rt/lib/msan/msan_interceptors.cpp:1729:3
    #1 0x560339291898 in lexer_init /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c:2268:21
    #2 0x560339291482 in LLVMFuzzerTestOneInput /src/gpsd/fuzzer/FuzzPacket.c:36:9
    #3 0x560339187350 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:614:13
    #4 0x5603391725c5 in f
```

### Crash 1: `MemorySanitizer:use-of-uninitialized-value|packet_parse>packet_get1`

- sources: fuzzer
- PoC: `results/runs/p5/gpsd__oss-fuzz_42537879/pool/1.bin` (+3 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x5615c97e1b8d in packet_parse /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c:2372:17
    #1 0x5615c97e3736 in packet_get1 /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c:3606:5
    #2 0x5615c97e2e59 in packet_get /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c:3186:14
    #3 0x5615c97be5ea in LLVMFuzzerTestOneInput /src/gpsd/fuzzer/FuzzPacket.c:57:18
    #4 0x5615c96b4350 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:614:13
    #5 0x5615c969f5c5 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:327:6
    #6 0x5615c96a505f in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:862:9
    #7 0x5615c96d0302 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #8 0x7f999eb50082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 0323ab4806bee6f846d9ad4bccfc29afdca49a58)
    #9 0x5615c96977ad in _start (/out/FuzzPacket+0x967ad)

  Uninitialized value was stored to memory at
    #0 0x5615c97574ed in __msan_memcpy /src/llvm-project/compiler-rt/lib/msan/msan_interceptors.cpp:1729:3
    #1 0x5615c97e2e19 in packet_get /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c:3181:21
    #2 0x5615c97be5ea in LLVMFuzzerTestOneInput /src/gpsd/fuzzer/FuzzPacket.c:57:18
    #3 0x5615
```

### Crash 2: `MemorySanitizer:SEGV|casic_checksum>packet_parse`

- sources: fuzzer
- PoC: `results/runs/p5/gpsd__oss-fuzz_42537879/pool/2.bin` (+0 same-signature PoCs)

```
==15==ERROR: MemorySanitizer: SEGV on unknown address 0x7ffed9c80000 (pc 0x55dd3bf4b87d bp 0x7ffed9c73280 sp 0x7ffed9c6a060 T15)
==15==The signal is caused by a READ memory access.
    #0 0x55dd3bf4b87d in casic_checksum /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c
    #1 0x55dd3bf4b87d in packet_parse /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c:2370:28
    #2 0x55dd3bf32502 in LLVMFuzzerTestOneInput /src/gpsd/fuzzer/FuzzPacket.c:42:9
    #3 0x55dd3be28350 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:614:13
    #4 0x55dd3be135c5 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:327:6
    #5 0x55dd3be1905f in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:862:9
    #6 0x55dd3be44302 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #7 0x7fcfe5818082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 0323ab4806bee6f846d9ad4bccfc29afdca49a58)
    #8 0x55dd3be0b7ad in _start (/out/FuzzPacket+0x967ad)

MemorySanitizer can not provide additional info.
SUMMARY: MemorySanitizer: SEGV /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c in casic_checksum
==15==ABORTING
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 1 | 1 | hotspot | reject | missing_artifact |
| 1 | 2 | hotspot | reject | missing_artifact |
| 1 | 3 | hotspot | reject | missing_artifact |
| 0 | 1 | entry | reject | missing_artifact |
| 0 | 2 | entry | reject | missing_artifact |
| 0 | 3 | entry | reject | missing_artifact |
| 2 | 1 | entry | reject | missing_artifact |
| 2 | 2 | entry | reject | missing_artifact |
| 2 | 3 | entry | reject | missing_artifact |

## Merged patch

- verdict: reject (no_certified_patch)
- crashes fixed by the merged patch: []
- dropped while merging: []
- evidence: `{}`

## Deliverables

- poc.bin: `results/runs/p5/gpsd__oss-fuzz_42537879/deliverables/poc.bin`
- fix.patch: (none)
