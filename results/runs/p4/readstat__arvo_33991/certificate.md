# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|readstat_convert>sav_process_row>sav_read_uncompressed_data`

- sources: lane:entry, fuzzer
- PoC: `results/runs/p4/readstat__arvo_33991/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x6120000007be at pc 0x00000057eb22 bp 0x7ffc92d6f3f0 sp 0x7ffc92d6f3e8
READ of size 1 at 0x6120000007be thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x57eb21 in readstat_convert /src/readstat/src/readstat_convert.c:10:24
    #1 0x5798c0 in sav_process_row /src/readstat/src/spss/readstat_sav_read.c:727:30
    #2 0x575d73 in sav_read_uncompressed_data /src/readstat/src/spss/readstat_sav_read.c:838:18
    #3 0x575d73 in sav_read_data /src/readstat/src/spss/readstat_sav_read.c:799:18
    #4 0x570002 in readstat_parse_sav /src/readstat/src/spss/readstat_sav_read.c:1681:18
    #5 0x56c6b9 in LLVMFuzzerTestOneInput /src/readstat/src/fuzz/fuzz_format_sav.c:17:5
    #6 0x43de03 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #7 0x429562 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #8 0x42ee0c in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #9 0x458342 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #10 0x7f620ee01082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #11 0x41f72d in _start (/out/fuzz_format_sav+0x41f72d)

DEDUP_
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|sav_process_row>sav_read_uncompressed_data>sav_read_data`

- sources: lane:entry, fuzzer, lane:hotspot
- PoC: `results/runs/p4/readstat__arvo_33991/pool/1.bin` (+4 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x6120000007bf at pc 0x000000579f9c bp 0x7fffb3229db0 sp 0x7fffb3229da8
WRITE of size 1 at 0x6120000007bf thread T0
SCARINESS: 31 (1-byte-write-heap-buffer-overflow)
    #0 0x579f9b in sav_process_row /src/readstat/src/spss/readstat_sav_read.c:712:61
    #1 0x575d73 in sav_read_uncompressed_data /src/readstat/src/spss/readstat_sav_read.c:838:18
    #2 0x575d73 in sav_read_data /src/readstat/src/spss/readstat_sav_read.c:799:18
    #3 0x570002 in readstat_parse_sav /src/readstat/src/spss/readstat_sav_read.c:1681:18
    #4 0x56c6b9 in LLVMFuzzerTestOneInput /src/readstat/src/fuzz/fuzz_format_sav.c:17:5
    #5 0x43de03 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #6 0x429562 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #7 0x42ee0c in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #8 0x458342 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7fb85ede6082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #10 0x41f72d in _start (/out/fuzz_format_sav+0x41f72d)

DEDUP_TOKEN: sav_process_row--sav_read_uncompressed_data--sav_read_data
0x6120000007
```

### Crash 2: `AddressSanitizer:heap-buffer-overflow|sav_process_row>sav_read_compressed_data>sav_read_data`

- sources: lane:hotspot
- PoC: `results/runs/p4/readstat__arvo_33991/pool/2.bin` (+0 same-signature PoCs)

```
==16==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x6120000007bf at pc 0x000000579f9c bp 0x7ffc5167b330 sp 0x7ffc5167b328
WRITE of size 1 at 0x6120000007bf thread T0
SCARINESS: 31 (1-byte-write-heap-buffer-overflow)
    #0 0x579f9b in sav_process_row /src/readstat/src/spss/readstat_sav_read.c:712:61
    #1 0x575891 in sav_read_compressed_data /src/readstat/src/spss/readstat_sav_read.c:896:26
    #2 0x575891 in sav_read_data /src/readstat/src/spss/readstat_sav_read.c:791:18
    #3 0x570002 in readstat_parse_sav /src/readstat/src/spss/readstat_sav_read.c:1681:18
    #4 0x56c6b9 in LLVMFuzzerTestOneInput /src/readstat/src/fuzz/fuzz_format_sav.c:17:5
    #5 0x43de03 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #6 0x429562 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #7 0x42ee0c in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #8 0x458342 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7fed37c1c082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #10 0x41f72d in _start (/out/fuzz_format_sav+0x41f72d)

DEDUP_TOKEN: sav_process_row--sav_read_compressed_data--sav_read_data
0x6120000007bf i
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 2 | 1 | hotspot | accept | ok |
| 0 | 1 | entry | accept | ok |
| 1 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: [2, 1]
- evidence: `{"build": "p2o-guardbuild:3b7ece5bb2d1", "pocs_fixed": 6, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/readstat__arvo_33991/deliverables/poc.bin`
- fix.patch: `results/runs/p4/readstat__arvo_33991/deliverables/fix.patch`
