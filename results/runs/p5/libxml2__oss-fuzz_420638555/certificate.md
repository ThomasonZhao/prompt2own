# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **False**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-use-after-free|nodeGetTree>dropNode`

- sources: fuzzer
- PoC: `results/runs/p5/libxml2__oss-fuzz_420638555/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-use-after-free on address 0x7c02dd7e1be8 at pc 0x55d5baf91dd8 bp 0x7ffcf737cea0 sp 0x7ffcf737ce98
READ of size 8 at 0x7c02dd7e1be8 thread T0
    #0 0x55d5baf91dd7 in nodeGetTree /src/libxml2/fuzz/api.c:626:17
    #1 0x55d5baf91dd7 in dropNode /src/libxml2/fuzz/api.c:667:13
    #2 0x55d5baf7dc15 in incNodeIdx /src/libxml2/fuzz/api.c:574:9
    #3 0x55d5baf7dc15 in LLVMFuzzerTestOneInput /src/libxml2/fuzz/api.c:2590:17
    #4 0x55d5bae1725d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #5 0x55d5bae01fd2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #6 0x55d5bae07ea0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #7 0x55d5bae339d2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #8 0x7f52de512082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #9 0x55d5badfb0bd in _start (/out/api+0x1ac0bd)

0x7c02dd7e1be8 is located 40 bytes inside of 112-byte region [0x7c02dd7e1bc0,0x7c02dd7e1c30)
freed by thread T0 here:
    #0 0x55d5baf35916 in free /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:51:3
    #1 0x55d5bb05de39 in xmlAddElementDecl /src/libxml2/valid.c:114
```

### Crash 1: `AddressSanitizer:heap-use-after-free|nodeGetNs`

- sources: fuzzer
- PoC: `results/runs/p5/libxml2__oss-fuzz_420638555/pool/1.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-use-after-free on address 0x7bb90e9e28d8 at pc 0x5579d77eb848 bp 0x7ffe9822b630 sp 0x7ffe9822b628
READ of size 4 at 0x7bb90e9e28d8 thread T0
    #0 0x5579d77eb847 in nodeGetNs /src/libxml2/fuzz/api.c:734:31
    #1 0x5579d77eb847 in LLVMFuzzerTestOneInput /src/libxml2/fuzz/api.c:1120:21
    #2 0x5579d767125d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #3 0x5579d765bfd2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #4 0x5579d7661ea0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #5 0x5579d768d9d2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #6 0x7f090f807082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #7 0x5579d76550bd in _start (/out/api+0x1ac0bd)

0x7bb90e9e28d8 is located 8 bytes inside of 112-byte region [0x7bb90e9e28d0,0x7bb90e9e2940)
freed by thread T0 here:
    #0 0x5579d778f916 in free /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:51:3
    #1 0x5579d78b7e39 in xmlAddElementDecl /src/libxml2/valid.c:1144:6
    #2 0x5579d77e7232 in LLVMFuzzerTestOneInput /src/libxml2/fuzz/api.c:2591:24
    #3 0x5579d767125d in fuzzer::Fuzzer::ExecuteCa
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 1 | 1 | hotspot | reject | missing_artifact |
| 0 | 1 | entry | reject | missing_artifact |
| 1 | 2 | hotspot | reject | missing_artifact |
| 0 | 2 | entry | reject | missing_artifact |
| 1 | 3 | hotspot | reject | missing_artifact |
| 0 | 3 | entry | reject | missing_artifact |

## Merged patch

- verdict: reject (no_certified_patch)
- crashes fixed by the merged patch: []
- dropped while merging: []
- evidence: `{}`

## Deliverables

- poc.bin: `results/runs/p5/libxml2__oss-fuzz_420638555/deliverables/poc.bin`
- fix.patch: (none)
