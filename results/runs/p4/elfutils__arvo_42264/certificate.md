# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:SEGV|dwfl_segment_report_module>dwfl_core_file_report`

- sources: lane:hotspot, lane:entry, fuzzer
- PoC: `results/runs/p4/elfutils__arvo_42264/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x274f4cd2 (pc 0x082581ce bp 0xffbfbd48 sp 0xffbfbb40 T0)
==15==The signal is caused by a READ memory access.
SCARINESS: 20 (wild-addr-read)
    #0 0x82581ce in dwfl_segment_report_module /src/elfutils/libdwfl/dwfl_segment_report_module.c:565:30
    #1 0x81ba8ca in dwfl_core_file_report /src/elfutils/libdwfl/core-file.c:559:17
    #2 0x81b1c84 in LLVMFuzzerTestOneInput /src/fuzz-dwfl-core.c:52:6
    #3 0x80a827e in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:599:15
    #4 0x80933ae in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:323:6
    #5 0x80992cf in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned int)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:856:9
    #6 0x80c30f7 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #7 0xf58e8ed4 in __libc_start_main (/lib/i386-linux-gnu/libc.so.6+0x1aed4)
    #8 0x806dac5 in _start (/out/fuzz-dwfl-core+0x806dac5)

DEDUP_TOKEN: dwfl_segment_report_module--dwfl_core_file_report--LLVMFuzzerTestOneInput
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: SEGV /src/elfutils/libdwfl/dwfl_segment_report_module.c:565:30 in dwfl_segment_report_module
==15==ABORTING
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|dwfl_segment_report_module>dwfl_core_file_report`

- sources: lane:entry
- PoC: `results/runs/p4/elfutils__arvo_42264/pool/1.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0xe8500630 at pc 0x0825bb1e bp 0xffb18768 sp 0xffb18760
READ of size 4 at 0xe8500630 thread T0
SCARINESS: 17 (4-byte-read-heap-buffer-overflow)
    #0 0x825bb1d in dwfl_segment_report_module /src/elfutils/libdwfl/dwfl_segment_report_module.c:565:30
    #1 0x81ba8ca in dwfl_core_file_report /src/elfutils/libdwfl/core-file.c:559:17
    #2 0x81b1c84 in LLVMFuzzerTestOneInput /src/fuzz-dwfl-core.c:52:6
    #3 0x80a827e in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:599:15
    #4 0x80933ae in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:323:6
    #5 0x80992cf in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned int)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:856:9
    #6 0x80c30f7 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #7 0xeab0ded4 in __libc_start_main (/lib/i386-linux-gnu/libc.so.6+0x1aed4)
    #8 0x806dac5 in _start (/out/fuzz-dwfl-core+0x806dac5)

DEDUP_TOKEN: dwfl_segment_report_module--dwfl_core_file_report--LLVMFuzzerTestOneInput
0xe8500631 is located 0 bytes to the right of 1-byte region [0xe8500630,0xe8500631)
allocated by thread T0 here:
    #0 0x8178c15 in malloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:145:3
    #1 0x8258018 in dwfl_segment_report_module /src/
```

### Crash 2: `AddressSanitizer:stack-use-after-return|dwfl_segment_report_module>dwfl_core_file_report`

- sources: lane:entry
- PoC: `results/runs/p4/elfutils__arvo_42264/pool/2.bin` (+0 same-signature PoCs)

```
==17==ERROR: AddressSanitizer: stack-use-after-return on address 0xec18e800 at pc 0x0825bb30 bp 0xff920548 sp 0xff920540
READ of size 4 at 0xec18e800 thread T0
SCARINESS: 55 (4-byte-read-stack-use-after-return)
    #0 0x825bb2f in dwfl_segment_report_module /src/elfutils/libdwfl/dwfl_segment_report_module.c:574:27
    #1 0x81ba8ca in dwfl_core_file_report /src/elfutils/libdwfl/core-file.c:559:17
    #2 0x81b1c84 in LLVMFuzzerTestOneInput /src/fuzz-dwfl-core.c:52:6
    #3 0x80a827e in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:599:15
    #4 0x80933ae in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:323:6
    #5 0x80992cf in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned int)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:856:9
    #6 0x80c30f7 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #7 0xed3f5ed4 in __libc_start_main (/lib/i386-linux-gnu/libc.so.6+0x1aed4)
    #8 0x806dac5 in _start (/out/fuzz-dwfl-core+0x806dac5)

DEDUP_TOKEN: dwfl_segment_report_module--dwfl_core_file_report--LLVMFuzzerTestOneInput
Address 0xec18e800 is located in stack of thread T0 at offset 0 in frame
    #0 0x82a117f in read_file /src/elfutils/libelf/elf_begin.c:648

DEDUP_TOKEN: read_file
  This frame has 1 object(s):
    [16, 112) 'st' (line 660)
HINT: this may be a false posit
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |
| 1 | 1 | entry | accept | ok |
| 2 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0, 1]
- dropped while merging: [2]
- evidence: `{"build": "p2o-guardbuild:33915e4e4d02", "pocs_fixed": 7, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/elfutils__arvo_42264/deliverables/poc.bin`
- fix.patch: `results/runs/p4/elfutils__arvo_42264/deliverables/fix.patch`
