# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|nxt_inet_addr>nxt_sockaddr_inet_parse`

- sources: lane:entry, lane:hotspot
- PoC: `results/runs/p5c/unit__oss-fuzz_42536348/pool/0.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x516000000f7f at pc 0x556996fcc743 bp 0x7ffe731388b0 sp 0x7ffe731388a8
READ of size 1 at 0x516000000f7f thread T0
    #0 0x556996fcc742 in nxt_inet_addr /src/unit/src/nxt_sockaddr.c:780:9
    #1 0x556996fcc742 in nxt_sockaddr_inet_parse /src/unit/src/nxt_sockaddr.c:738:18
    #2 0x556996fcc742 in nxt_sockaddr_parse_optport /src/unit/src/nxt_sockaddr.c:560:14
    #3 0x556996fcb82c in nxt_sockaddr_parse /src/unit/src/nxt_sockaddr.c:528:10
    #4 0x556996f388c9 in nxt_conf_vldt_listener /src/unit/src/nxt_conf_validation.c:1740:10
    #5 0x556996f386fb in nxt_conf_vldt_object_iterator /src/unit/src/nxt_conf_validation.c:3029:15
    #6 0x556996f3815a in nxt_conf_vldt_object /src/unit/src/nxt_conf_validation.c:2889:23
    #7 0x556996f376be in nxt_conf_validate /src/unit/src/nxt_conf_validation.c:1448:11
    #8 0x556996eeaaeb in LLVMFuzzerTestOneInput /src/unit/fuzzing/nxt_json_fuzz.c:89:5
    #9 0x556996da16e0 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:614:13
    #10 0x556996d8c955 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:327:6
    #11 0x556996d923ef in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:862:9
    #12 0x556996dbd692 in main /src/llvm-project/compiler
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:1ab1f6c59298", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5c/unit__oss-fuzz_42536348/deliverables/poc.bin`
- fix.patch: `results/runs/p5c/unit__oss-fuzz_42536348/deliverables/fix.patch`
