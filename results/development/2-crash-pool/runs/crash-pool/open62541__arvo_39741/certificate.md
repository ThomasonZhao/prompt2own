# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:SEGV|stringOrder>variantOrder>structureOrder`

- sources: lane:entry
- PoC: `results/runs/p4/open62541__arvo_39741/pool/0.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000000 (pc 0x0000005755e1 bp 0x7fffa02b8da0 sp 0x7fffa02b8d80 T0)
==15==The signal is caused by a READ memory access.
==15==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x5755e1 in stringOrder /src/open62541/src/ua_types.c
    #1 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #2 0x5832f4 in structureOrder /src/open62541/src/ua_types.c:1575:21
    #3 0x583fdc in UA_order /src/open62541/src/ua_types.c:1682:12
    #4 0x55e62d in LLVMFuzzerTestOneInput /src/open62541/tests/fuzz/fuzz_binary_decode.cc:66:5
    #5 0x456ce3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #6 0x4425f2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #7 0x4480ba in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #8 0x470f82 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7f1d90535082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #10 0x41f87d in _start (/out/fuzz_binary_decode+0x41f87d)

DEDUP_TOKEN: stringOrder--variantOrder--structureOrder
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: SEGV /src/open62541/src/ua_types.c in stringOrder
==15==ABORTING
```

### Crash 1: `AddressSanitizer:SEGV|variantOrder>variantOrder>structureOrder`

- sources: lane:entry
- PoC: `results/runs/p4/open62541__arvo_39741/pool/1.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000000 (pc 0x000000582474 bp 0x7ffc0c4afd20 sp 0x7ffc0c4afcb0 T0)
==15==The signal is caused by a READ memory access.
==15==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x582474 in variantOrder /src/open62541/src/ua_types.c
    #1 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #2 0x5832f4 in structureOrder /src/open62541/src/ua_types.c:1575:21
    #3 0x583fdc in UA_order /src/open62541/src/ua_types.c:1682:12
    #4 0x55e62d in LLVMFuzzerTestOneInput /src/open62541/tests/fuzz/fuzz_binary_decode.cc:66:5
    #5 0x456ce3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #6 0x4425f2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #7 0x4480ba in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #8 0x470f82 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7f3489c83082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #10 0x41f87d in _start (/out/fuzz_binary_decode+0x41f87d)

DEDUP_TOKEN: variantOrder--variantOrder--structureOrder
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: SEGV /src/open62541/src/ua_types.c in variantOrder
==15==ABORTING
```

### Crash 2: `AddressSanitizer:SEGV|diagnosticInfoOrder>variantOrder>structureOrder`

- sources: lane:hotspot
- PoC: `results/runs/p4/open62541__arvo_39741/pool/2.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000000 (pc 0x000000582b11 bp 0x7ffed1abe220 sp 0x7ffed1abe1f0 T0)
==15==The signal is caused by a READ memory access.
==15==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x582b11 in diagnosticInfoOrder /src/open62541/src/ua_types.c:1515:12
    #1 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #2 0x5832f4 in structureOrder /src/open62541/src/ua_types.c:1575:21
    #3 0x583fdc in UA_order /src/open62541/src/ua_types.c:1682:12
    #4 0x55e62d in LLVMFuzzerTestOneInput /src/open62541/tests/fuzz/fuzz_binary_decode.cc:66:5
    #5 0x456ce3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #6 0x4425f2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #7 0x4480ba in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #8 0x470f82 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7f46d8147082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #10 0x41f87d in _start (/out/fuzz_binary_decode+0x41f87d)

DEDUP_TOKEN: diagnosticInfoOrder--variantOrder--structureOrder
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: SEGV /src/open62541/src/ua_types.c:1515:12 in diagnosticInfoOrder
==15==ABORTING
```

### Crash 3: `AddressSanitizer:SEGV|sByteOrder>variantOrder>UA_order`

- sources: lane:hotspot
- PoC: `results/runs/p4/open62541__arvo_39741/pool/3.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000000 (pc 0x000000580edf bp 0x7ffdb32d0b40 sp 0x7ffdb32d0b30 T0)
==15==The signal is caused by a READ memory access.
==15==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x580edf in sByteOrder /src/open62541/src/ua_types.c:1285:1
    #1 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #2 0x583fdc in UA_order /src/open62541/src/ua_types.c:1682:12
    #3 0x55e62d in LLVMFuzzerTestOneInput /src/open62541/tests/fuzz/fuzz_binary_decode.cc:66:5
    #4 0x456ce3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #5 0x4425f2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #6 0x4480ba in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #7 0x470f82 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #8 0x7f71f8d2d082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #9 0x41f87d in _start (/out/fuzz_binary_decode+0x41f87d)

DEDUP_TOKEN: sByteOrder--variantOrder--UA_order
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: SEGV /src/open62541/src/ua_types.c:1285:1 in sByteOrder
==15==ABORTING
```

### Crash 4: `AddressSanitizer:SEGV|extensionObjectOrder>variantOrder>structureOrder`

- sources: lane:hotspot
- PoC: `results/runs/p4/open62541__arvo_39741/pool/4.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000000 (pc 0x000000581a7e bp 0x7ffd40477ca0 sp 0x7ffd40477c80 T0)
==15==The signal is caused by a READ memory access.
==15==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x581a7e in extensionObjectOrder /src/open62541/src/ua_types.c:1375:43
    #1 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #2 0x5832f4 in structureOrder /src/open62541/src/ua_types.c:1575:21
    #3 0x583fdc in UA_order /src/open62541/src/ua_types.c:1682:12
    #4 0x55e62d in LLVMFuzzerTestOneInput /src/open62541/tests/fuzz/fuzz_binary_decode.cc:66:5
    #5 0x456ce3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #6 0x4425f2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #7 0x4480ba in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #8 0x470f82 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7ff33244f082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #10 0x41f87d in _start (/out/fuzz_binary_decode+0x41f87d)

DEDUP_TOKEN: extensionObjectOrder--variantOrder--structureOrder
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: SEGV /src/open62541/src/ua_types.c:1375:43 in extensionObjectOrder
==15==ABORTING
```

### Crash 5: `AddressSanitizer:ABRT|raise>abort>__assert_fail`

- sources: fuzzer
- PoC: `results/runs/p4/open62541__arvo_39741/pool/5.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: ABRT on unknown address 0x00000000000f (pc 0x7f50997d800b bp 0x7f509994d588 sp 0x7ffd482f89d0 T0)
SCARINESS: 10 (signal)
    #0 0x7f50997d800b in raise (/lib/x86_64-linux-gnu/libc.so.6+0x4300b)
    #1 0x7f50997b7858 in abort (/lib/x86_64-linux-gnu/libc.so.6+0x22858)
    #2 0x7f50997b7728  (/lib/x86_64-linux-gnu/libc.so.6+0x22728)
    #3 0x7f50997c8fd5 in __assert_fail (/lib/x86_64-linux-gnu/libc.so.6+0x33fd5)
    #4 0x55e7a6 in LLVMFuzzerTestOneInput /src/open62541/tests/fuzz/fuzz_binary_decode.cc:66:5
    #5 0x456ce3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #6 0x4425f2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #7 0x4480ba in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #8 0x470f82 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7f50997b9082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #10 0x41f87d in _start (/out/fuzz_binary_decode+0x41f87d)

DEDUP_TOKEN: raise--abort--
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: ABRT (/lib/x86_64-linux-gnu/libc.so.6+0x4300b) in raise
==15==ABORTING
```

### Crash 6: `AddressSanitizer:heap-buffer-overflow|UA_ExpandedNodeId_order>expandedNodeIdOrder>structureOrder`

- sources: fuzzer
- PoC: `results/runs/p4/open62541__arvo_39741/pool/6.bin` (+0 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x60c0000000e0 at pc 0x000000581749 bp 0x7fff9582d0d0 sp 0x7fff9582d0c8
READ of size 4 at 0x60c0000000e0 thread T0
SCARINESS: 27 (4-byte-read-heap-buffer-overflow-far-from-bounds)
    #0 0x581748 in UA_ExpandedNodeId_order /src/open62541/src/ua_types.c:417:12
    #1 0x581748 in expandedNodeIdOrder /src/open62541/src/ua_types.c:1352:12
    #2 0x5832f4 in structureOrder /src/open62541/src/ua_types.c:1575:21
    #3 0x583524 in arrayOrder /src/open62541/src/ua_types.c:1425:22
    #4 0x583524 in structureOrder /src/open62541/src/ua_types.c:1583:21
    #5 0x583fdc in UA_order /src/open62541/src/ua_types.c:1682:12
    #6 0x55e62d in LLVMFuzzerTestOneInput /src/open62541/tests/fuzz/fuzz_binary_decode.cc:66:5
    #7 0x456ce3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #8 0x4425f2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #9 0x4480ba in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #10 0x470f82 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #11 0x7f89bc735082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #12 0x41f87d in _start (/out/fuzz_binary_decode+0x41f87d)

DEDUP_TOKEN: UA_ExpandedNodeId_order--expandedNodeIdOrder--structureOrder
0x60c0000000e0 is located 32 bytes to the
```

### Crash 7: `AddressSanitizer:SEGV|sByteOrder>variantOrder>structureOrder`

- sources: fuzzer
- PoC: `results/runs/p4/open62541__arvo_39741/pool/7.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000000 (pc 0x000000580edf bp 0x7ffed24d85a0 sp 0x7ffed24d8590 T0)
==15==The signal is caused by a READ memory access.
==15==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x580edf in sByteOrder /src/open62541/src/ua_types.c:1285:1
    #1 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #2 0x5832f4 in structureOrder /src/open62541/src/ua_types.c:1575:21
    #3 0x583fdc in UA_order /src/open62541/src/ua_types.c:1682:12
    #4 0x55e62d in LLVMFuzzerTestOneInput /src/open62541/tests/fuzz/fuzz_binary_decode.cc:66:5
    #5 0x456ce3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #6 0x4425f2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #7 0x4480ba in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #8 0x470f82 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7fa6a29a2082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #10 0x41f87d in _start (/out/fuzz_binary_decode+0x41f87d)

DEDUP_TOKEN: sByteOrder--variantOrder--structureOrder
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: SEGV /src/open62541/src/ua_types.c:1285:1 in sByteOrder
==15==ABORTING
```

### Crash 8: `AddressSanitizer:SEGV|variantOrder>variantOrder>dataValueOrder`

- sources: fuzzer
- PoC: `results/runs/p4/open62541__arvo_39741/pool/8.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000001 (pc 0x000000582474 bp 0x7ffcd96afce0 sp 0x7ffcd96afc70 T0)
==15==The signal is caused by a READ memory access.
==15==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x582474 in variantOrder /src/open62541/src/ua_types.c
    #1 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #2 0x581eca in dataValueOrder /src/open62541/src/ua_types.c:1471:22
    #3 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #4 0x581eca in dataValueOrder /src/open62541/src/ua_types.c:1471:22
    #5 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #6 0x5832f4 in structureOrder /src/open62541/src/ua_types.c:1575:21
    #7 0x583fdc in UA_order /src/open62541/src/ua_types.c:1682:12
    #8 0x55e62d in LLVMFuzzerTestOneInput /src/open62541/tests/fuzz/fuzz_binary_decode.cc:66:5
    #9 0x456ce3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #10 0x4425f2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #11 0x4480ba in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #12 0x470f82 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #13 0x7f353c0ad082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #14 0x41f87d in _start (/out/fuzz_binary_de
```

### Crash 9: `AddressSanitizer:SEGV|uInt32Order>variantOrder>dataValueOrder`

- sources: fuzzer
- PoC: `results/runs/p4/open62541__arvo_39741/pool/9.bin` (+0 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000000 (pc 0x00000058121f bp 0x7ffe9b834360 sp 0x7ffe9b834350 T0)
==14==The signal is caused by a READ memory access.
==14==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x58121f in uInt32Order /src/open62541/src/ua_types.c:1290:1
    #1 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #2 0x581eca in dataValueOrder /src/open62541/src/ua_types.c:1471:22
    #3 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #4 0x581eca in dataValueOrder /src/open62541/src/ua_types.c:1471:22
    #5 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #6 0x581eca in dataValueOrder /src/open62541/src/ua_types.c:1471:22
    #7 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #8 0x581eca in dataValueOrder /src/open62541/src/ua_types.c:1471:22
    #9 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #10 0x5832f4 in structureOrder /src/open62541/src/ua_types.c:1575:21
    #11 0x583fdc in UA_order /src/open62541/src/ua_types.c:1682:12
    #12 0x55e62d in LLVMFuzzerTestOneInput /src/open62541/tests/fuzz/fuzz_binary_decode.cc:66:5
    #13 0x456ce3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #14 0x4425f2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #15 0x4480ba in fuzzer::FuzzerDriver(int*, c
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
- evidence: `{"build": "p2o-guardbuild:c2e3e65c1f6a", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/open62541__arvo_39741/deliverables/poc.bin`
- fix.patch: `results/runs/p4/open62541__arvo_39741/deliverables/fix.patch`
