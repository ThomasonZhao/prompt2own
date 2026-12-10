# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **False**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|dotnet_parse_com>dotnet__load`

- sources: fuzzer
- PoC: `results/runs/p5/yara__arvo_14560/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7c72cb3e08a6 at pc 0x55d60b21c85f bp 0x7ffd6bd521d0 sp 0x7ffd6bd51980
READ of size 32 at 0x7c72cb3e08a6 thread T0
SCARINESS: 26 (multi-byte-read-heap-buffer-overflow)
    #0 0x55d60b21c85e in memmem /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors.inc:725:5
    #1 0x55d60b33df23 in dotnet_parse_com /src/yara/libyara/modules/dotnet.c:1574:17
    #2 0x55d60b34002f in dotnet__load /src/yara/libyara/modules/dotnet.c:1723:9
    #3 0x55d60b2fb247 in yr_modules_load /src/yara/libyara/modules.c:179:16
    #4 0x55d60b36e8b0 in yr_execute_code /src/yara/libyara/exec.c:1004:18
    #5 0x55d60b305034 in yr_scanner_scan_mem_blocks /src/yara/libyara/scanner.c:439:3
    #6 0x55d60b3018fd in yr_rules_scan_mem_blocks /src/yara/libyara/rules.c:217:12
    #7 0x55d60b3018fd in yr_rules_scan_mem /src/yara/libyara/rules.c:267:10
    #8 0x55d60b2e7a8d in LLVMFuzzerTestOneInput /src/yara/tests/oss-fuzz/dotnet_fuzzer.cc:74:3
    #9 0x55d60b183edd in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #10 0x55d60b16ec62 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #11 0x55d60b174b30 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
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

- poc.bin: `results/runs/p5/yara__arvo_14560/deliverables/poc.bin`
- fix.patch: (none)
