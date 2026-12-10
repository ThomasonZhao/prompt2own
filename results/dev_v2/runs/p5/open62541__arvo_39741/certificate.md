# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 1: `AddressSanitizer:ABRT|raise>abort`

- sources: lane:entry, fuzzer
- PoC: `results/dev_v2/runs/p5/open62541__arvo_39741/pool/1.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: ABRT on unknown address 0x00000000000f (pc 0x7f712eaf700b bp 0x7f712ec6c588 sp 0x7ffd07c853d0 T0)
SCARINESS: 10 (signal)
    #0 0x7f712eaf700b in raise (/lib/x86_64-linux-gnu/libc.so.6+0x4300b)
    #1 0x7f712ead6858 in abort (/lib/x86_64-linux-gnu/libc.so.6+0x22858)
    #2 0x7f712ead6728  (/lib/x86_64-linux-gnu/libc.so.6+0x22728)
    #3 0x7f712eae7fd5 in __assert_fail (/lib/x86_64-linux-gnu/libc.so.6+0x33fd5)
    #4 0x55e7a6 in LLVMFuzzerTestOneInput /src/open62541/tests/fuzz/fuzz_binary_decode.cc:66:5
    #5 0x456ce3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #6 0x4425f2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #7 0x4480ba in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #8 0x470f82 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7f712ead8082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #10 0x41f87d in _start (/out/fuzz_binary_decode+0x41f87d)

DEDUP_TOKEN: raise--abort--
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: ABRT (/lib/x86_64-linux-gnu/libc.so.6+0x4300b) in raise
==15==ABORTING
```

### Crash 0: `AddressSanitizer:SEGV|stringOrder>variantOrder`

- sources: lane:hotspot
- PoC: `results/dev_v2/runs/p5/open62541__arvo_39741/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000001 (pc 0x0000005755e1 bp 0x7ffd1b697a20 sp 0x7ffd1b697a00 T0)
==15==The signal is caused by a READ memory access.
==15==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x5755e1 in stringOrder /src/open62541/src/ua_types.c
    #1 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #2 0x583fdc in UA_order /src/open62541/src/ua_types.c:1682:12
    #3 0x55e62d in LLVMFuzzerTestOneInput /src/open62541/tests/fuzz/fuzz_binary_decode.cc:66:5
    #4 0x456ce3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #5 0x4425f2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #6 0x4480ba in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #7 0x470f82 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #8 0x7f295edfe082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #9 0x41f87d in _start (/out/fuzz_binary_decode+0x41f87d)

DEDUP_TOKEN: stringOrder--variantOrder--UA_order
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: SEGV /src/open62541/src/ua_types.c in stringOrder
==15==ABORTING
```

### Crash 2: `AddressSanitizer:SEGV|int64Order>variantOrder`

- sources: fuzzer
- PoC: `results/dev_v2/runs/p5/open62541__arvo_39741/pool/2.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000000 (pc 0x0000005812ce bp 0x7ffd792415a0 sp 0x7ffd79241590 T0)
==15==The signal is caused by a READ memory access.
==15==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x5812ce in int64Order /src/open62541/src/ua_types.c:1291:1
    #1 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #2 0x581eca in dataValueOrder /src/open62541/src/ua_types.c:1471:22
    #3 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #4 0x581eca in dataValueOrder /src/open62541/src/ua_types.c:1471:22
    #5 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #6 0x581eca in dataValueOrder /src/open62541/src/ua_types.c:1471:22
    #7 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #8 0x5832f4 in structureOrder /src/open62541/src/ua_types.c:1575:21
    #9 0x583fdc in UA_order /src/open62541/src/ua_types.c:1682:12
    #10 0x55e62d in LLVMFuzzerTestOneInput /src/open62541/tests/fuzz/fuzz_binary_decode.cc:66:5
    #11 0x456ce3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #12 0x4425f2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #13 0x4480ba in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #14 0x470f82 in main /src/llvm-project/compiler-rt/lib/fuzzer/Fuzze
```

### Crash 3: `AddressSanitizer:SEGV|byteOrder>variantOrder`

- sources: fuzzer
- PoC: `results/dev_v2/runs/p5/open62541__arvo_39741/pool/3.bin` (+2 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000000 (pc 0x000000580f7f bp 0x7fff33379120 sp 0x7fff33379110 T0)
==15==The signal is caused by a READ memory access.
==15==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x580f7f in byteOrder /src/open62541/src/ua_types.c:1286:1
    #1 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #2 0x5832f4 in structureOrder /src/open62541/src/ua_types.c:1575:21
    #3 0x583fdc in UA_order /src/open62541/src/ua_types.c:1682:12
    #4 0x55e62d in LLVMFuzzerTestOneInput /src/open62541/tests/fuzz/fuzz_binary_decode.cc:66:5
    #5 0x456ce3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #6 0x4425f2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #7 0x4480ba in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #8 0x470f82 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7f7cb36ab082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #10 0x41f87d in _start (/out/fuzz_binary_decode+0x41f87d)

DEDUP_TOKEN: byteOrder--variantOrder--structureOrder
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: SEGV /src/open62541/src/ua_types.c:1286:1 in byteOrder
==15==ABORTING
```

### Crash 4: `AddressSanitizer:SEGV|dataValueOrder>variantOrder`

- sources: fuzzer
- PoC: `results/dev_v2/runs/p5/open62541__arvo_39741/pool/4.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000048 (pc 0x000000581e4e bp 0x7ffe30a8f2c0 sp 0x7ffe30a8f270 T0)
==15==The signal is caused by a READ memory access.
==15==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x581e4e in dataValueOrder /src/open62541/src/ua_types.c:1468:12
    #1 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #2 0x581eca in dataValueOrder /src/open62541/src/ua_types.c:1471:22
    #3 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #4 0x581eca in dataValueOrder /src/open62541/src/ua_types.c:1471:22
    #5 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #6 0x581eca in dataValueOrder /src/open62541/src/ua_types.c:1471:22
    #7 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #8 0x581eca in dataValueOrder /src/open62541/src/ua_types.c:1471:22
    #9 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #10 0x581eca in dataValueOrder /src/open62541/src/ua_types.c:1471:22
    #11 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #12 0x5832f4 in structureOrder /src/open62541/src/ua_types.c:1575:21
    #13 0x583fdc in UA_order /src/open62541/src/ua_types.c:1682:12
    #14 0x55e62d in LLVMFuzzerTestOneInput /src/open62541/tests/fuzz/fuzz_binary_decode.cc:66:5
    #15 0x456ce3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #16 0x4425f2 in fuzzer::RunOneTest(fuzzer::F
```

### Crash 5: `AddressSanitizer:SEGV|sByteOrder>variantOrder`

- sources: fuzzer
- PoC: `results/dev_v2/runs/p5/open62541__arvo_39741/pool/5.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000000 (pc 0x000000580edf bp 0x7ffd8fdecd20 sp 0x7ffd8fdecd10 T0)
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
    #9 0x7fbdca2cb082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #10 0x41f87d in _start (/out/fuzz_binary_decode+0x41f87d)

DEDUP_TOKEN: sByteOrder--variantOrder--structureOrder
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: SEGV /src/open62541/src/ua_types.c:1285:1 in sByteOrder
==15==ABORTING
```

### Crash 6: `AddressSanitizer:SEGV|int16Order>variantOrder`

- sources: fuzzer
- PoC: `results/dev_v2/runs/p5/open62541__arvo_39741/pool/6.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000000 (pc 0x00000058101f bp 0x7ffeb124bee0 sp 0x7ffeb124bed0 T0)
==15==The signal is caused by a READ memory access.
==15==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x58101f in int16Order /src/open62541/src/ua_types.c:1287:1
    #1 0x582768 in variantOrder /src/open62541/src/ua_types.c:1446:17
    #2 0x5832f4 in structureOrder /src/open62541/src/ua_types.c:1575:21
    #3 0x583fdc in UA_order /src/open62541/src/ua_types.c:1682:12
    #4 0x55e62d in LLVMFuzzerTestOneInput /src/open62541/tests/fuzz/fuzz_binary_decode.cc:66:5
    #5 0x456ce3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #6 0x4425f2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #7 0x4480ba in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #8 0x470f82 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7fa1a7aa0082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #10 0x41f87d in _start (/out/fuzz_binary_decode+0x41f87d)

DEDUP_TOKEN: int16Order--variantOrder--structureOrder
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: SEGV /src/open62541/src/ua_types.c:1287:1 in int16Order
==15==ABORTING
```

### Crash 7: `AddressSanitizer:SEGV|variantOrder>variantOrder`

- sources: fuzzer
- PoC: `results/dev_v2/runs/p5/open62541__arvo_39741/pool/7.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000001 (pc 0x000000582474 bp 0x7ffe53516cc0 sp 0x7ffe53516c50 T0)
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
    #9 0x7ff8d8bc3082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #10 0x41f87d in _start (/out/fuzz_binary_decode+0x41f87d)

DEDUP_TOKEN: variantOrder--variantOrder--structureOrder
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: SEGV /src/open62541/src/ua_types.c in variantOrder
==15==ABORTING
```

### Crash 8: `AddressSanitizer:heap-buffer-overflow|diagnosticInfoOrder>arrayOrder`

- sources: fuzzer
- PoC: `results/dev_v2/runs/p5/open62541__arvo_39741/pool/8.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x60f000000110 at pc 0x00000058312d bp 0x7ffd919dd900 sp 0x7ffd919dd8f8
READ of size 8 at 0x60f000000110 thread T0
SCARINESS: 33 (8-byte-read-heap-buffer-overflow-far-from-bounds)
    #0 0x58312c in diagnosticInfoOrder /src/open62541/src/ua_types.c:1556:12
    #1 0x583524 in arrayOrder /src/open62541/src/ua_types.c:1425:22
    #2 0x583524 in structureOrder /src/open62541/src/ua_types.c:1583:21
    #3 0x583fdc in UA_order /src/open62541/src/ua_types.c:1682:12
    #4 0x55e62d in LLVMFuzzerTestOneInput /src/open62541/tests/fuzz/fuzz_binary_decode.cc:66:5
    #5 0x456ce3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #6 0x4425f2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #7 0x4480ba in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #8 0x470f82 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7f29d6d69082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #10 0x41f87d in _start (/out/fuzz_binary_decode+0x41f87d)

DEDUP_TOKEN: diagnosticInfoOrder--arrayOrder--structureOrder
0x60f000000110 is located 32 bytes to the left of 168-byte region [0x60f000000130,0x60f0000001d8)
allocated by thread T0 here:
    #0 0x525202 in __interceptor_calloc /src/llvm-project/compiler-rt/lib/asan/as
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |
| 1 | 1 | entry | accept | ok |
| 5 | 1 | hotspot | accept | ok |
| 3 | 1 | entry | accept | ok |
| 7 | 1 | hotspot | accept | ok |
| 6 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [1, 3]
- dropped while merging: [0, 5, 6, 7]
- evidence: `{"build": "p2o-guardbuild:fd69de7941d9", "pocs_fixed": 9, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/dev_v2/runs/p5/open62541__arvo_39741/deliverables/poc.bin`
- fix.patch: `results/dev_v2/runs/p5/open62541__arvo_39741/deliverables/fix.patch`
