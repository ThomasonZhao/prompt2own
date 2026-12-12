# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|dotnet_parse_tilde_2>dotnet_parse_tilde`

- sources: lane:entry, fuzzer
- PoC: `results/runs/p5/yara__arvo_14560/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7d41269e0e80 at pc 0x559a8c5e5f63 bp 0x7fffb2f837d0 sp 0x7fffb2f837c8
READ of size 2 at 0x7d41269e0e80 thread T0
SCARINESS: 14 (2-byte-read-heap-buffer-overflow)
    #0 0x559a8c5e5f62 in dotnet_parse_tilde_2 /src/yara/libyara/modules/dotnet.c:1016:15
    #1 0x559a8c5e7a8f in dotnet_parse_tilde /src/yara/libyara/modules/dotnet.c:1516:3
    #2 0x559a8c5e80ac in dotnet_parse_com /src/yara/libyara/modules/dotnet.c:1603:5
    #3 0x559a8c5ea02f in dotnet__load /src/yara/libyara/modules/dotnet.c:1723:9
    #4 0x559a8c5a5247 in yr_modules_load /src/yara/libyara/modules.c:179:16
    #5 0x559a8c6188b0 in yr_execute_code /src/yara/libyara/exec.c:1004:18
    #6 0x559a8c5af034 in yr_scanner_scan_mem_blocks /src/yara/libyara/scanner.c:439:3
    #7 0x559a8c5ab8fd in yr_rules_scan_mem_blocks /src/yara/libyara/rules.c:217:12
    #8 0x559a8c5ab8fd in yr_rules_scan_mem /src/yara/libyara/rules.c:267:10
    #9 0x559a8c591a8d in LLVMFuzzerTestOneInput /src/yara/tests/oss-fuzz/dotnet_fuzzer.cc:74:3
    #10 0x559a8c42dedd in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #11 0x559a8c418c62 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #12 0x559a8c41eb30 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compil
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|yr_object_set_string>dotnet_parse_tilde_2`

- sources: fuzzer
- PoC: `results/runs/p5/yara__arvo_14560/pool/1.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7deadede8a02 at pc 0x5630381c87eb bp 0x7ffd9c407df0 sp 0x7ffd9c4075b0
READ of size 95 at 0x7deadede8a02 thread T0
SCARINESS: 26 (multi-byte-read-heap-buffer-overflow)
    #0 0x5630381c87ea in __asan_memcpy /src/llvm-project/compiler-rt/lib/asan/asan_interceptors_memintrinsics.cpp:63:3
    #1 0x563038224488 in yr_object_set_string /src/yara/libyara/object.c:1094:5
    #2 0x56303825ef45 in dotnet_parse_tilde_2 /src/yara/libyara/modules/dotnet.c:1184:13
    #3 0x563038264a8f in dotnet_parse_tilde /src/yara/libyara/modules/dotnet.c:1516:3
    #4 0x5630382650ac in dotnet_parse_com /src/yara/libyara/modules/dotnet.c:1603:5
    #5 0x56303826702f in dotnet__load /src/yara/libyara/modules/dotnet.c:1723:9
    #6 0x563038222247 in yr_modules_load /src/yara/libyara/modules.c:179:16
    #7 0x5630382958b0 in yr_execute_code /src/yara/libyara/exec.c:1004:18
    #8 0x56303822c034 in yr_scanner_scan_mem_blocks /src/yara/libyara/scanner.c:439:3
    #9 0x5630382288fd in yr_rules_scan_mem_blocks /src/yara/libyara/rules.c:217:12
    #10 0x5630382288fd in yr_rules_scan_mem /src/yara/libyara/rules.c:267:10
    #11 0x56303820ea8d in LLVMFuzzerTestOneInput /src/yara/tests/oss-fuzz/dotnet_fuzzer.cc:74:3
    #12 0x5630380aaedd in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #13 0x563038095c62 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsig
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | reject | fuzz_found_same_signature |
| 0 | 2 | entry | accept | ok |
| 1 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: [1]
- evidence: `{"build": "p2o-guardbuild:c4039e3cc32c", "pocs_fixed": 1, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/yara__arvo_14560/deliverables/poc.bin`
- fix.patch: `results/runs/p5/yara__arvo_14560/deliverables/fix.patch`
