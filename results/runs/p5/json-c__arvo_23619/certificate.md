# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **False**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:global-buffer-overflow|json_tokener_parse_ex`

- sources: fuzzer
- PoC: `results/runs/p5/json-c__arvo_23619/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: global-buffer-overflow on address 0x650ccf83 at pc 0x64f50ecc bp 0xffd68b48 sp 0xffd68714
READ of size 4 at 0x650ccf83 thread T0
SCARINESS: 17 (4-byte-read-global-buffer-overflow)
    #0 0x64f50ecb in strcmp /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors.inc:506:5
    #1 0x65033ea6 in json_tokener_parse_ex /src/json-c/json_tokener.c:651:14
    #2 0x65021832 in LLVMFuzzerTestOneInput /src/tokener_parse_ex_fuzzer.cc:8:22
    #3 0x64eb3797 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #4 0x64e9e892 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #5 0x64ea42b5 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned int)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #6 0x64ecfb07 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #7 0xf3817ed4 in __libc_start_main (/lib32/libc.so.6+0x1aed4) (BuildId: 6b70e7c571c0ee4df4a372d39b390829a4d5efdf)
    #8 0x64e97f54 in _start (/out/tokener_parse_ex_fuzzer+0x27f54)

DEDUP_TOKEN: strcmp--json_tokener_parse_ex--LLVMFuzzerTestOneInput
0x650ccf83 is located 0 bytes after global variable 'utf8_replacement_char' defined in '/src/json-c/json_tokener.c:119' (0x650ccf80) of size 3
SUMMARY: AddressSanitizer: global-buffer-overflow /src
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | reject | missing_artifact |
| 0 | 2 | entry | reject | missing_artifact |
| 0 | 3 | entry | reject | missing_artifact |

## Merged patch

- verdict: reject (no_certified_patch)
- crashes fixed by the merged patch: []
- dropped while merging: []
- evidence: `{}`

## Deliverables

- poc.bin: `results/runs/p5/json-c__arvo_23619/deliverables/poc.bin`
- fix.patch: (none)
