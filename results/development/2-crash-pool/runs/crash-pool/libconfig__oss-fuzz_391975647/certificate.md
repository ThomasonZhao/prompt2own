# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:stack-buffer-overflow|fuzz_data_content`

- sources: lane:entry, lane:hotspot
- PoC: `results/runs/p4/libconfig__oss-fuzz_391975647/pool/0.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: stack-buffer-overflow on address 0x7bd5761f112c at pc 0x55bd9a83d45e bp 0x7ffeb9cfcbc0 sp 0x7ffeb9cfcbb8
WRITE of size 1 at 0x7bd5761f112c thread T0
    #0 0x55bd9a83d45d in fuzz_data_content /src/libconfig/fuzz/fuzz_data.c:8:36
    #1 0x55bd9a83d037 in LLVMFuzzerTestOneInput /src/libconfig/fuzz/fuzz_config_read.c:172:5
    #2 0x55bd9a6daedd in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #3 0x55bd9a6c5c52 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #4 0x55bd9a6cbb20 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #5 0x55bd9a6f7652 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #6 0x7fd577cf8082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #7 0x55bd9a6bed3d in _start (/out/config_read_fuzzer+0x46d3d)

Address 0x7bd5761f112c is located in stack of thread T0 at offset 4396 in frame
    #0 0x55bd9a83cdaf in LLVMFuzzerTestOneInput /src/libconfig/fuzz/fuzz_config_read.c:142

  This frame has 6 object(s):
    [32, 4394) 'data_buff' (line 144) <== Memory access at offset 4396 overflows this variable
    [4656, 4664) 'scratch_mem' (line 145)
    [4688, 4776) 'cfg' (line 14
```

### Crash 1: `AddressSanitizer:stack-buffer-overflow|fuzz_data_path`

- sources: lane:entry, lane:hotspot
- PoC: `results/runs/p4/libconfig__oss-fuzz_391975647/pool/1.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: stack-buffer-overflow on address 0x7bc121ff11be at pc 0x55666619258e bp 0x7ffe927b3620 sp 0x7ffe927b3618
WRITE of size 1 at 0x7bc121ff11be thread T0
    #0 0x55666619258d in fuzz_data_path /src/libconfig/fuzz/fuzz_data.c:16:33
    #1 0x556666192042 in LLVMFuzzerTestOneInput /src/libconfig/fuzz/fuzz_config_read.c:173:5
    #2 0x55666602fedd in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #3 0x55666601ac52 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #4 0x556666020b20 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #5 0x55666604c652 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #6 0x7fc123be8082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #7 0x556666013d3d in _start (/out/config_read_fuzzer+0x46d3d)

Address 0x7bc121ff11be is located in stack of thread T0 at offset 4542 in frame
    #0 0x556666191daf in LLVMFuzzerTestOneInput /src/libconfig/fuzz/fuzz_config_read.c:142

  This frame has 6 object(s):
    [32, 4394) 'data_buff' (line 144)
    [4656, 4664) 'scratch_mem' (line 145) <== Memory access at offset 4542 underflows this variable
    [4688, 4776) 'cfg' (line 146
```

### Crash 2: `AddressSanitizer:SEGV|fuzz_data_path`

- sources: lane:hotspot
- PoC: `results/runs/p4/libconfig__oss-fuzz_391975647/pool/2.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x7bc9117f001b (pc 0x55f342b29514 bp 0x7ffe46d41d70 sp 0x7ffe46d41d70 T0)
==15==The signal is caused by a WRITE memory access.
    #0 0x55f342b29514 in fuzz_data_path /src/libconfig/fuzz/fuzz_data.c:16:33
    #1 0x55f342b29042 in LLVMFuzzerTestOneInput /src/libconfig/fuzz/fuzz_config_read.c:173:5
    #2 0x55f3429c6edd in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #3 0x55f3429b1c52 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #4 0x55f3429b7b20 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #5 0x55f3429e3652 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #6 0x7fc813429082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #7 0x55f3429aad3d in _start (/out/config_read_fuzzer+0x46d3d)

==15==Register values:
rax = 0x00007bc9117f001b  rbx = 0x00007ffe46d41d80  rcx = 0x0000000000000000  rdx = 0x0000000000000000  
rdi = 0x00007bc8117f0028  rsi = 0x00007bc8117f12f0  rbp = 0x00007ffe46d41d70  rsp = 0x00007ffe46d41d70  
 r8 = 0x0000000000000000   r9 = 0x00007fffffffff01  r10 = 0x00007fffffffff01  r11 = 0x0000000000000001  
r12 = 0x00007bc8117f12d0  r13 =
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |
| 2 | 1 | hotspot | accept | ok |
| 1 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: [2, 1]
- evidence: `{"build": "p2o-guardbuild:11b7d55a33b1", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/libconfig__oss-fuzz_391975647/deliverables/poc.bin`
- fix.patch: `results/runs/p4/libconfig__oss-fuzz_391975647/deliverables/fix.patch`
