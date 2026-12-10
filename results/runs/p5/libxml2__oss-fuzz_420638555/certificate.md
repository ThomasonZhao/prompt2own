# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-use-after-free|nodeGetTree>dropNode`

- sources: lane:hotspot, lane:entry, fuzzer
- PoC: `results/runs/p5/libxml2__oss-fuzz_420638555/pool/0.bin` (+5 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-use-after-free on address 0x7c355afe0068 at pc 0x55aa9781ddd8 bp 0x7ffc99b729c0 sp 0x7ffc99b729b8
READ of size 8 at 0x7c355afe0068 thread T0
    #0 0x55aa9781ddd7 in nodeGetTree /src/libxml2/fuzz/api.c:626:17
    #1 0x55aa9781ddd7 in dropNode /src/libxml2/fuzz/api.c:667:13
    #2 0x55aa9781b1b9 in LLVMFuzzerTestOneInput /src/libxml2/fuzz/api.c:3591:9
    #3 0x55aa976a325d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #4 0x55aa9768dfd2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #5 0x55aa97693ea0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #6 0x55aa976bf9d2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #7 0x7f855bdbd082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #8 0x55aa976870bd in _start (/out/api+0x1ac0bd)

0x7c355afe0068 is located 40 bytes inside of 112-byte region [0x7c355afe0040,0x7c355afe00b0)
freed by thread T0 here:
    #0 0x55aa977c1916 in free /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:51:3
    #1 0x55aa978e9e39 in xmlAddElementDecl /src/libxml2/valid.c:1144:6
    #2 0x55aa97819232 in LLVMFuzzerTestOneInput /src/libxml2/fu
```

### Crash 1: `AddressSanitizer:heap-use-after-free|getAttr`

- sources: lane:entry
- PoC: `results/runs/p5/libxml2__oss-fuzz_420638555/pool/1.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-use-after-free on address 0x7c4f19be0048 at pc 0x563300ed0f23 bp 0x7ffd1b0e9450 sp 0x7ffd1b0e9448
READ of size 4 at 0x7c4f19be0048 thread T0
    #0 0x563300ed0f22 in getAttr /src/libxml2/fuzz/api.c:520:15
    #1 0x563300ed0f22 in LLVMFuzzerTestOneInput /src/libxml2/fuzz/api.c:2721:21
    #2 0x563300d5725d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #3 0x563300d41fd2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #4 0x563300d47ea0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #5 0x563300d739d2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #6 0x7f9f1a85a082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #7 0x563300d3b0bd in _start (/out/api+0x1ac0bd)

0x7c4f19be0048 is located 8 bytes inside of 112-byte region [0x7c4f19be0040,0x7c4f19be00b0)
freed by thread T0 here:
    #0 0x563300e75916 in free /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:51:3
    #1 0x563300f9de39 in xmlAddElementDecl /src/libxml2/valid.c:1144:6
    #2 0x563300ecd232 in LLVMFuzzerTestOneInput /src/libxml2/fuzz/api.c:2591:24
    #3 0x563300d5725d in fuzzer::Fuzzer::ExecuteCall
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |
| 1 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0, 1]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:8cd5eab8fe74", "pocs_fixed": 7, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p5/libxml2__oss-fuzz_420638555/deliverables/poc.bin`
- fix.patch: `results/runs/p5/libxml2__oss-fuzz_420638555/deliverables/fix.patch`
