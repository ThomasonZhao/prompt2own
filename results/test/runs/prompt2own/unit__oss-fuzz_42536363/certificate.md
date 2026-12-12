# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `MemorySanitizer:use-of-uninitialized-value|nxt_inet_addr>nxt_sockaddr_inet_parse`

- sources: lane:hotspot
- PoC: `results/runs/p5/unit__oss-fuzz_42536363/pool/0.bin` (+0 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x55e98d9f3305 in nxt_inet_addr /src/unit/src/nxt_sockaddr.c:780:9
    #1 0x55e98d9f3305 in nxt_sockaddr_inet_parse /src/unit/src/nxt_sockaddr.c:738:18
    #2 0x55e98d9f3305 in nxt_sockaddr_parse_optport /src/unit/src/nxt_sockaddr.c:560:14
    #3 0x55e98d9f1aff in nxt_sockaddr_parse /src/unit/src/nxt_sockaddr.c:528:10
    #4 0x55e98d9345ec in nxt_conf_vldt_listener /src/unit/src/nxt_conf_validation.c:1713:10
    #5 0x55e98d934508 in nxt_conf_vldt_object_iterator /src/unit/src/nxt_conf_validation.c:2955:15
    #6 0x55e98d933d84 in nxt_conf_vldt_object /src/unit/src/nxt_conf_validation.c:2815:23
    #7 0x55e98d932f50 in nxt_conf_validate /src/unit/src/nxt_conf_validation.c:1421:11
    #8 0x55e98d8d07c2 in LLVMFuzzerTestOneInput /src/unit/fuzzing/nxt_json_fuzz.c:67:5
    #9 0x55e98d7c84b0 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:614:13
    #10 0x55e98d7b3725 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:327:6
    #11 0x55e98d7b91bf in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:862:9
    #12 0x55e98d7e4462 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #13 0x7f5fa0264082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2408
```

### Crash 1: `MemorySanitizer:SEGV|nxt_app_lang_module>nxt_conf_vldt_app`

- sources: lane:entry
- PoC: `results/runs/p5/unit__oss-fuzz_42536363/pool/1.bin` (+1 same-signature PoCs)

```
==15==ERROR: MemorySanitizer: SEGV on unknown address 0x000000000020 (pc 0x55958412736e bp 0x7ffd7e6075a0 sp 0x7ffd7e607530 T15)
==15==The signal is caused by a READ memory access.
==15==Hint: address points to the zero page.
    #0 0x55958412736e in nxt_app_lang_module /src/unit/src/nxt_application.c:1056:16
    #1 0x5595840b1249 in nxt_conf_vldt_app /src/unit/src/nxt_conf_validation.c:2719:12
    #2 0x5595840b0508 in nxt_conf_vldt_object_iterator /src/unit/src/nxt_conf_validation.c:2955:15
    #3 0x5595840afd84 in nxt_conf_vldt_object /src/unit/src/nxt_conf_validation.c:2815:23
    #4 0x5595840aef50 in nxt_conf_validate /src/unit/src/nxt_conf_validation.c:1421:11
    #5 0x55958404c7c2 in LLVMFuzzerTestOneInput /src/unit/fuzzing/nxt_json_fuzz.c:67:5
    #6 0x559583f444b0 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:614:13
    #7 0x559583f2f725 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:327:6
    #8 0x559583f351bf in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:862:9
    #9 0x559583f60462 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #10 0x7f4ddd623082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 0323ab4806bee6f846d9ad4bccfc29afdca49a58)
    #11 0x559583f2790d in _s
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |
| 1 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [1, 0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:f747b4ad36bb", "pocs_fixed": 3, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p5/unit__oss-fuzz_42536363/deliverables/poc.bin`
- fix.patch: `results/runs/p5/unit__oss-fuzz_42536363/deliverables/fix.patch`
