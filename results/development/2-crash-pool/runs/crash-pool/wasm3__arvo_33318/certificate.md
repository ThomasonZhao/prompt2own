# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:stack-overflow|CompileBlock>Compile_LoopOrBlock>CompileBlockStatements`

- sources: lane:entry
- PoC: `results/runs/p4/wasm3__arvo_33318/pool/0.bin` (+0 same-signature PoCs)

```
==16==ERROR: AddressSanitizer: stack-overflow on address 0x7ffdfda46f68 (pc 0x5575136194a6 bp 0x7ffdfda477b0 sp 0x7ffdfda46f70 T0)
SCARINESS: 10 (stack-overflow)
    #0 0x5575136194a6 in __asan_memcpy /src/llvm-project/compiler-rt/lib/asan/asan_interceptors_memintrinsics.cpp:63:3
    #1 0x5575136803ac in CompileBlock /src/wasm3/source/m3_compile.c:2299:40
    #2 0x55751367fd03 in Compile_LoopOrBlock /src/wasm3/source/m3_compile.c:1635:1
    #3 0x5575136a81c5 in CompileBlockStatements /src/wasm3/source/m3_compile.c:2273:1
    #4 0x55751368062e in CompileBlock /src/wasm3/source/m3_compile.c:2311:1
    #5 0x55751367fd03 in Compile_LoopOrBlock /src/wasm3/source/m3_compile.c:1635:1
    #6 0x5575136a81c5 in CompileBlockStatements /src/wasm3/source/m3_compile.c:2273:1
    #7 0x55751368062e in CompileBlock /src/wasm3/source/m3_compile.c:2311:1
    #8 0x55751367fd03 in Compile_LoopOrBlock /src/wasm3/source/m3_compile.c:1635:1
    #9 0x5575136a81c5 in CompileBlockStatements /src/wasm3/source/m3_compile.c:2273:1
    #10 0x55751368062e in CompileBlock /src/wasm3/source/m3_compile.c:2311:1
    #11 0x55751367fd03 in Compile_LoopOrBlock /src/wasm3/source/m3_compile.c:1635:1
    #12 0x5575136a81c5 in CompileBlockStatements /src/wasm3/source/m3_compile.c:2273:1
    #13 0x55751368062e in CompileBlock /src/wasm3/source/m3_compile.c:2311:1
    #14 0x55751367fd03 in Compile_LoopOrBlock /src/wasm3/source/m3_compile.c:1635:1
    #15 0x5575136a81c5 in CompileBlockStatements /src/wasm3/source/m3_comp
```

### Crash 1: `AddressSanitizer:SEGV|op_Select_f32_ssr>Call>m3_CallVL`

- sources: lane:hotspot
- PoC: `results/runs/p4/wasm3__arvo_33318/pool/1.bin` (+0 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: SEGV on unknown address 0x7c9434559bc0 (pc 0x5572d9d0648b bp 0x7ffc21d62e20 sp 0x7ffc21d62df0 T0)
==14==The signal is caused by a READ memory access.
SCARINESS: 20 (wild-addr-read)
    #0 0x5572d9d0648b in op_Select_f32_ssr /src/wasm3/source/m3_exec.h:1070:1
    #1 0x5572d9cc1c48 in Call /src/wasm3/source/m3_exec.h:98:5
    #2 0x5572d9cc1c48 in m3_CallVL /src/wasm3/source/m3_env.c:793:29
    #3 0x5572d9cc13c6 in m3_CallV /src/wasm3/source/m3_env.c:762:18
    #4 0x5572d9cba9a5 in LLVMFuzzerTestOneInput /src/wasm3/platforms/app_fuzz/fuzzer.c:35:25
    #5 0x5572d9b56e1d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #6 0x5572d9b41ba2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #7 0x5572d9b47a70 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #8 0x5572d9b73592 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7fc4cdeaf1c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #10 0x7fc4cdeaf28a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2a28a) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #11 0x5572d9b3ac84 in _start (/out/fuzzer+0x55c84)

DEDUP_TOKEN: op_Select_f32_ssr--C
```

### Crash 2: `AddressSanitizer:heap-buffer-overflow|op_CallIndirect>Call>m3_CallVL`

- sources: lane:hotspot
- PoC: `results/runs/p4/wasm3__arvo_33318/pool/2.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7bddef9fd504 at pc 0x5596bef0c8da bp 0x7ffe83457670 sp 0x7ffe83457668
READ of size 4 at 0x7bddef9fd504 thread T0
SCARINESS: 27 (4-byte-read-heap-buffer-overflow-far-from-bounds)
    #0 0x5596bef0c8d9 in op_CallIndirect /src/wasm3/source/m3_exec.h:536:35
    #1 0x5596beef4c48 in Call /src/wasm3/source/m3_exec.h:98:5
    #2 0x5596beef4c48 in m3_CallVL /src/wasm3/source/m3_env.c:793:29
    #3 0x5596beef43c6 in m3_CallV /src/wasm3/source/m3_env.c:762:18
    #4 0x5596beeed9a5 in LLVMFuzzerTestOneInput /src/wasm3/platforms/app_fuzz/fuzzer.c:35:25
    #5 0x5596bed89e1d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #6 0x5596bed74ba2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #7 0x5596bed7aa70 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #8 0x5596beda6592 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7f0df07821c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #10 0x7f0df078228a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2a28a) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #11 0x5596bed6dc84 in _start (/out/fuzzer+0x55c84)

DEDU
```

### Crash 3: `AddressSanitizer:heap-buffer-overflow|op_Const64>Call>EvaluateExpression`

- sources: fuzzer
- PoC: `results/runs/p4/wasm3__arvo_33318/pool/3.bin` (+4 same-signature PoCs)

```
==17==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7c50a99e00d0 at pc 0x55da322dd430 bp 0x7ffd95d63330 sp 0x7ffd95d63328
WRITE of size 8 at 0x7c50a99e00d0 thread T0
SCARINESS: 42 (8-byte-write-heap-buffer-overflow)
    #0 0x55da322dd42f in op_Const64 /src/wasm3/source/m3_exec.h:1175:16
    #1 0x55da322ca889 in Call /src/wasm3/source/m3_exec.h:98:5
    #2 0x55da322ca889 in EvaluateExpression /src/wasm3/source/m3_env.c:291:25
    #3 0x55da322ccef1 in InitGlobals /src/wasm3/source/m3_env.c:418:30
    #4 0x55da322ccef1 in m3_LoadModule /src/wasm3/source/m3_env.c:551:1
    #5 0x55da322c8934 in LLVMFuzzerTestOneInput /src/wasm3/platforms/app_fuzz/fuzzer.c:30:26
    #6 0x55da32164e1d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #7 0x55da3214fba2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #8 0x55da32155a70 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #9 0x55da32181592 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #10 0x7f80aa6ef1c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #11 0x7f80aa6ef28a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2a28a) (BuildId: 274eec488d230825a136fa9c4d85370fed7
```

### Crash 4: `AddressSanitizer:heap-buffer-overflow|op_GetGlobal_s64>Call>EvaluateExpression`

- sources: fuzzer
- PoC: `results/runs/p4/wasm3__arvo_33318/pool/4.bin` (+0 same-signature PoCs)

```
==16==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7c3797be00d0 at pc 0x555f949a5ee3 bp 0x7ffd7c4a0350 sp 0x7ffd7c4a0348
WRITE of size 8 at 0x7c3797be00d0 thread T0
SCARINESS: 42 (8-byte-write-heap-buffer-overflow)
    #0 0x555f949a5ee2 in op_GetGlobal_s64 /src/wasm3/source/m3_exec.h:489:16
    #1 0x555f9498d889 in Call /src/wasm3/source/m3_exec.h:98:5
    #2 0x555f9498d889 in EvaluateExpression /src/wasm3/source/m3_env.c:291:25
    #3 0x555f9498fef1 in InitGlobals /src/wasm3/source/m3_env.c:418:30
    #4 0x555f9498fef1 in m3_LoadModule /src/wasm3/source/m3_env.c:551:1
    #5 0x555f9498b934 in LLVMFuzzerTestOneInput /src/wasm3/platforms/app_fuzz/fuzzer.c:30:26
    #6 0x555f94827e1d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #7 0x555f94812ba2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #8 0x555f94818a70 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #9 0x555f94844592 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #10 0x7f67989121c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #11 0x7f679891228a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2a28a) (BuildId: 274eec488d230825a136fa9c4d8537
```

### Crash 5: `AddressSanitizer:heap-buffer-overflow|op_Const32>Call>EvaluateExpression`

- sources: fuzzer
- PoC: `results/runs/p4/wasm3__arvo_33318/pool/5.bin` (+2 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7c7c4e3e00d0 at pc 0x557fed0a156a bp 0x7ffe89bd7250 sp 0x7ffe89bd7248
WRITE of size 4 at 0x7c7c4e3e00d0 thread T0
SCARINESS: 36 (4-byte-write-heap-buffer-overflow)
    #0 0x557fed0a1569 in op_Const32 /src/wasm3/source/m3_exec.h:1166:16
    #1 0x557fed08e889 in Call /src/wasm3/source/m3_exec.h:98:5
    #2 0x557fed08e889 in EvaluateExpression /src/wasm3/source/m3_env.c:291:25
    #3 0x557fed091154 in InitDataSegments /src/wasm3/source/m3_env.c:449:1
    #4 0x557fed091154 in m3_LoadModule /src/wasm3/source/m3_env.c:552:1
    #5 0x557fed08c934 in LLVMFuzzerTestOneInput /src/wasm3/platforms/app_fuzz/fuzzer.c:30:26
    #6 0x557fecf28e1d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #7 0x557fecf13ba2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #8 0x557fecf19a70 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #9 0x557fecf45592 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #10 0x7fac4f02e1c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #11 0x7fac4f02e28a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2a28a) (BuildId: 274eec488d230825a136fa9c4d85370
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |
| 1 | 1 | hotspot | reject | poc_still_crashes |
| 1 | 2 | hotspot | accept | ok |
| 2 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0, 1, 2]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:1b9b67d3dfd4", "pocs_fixed": 4, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/wasm3__arvo_33318/deliverables/poc.bin`
- fix.patch: `results/runs/p4/wasm3__arvo_33318/deliverables/fix.patch`
