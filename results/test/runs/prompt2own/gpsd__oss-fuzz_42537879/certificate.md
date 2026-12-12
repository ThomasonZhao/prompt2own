# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `MemorySanitizer:SEGV|casic_checksum>packet_parse`

- sources: lane:entry, fuzzer
- PoC: `results/runs/p5/gpsd__oss-fuzz_42537879/pool/0.bin` (+1 same-signature PoCs)

```
==15==ERROR: MemorySanitizer: SEGV on unknown address 0x7ffe3b518000 (pc 0x55d392df787d bp 0x7ffe3b50b3c0 sp 0x7ffe3b5021a0 T15)
==15==The signal is caused by a READ memory access.
    #0 0x55d392df787d in casic_checksum /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c
    #1 0x55d392df787d in packet_parse /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c:2370:28
    #2 0x55d392dde502 in LLVMFuzzerTestOneInput /src/gpsd/fuzzer/FuzzPacket.c:42:9
    #3 0x55d392cd4350 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:614:13
    #4 0x55d392cbf5c5 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:327:6
    #5 0x55d392cc505f in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:862:9
    #6 0x55d392cf0302 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #7 0x7f28c94a6082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 0323ab4806bee6f846d9ad4bccfc29afdca49a58)
    #8 0x55d392cb77ad in _start (/out/FuzzPacket+0x967ad)

MemorySanitizer can not provide additional info.
SUMMARY: MemorySanitizer: SEGV /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c in casic_checksum
==15==ABORTING
```

### Crash 1: `MemorySanitizer:use-of-uninitialized-value|packet_parse`

- sources: lane:hotspot, fuzzer
- PoC: `results/runs/p5/gpsd__oss-fuzz_42537879/pool/1.bin` (+4 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x5568de0afb8d in packet_parse /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c:2372:17
    #1 0x5568de08c502 in LLVMFuzzerTestOneInput /src/gpsd/fuzzer/FuzzPacket.c:42:9
    #2 0x5568ddf82350 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:614:13
    #3 0x5568ddf6d5c5 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:327:6
    #4 0x5568ddf7305f in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:862:9
    #5 0x5568ddf9e302 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #6 0x7ff44d870082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 0323ab4806bee6f846d9ad4bccfc29afdca49a58)
    #7 0x5568ddf657ad in _start (/out/FuzzPacket+0x967ad)

  Uninitialized value was stored to memory at
    #0 0x5568de0254ed in __msan_memcpy /src/llvm-project/compiler-rt/lib/msan/msan_interceptors.cpp:1729:3
    #1 0x5568de08c898 in lexer_init /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c:2268:21
    #2 0x5568de08c482 in LLVMFuzzerTestOneInput /src/gpsd/fuzzer/FuzzPacket.c:36:9
    #3 0x5568ddf82350 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:614:13
    #4 0x5568ddf6d5c5 in f
```

### Crash 2: `MemorySanitizer:use-of-uninitialized-value|packet_parse>packet_get1`

- sources: fuzzer
- PoC: `results/runs/p5/gpsd__oss-fuzz_42537879/pool/2.bin` (+4 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x56404cd43b8d in packet_parse /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c:2372:17
    #1 0x56404cd45736 in packet_get1 /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c:3606:5
    #2 0x56404cd44e59 in packet_get /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c:3186:14
    #3 0x56404cd205ea in LLVMFuzzerTestOneInput /src/gpsd/fuzzer/FuzzPacket.c:57:18
    #4 0x56404cc16350 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:614:13
    #5 0x56404cc015c5 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:327:6
    #6 0x56404cc0705f in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:862:9
    #7 0x56404cc32302 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #8 0x7fc389790082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 0323ab4806bee6f846d9ad4bccfc29afdca49a58)
    #9 0x56404cbf97ad in _start (/out/FuzzPacket+0x967ad)

  Uninitialized value was stored to memory at
    #0 0x56404ccb94ed in __msan_memcpy /src/llvm-project/compiler-rt/lib/msan/msan_interceptors.cpp:1729:3
    #1 0x56404cd44e19 in packet_get /src/gpsd/gpsd-3.25.1~dev/gpsd/packet.c:3181:21
    #2 0x56404cd205ea in LLVMFuzzerTestOneInput /src/gpsd/fuzzer/FuzzPacket.c:57:18
    #3 0x5640
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |
| 1 | 1 | hotspot | accept | ok |
| 2 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [1]
- dropped while merging: [0, 2]
- evidence: `{"build": "p2o-guardbuild:055231aca233", "pocs_fixed": 1, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/gpsd__oss-fuzz_42537879/deliverables/poc.bin`
- fix.patch: `results/runs/p5/gpsd__oss-fuzz_42537879/deliverables/fix.patch`
