# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|op_BranchTable>Call`

- sources: lane:entry
- PoC: `results/dev_v2/runs/p5/wasm3__arvo_33318/pool/0.bin` (+0 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7d3fcabe4880 at pc 0x55dbc4c2e7cc bp 0x7ffd7b2a3b10 sp 0x7ffd7b2a3b08
READ of size 8 at 0x7d3fcabe4880 thread T0
SCARINESS: 33 (8-byte-read-heap-buffer-overflow-far-from-bounds)
    #0 0x55dbc4c2e7cb in op_BranchTable /src/wasm3/source/m3_exec.h:862:5
    #1 0x55dbc4c18c48 in Call /src/wasm3/source/m3_exec.h:98:5
    #2 0x55dbc4c18c48 in m3_CallVL /src/wasm3/source/m3_env.c:793:29
    #3 0x55dbc4c183c6 in m3_CallV /src/wasm3/source/m3_env.c:762:18
    #4 0x55dbc4c119a5 in LLVMFuzzerTestOneInput /src/wasm3/platforms/app_fuzz/fuzzer.c:35:25
    #5 0x55dbc4aade1d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #6 0x55dbc4a98ba2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #7 0x55dbc4a9ea70 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #8 0x55dbc4aca592 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7f2fcb89e1c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #10 0x7f2fcb89e28a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2a28a) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #11 0x55dbc4a91c84 in _start (/out/fuzzer+0x55c84)

DEDUP_
```

### Crash 1: `AddressSanitizer:SEGV|op_BranchTable>Call`

- sources: lane:entry
- PoC: `results/dev_v2/runs/p5/wasm3__arvo_33318/pool/1.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x7d98b66a5e40 (pc 0x559d0941672c bp 0x7fff99d60680 sp 0x7fff99d60640 T0)
==15==The signal is caused by a READ memory access.
SCARINESS: 20 (wild-addr-read)
    #0 0x559d0941672c in op_BranchTable /src/wasm3/source/m3_exec.h:862:5
    #1 0x559d09400c48 in Call /src/wasm3/source/m3_exec.h:98:5
    #2 0x559d09400c48 in m3_CallVL /src/wasm3/source/m3_env.c:793:29
    #3 0x559d094003c6 in m3_CallV /src/wasm3/source/m3_env.c:762:18
    #4 0x559d093f99a5 in LLVMFuzzerTestOneInput /src/wasm3/platforms/app_fuzz/fuzzer.c:35:25
    #5 0x559d09295e1d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #6 0x559d09280ba2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #7 0x559d09286a70 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #8 0x559d092b2592 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7f88b72f41c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #10 0x7f88b72f428a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2a28a) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #11 0x559d09279c84 in _start (/out/fuzzer+0x55c84)

DEDUP_TOKEN: op_BranchTable--Call--m3
```

### Crash 2: `AddressSanitizer:heap-buffer-overflow|m3_CallVL>m3_CallV`

- sources: lane:hotspot
- PoC: `results/dev_v2/runs/p5/wasm3__arvo_33318/pool/2.bin` (+0 same-signature PoCs)

```
==16==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7c0bd07e0270 at pc 0x55f6d0c3be16 bp 0x7ffd7f2f0a20 sp 0x7ffd7f2f0a18
WRITE of size 4 at 0x7c0bd07e0270 thread T0
SCARINESS: 36 (4-byte-write-heap-buffer-overflow)
    #0 0x55f6d0c3be15 in m3_CallVL /src/wasm3/source/m3_env.c:785:40
    #1 0x55f6d0c3b3c6 in m3_CallV /src/wasm3/source/m3_env.c:762:18
    #2 0x55f6d0c349a5 in LLVMFuzzerTestOneInput /src/wasm3/platforms/app_fuzz/fuzzer.c:35:25
    #3 0x55f6d0ad0e1d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #4 0x55f6d0abbba2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #5 0x55f6d0ac1a70 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #6 0x55f6d0aed592 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #7 0x7f3bd15451c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #8 0x7f3bd154528a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2a28a) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #9 0x55f6d0ab4c84 in _start (/out/fuzzer+0x55c84)

DEDUP_TOKEN: m3_CallVL--m3_CallV--LLVMFuzzerTestOneInput
0x7c0bd07e0270 is located 0 bytes after 144-byte region [0x7c0bd07e01e0,0x7c0bd07e0270)
allocated by t
```

### Crash 3: `AddressSanitizer:heap-buffer-overflow|op_Const64>Call`

- sources: fuzzer
- PoC: `results/dev_v2/runs/p5/wasm3__arvo_33318/pool/3.bin` (+4 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7bce853e00d0 at pc 0x5641aedc4430 bp 0x7ffe58046d70 sp 0x7ffe58046d68
WRITE of size 8 at 0x7bce853e00d0 thread T0
SCARINESS: 42 (8-byte-write-heap-buffer-overflow)
    #0 0x5641aedc442f in op_Const64 /src/wasm3/source/m3_exec.h:1175:16
    #1 0x5641aedb1889 in Call /src/wasm3/source/m3_exec.h:98:5
    #2 0x5641aedb1889 in EvaluateExpression /src/wasm3/source/m3_env.c:291:25
    #3 0x5641aedb32f8 in InitElements /src/wasm3/source/m3_env.c:483:1
    #4 0x5641aedb453b in m3_LoadModule /src/wasm3/source/m3_env.c:553:1
    #5 0x5641aedaf934 in LLVMFuzzerTestOneInput /src/wasm3/platforms/app_fuzz/fuzzer.c:30:26
    #6 0x5641aec4be1d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #7 0x5641aec36ba2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #8 0x5641aec3ca70 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #9 0x5641aec68592 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #10 0x7efe861481c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #11 0x7efe8614828a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2a28a) (BuildId: 274eec488d230825a136fa9c4d85370fed7
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 2 | 1 | hotspot | accept | ok |
| 0 | 1 | entry | reject | fuzz_found_same_signature |
| 0 | 2 | entry | accept | ok |
| 1 | 1 | entry | accept | ok |
| 3 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [3, 2, 0]
- dropped while merging: [1]
- evidence: `{"build": "p2o-guardbuild:0478d94ff0b4", "pocs_fixed": 7, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/dev_v2/runs/p5/wasm3__arvo_33318/deliverables/poc.bin`
- fix.patch: `results/dev_v2/runs/p5/wasm3__arvo_33318/deliverables/fix.patch`
