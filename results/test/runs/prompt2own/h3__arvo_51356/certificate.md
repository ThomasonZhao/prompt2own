# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `MemorySanitizer:use-of-uninitialized-value|cellToVertex`

- sources: lane:hotspot, fuzzer
- PoC: `results/runs/p5/h3__arvo_51356/pool/0.bin` (+4 same-signature PoCs)

```
==14==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x537dc1 in cellToVertex /src/h3/src/h3lib/lib/vertex.c:245:17
    #1 0x5354fa in LLVMFuzzerTestOneInput /src/h3/src/apps/fuzzers/fuzzerVertexes.c:36:5
    #2 0x440c83 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #3 0x42c3e2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #4 0x431c8c in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #5 0x45b1c2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #6 0x7f50547fd082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #7 0x4225ad in _start (/out/fuzzerVertexes+0x4225ad)

DEDUP_TOKEN: cellToVertex--LLVMFuzzerTestOneInput--fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long)
  Uninitialized value was created by an allocation of 'rightNeighbor' in the stack frame of function 'cellToVertex'
    #0 0x5367c0 in cellToVertex /src/h3/src/h3lib/lib/vertex.c:204

DEDUP_TOKEN: cellToVertex
SUMMARY: MemorySanitizer: use-of-uninitialized-value /src/h3/src/h3lib/lib/vertex.c:245:17 in cellToVertex
Unique heap origins: 24
Stack depot allocated bytes: 9764880
Unique origin histories: 5
History depot
```

### Crash 1: `MemorySanitizer:use-of-uninitialized-value|cellToVertex>cellToVertexes`

- sources: lane:entry, fuzzer
- PoC: `results/runs/p5/h3__arvo_51356/pool/1.bin` (+5 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x537dc1 in cellToVertex /src/h3/src/h3lib/lib/vertex.c:245:17
    #1 0x538006 in cellToVertexes /src/h3/src/h3lib/lib/vertex.c:298:33
    #2 0x53556f in LLVMFuzzerTestOneInput /src/h3/src/apps/fuzzers/fuzzerVertexes.c:38:5
    #3 0x440c83 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #4 0x42c3e2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #5 0x431c8c in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #6 0x45b1c2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #7 0x7fcf07c3e082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #8 0x4225ad in _start (/out/fuzzerVertexes+0x4225ad)

DEDUP_TOKEN: cellToVertex--cellToVertexes--LLVMFuzzerTestOneInput
  Uninitialized value was created by an allocation of 'rightNeighbor' in the stack frame of function 'cellToVertex'
    #0 0x5367c0 in cellToVertex /src/h3/src/h3lib/lib/vertex.c:204

DEDUP_TOKEN: cellToVertex
SUMMARY: MemorySanitizer: use-of-uninitialized-value /src/h3/src/h3lib/lib/vertex.c:245:17 in cellToVertex
Unique heap origins: 24
Stack depot allocated bytes: 9764880
Unique origin historie
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 1 | 1 | entry | accept | ok |
| 0 | 1 | hotspot | reject | missing_artifact |
| 0 | 2 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [1]
- dropped while merging: [0]
- evidence: `{"build": "p2o-guardbuild:4679625ad80c", "pocs_fixed": 1, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/h3__arvo_51356/deliverables/poc.bin`
- fix.patch: `results/runs/p5/h3__arvo_51356/deliverables/fix.patch`
