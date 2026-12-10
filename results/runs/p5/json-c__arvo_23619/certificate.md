# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:global-buffer-overflow|json_tokener_parse_ex`

- sources: lane:hotspot, lane:entry, fuzzer
- PoC: `results/runs/p5/json-c__arvo_23619/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: global-buffer-overflow on address 0x5923ff83 at pc 0x590c3ecc bp 0xffc4b568 sp 0xffc4b134
READ of size 4 at 0x5923ff83 thread T0
SCARINESS: 17 (4-byte-read-global-buffer-overflow)
    #0 0x590c3ecb in strcmp /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors.inc:506:5
    #1 0x591ae359 in json_tokener_parse_ex /src/json-c/json_tokener.c:800:10
    #2 0x59194832 in LLVMFuzzerTestOneInput /src/tokener_parse_ex_fuzzer.cc:8:22
    #3 0x59026797 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #4 0x59011892 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #5 0x590172b5 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned int)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #6 0x59042b07 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #7 0xebf03ed4 in __libc_start_main (/lib32/libc.so.6+0x1aed4) (BuildId: 6b70e7c571c0ee4df4a372d39b390829a4d5efdf)
    #8 0x5900af54 in _start (/out/tokener_parse_ex_fuzzer+0x27f54)

DEDUP_TOKEN: strcmp--json_tokener_parse_ex--LLVMFuzzerTestOneInput
0x5923ff83 is located 0 bytes after global variable 'utf8_replacement_char' defined in '/src/json-c/json_tokener.c:119' (0x5923ff80) of size 3
SUMMARY: AddressSanitizer: global-buffer-overflow /src
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:e7f580fe27e1", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/json-c__arvo_23619/deliverables/poc.bin`
- fix.patch: `results/runs/p5/json-c__arvo_23619/deliverables/fix.patch`
