# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|dprint>get_hdr_field`

- sources: lane:hotspot, fuzzer, lane:entry
- PoC: `results/runs/p5/opensips__arvo_39802/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x6040000000f2 at pc 0x0000004cf7fd bp 0x7fffdac32ce0 sp 0x7fffdac32468
READ of size 19 at 0x6040000000f2 thread T0
SCARINESS: 26 (multi-byte-read-heap-buffer-overflow)
    #0 0x4cf7fc in printf_common(void*, char const*, __va_list_tag*) /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors_format.inc:553:9
    #1 0x56c0ae in dprint /src/opensips/dprint.c:92:2
    #2 0x56ed73 in get_hdr_field /src/opensips/parser/msg_parser.c:250:6
    #3 0x571294 in parse_headers /src/opensips/parser/msg_parser.c:330:8
    #4 0x576fc3 in parse_msg /src/opensips/parser/msg_parser.c:773:6
    #5 0x56a1e4 in LLVMFuzzerTestOneInput /src/opensips/parser/fuzz_msg_parser.c:38:3
    #6 0x43e103 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #7 0x429862 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #8 0x42f10c in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #9 0x458642 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #10 0x7f1a2e45a082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #11 0x41fa2d in _start (/out/fuzz_msg_parser+0x
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|parse_hname2>get_hdr_field`

- sources: fuzzer
- PoC: `results/runs/p5/opensips__arvo_39802/pool/1.bin` (+5 same-signature PoCs)

```
==16==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x603000000119 at pc 0x000000596ad7 bp 0x7fff1316cde0 sp 0x7fff1316cdd8
READ of size 1 at 0x603000000119 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x596ad6 in parse_hname2 /src/opensips/parser/parse_hname2.c:283:9
    #1 0x56d8ed in get_hdr_field /src/opensips/parser/msg_parser.c:88:6
    #2 0x571294 in parse_headers /src/opensips/parser/msg_parser.c:330:8
    #3 0x576fc3 in parse_msg /src/opensips/parser/msg_parser.c:773:6
    #4 0x56a1e4 in LLVMFuzzerTestOneInput /src/opensips/parser/fuzz_msg_parser.c:38:3
    #5 0x43e103 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #6 0x429862 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #7 0x42f10c in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #8 0x458642 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7f93e476e082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #10 0x41fa2d in _start (/out/fuzz_msg_parser+0x41fa2d)

DEDUP_TOKEN: parse_hname2--get_hdr_field--parse_headers
0x603000000119 is located 0 bytes to the right of 25-byte region [0x603000000100,0x603000000119)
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
- evidence: `{"build": "p2o-guardbuild:9917c9899898", "pocs_fixed": 12, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p5/opensips__arvo_39802/deliverables/poc.bin`
- fix.patch: `results/runs/p5/opensips__arvo_39802/deliverables/fix.patch`
