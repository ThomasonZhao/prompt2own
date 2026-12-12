# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|nxt_inet_addr>nxt_sockaddr_inet_parse`

- sources: lane:hotspot
- PoC: `results/runs/p5/unit__oss-fuzz_42536348/pool/0.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x51400000023f at pc 0x55ae70b00743 bp 0x7ffdc16d3010 sp 0x7ffdc16d3008
READ of size 1 at 0x51400000023f thread T0
    #0 0x55ae70b00742 in nxt_inet_addr /src/unit/src/nxt_sockaddr.c:780:9
    #1 0x55ae70b00742 in nxt_sockaddr_inet_parse /src/unit/src/nxt_sockaddr.c:738:18
    #2 0x55ae70b00742 in nxt_sockaddr_parse_optport /src/unit/src/nxt_sockaddr.c:560:14
    #3 0x55ae70aff82c in nxt_sockaddr_parse /src/unit/src/nxt_sockaddr.c:528:10
    #4 0x55ae70a6c8c9 in nxt_conf_vldt_listener /src/unit/src/nxt_conf_validation.c:1740:10
    #5 0x55ae70a6c6fb in nxt_conf_vldt_object_iterator /src/unit/src/nxt_conf_validation.c:3029:15
    #6 0x55ae70a6c15a in nxt_conf_vldt_object /src/unit/src/nxt_conf_validation.c:2889:23
    #7 0x55ae70a6b6be in nxt_conf_validate /src/unit/src/nxt_conf_validation.c:1448:11
    #8 0x55ae70a1eaeb in LLVMFuzzerTestOneInput /src/unit/fuzzing/nxt_json_fuzz.c:89:5
    #9 0x55ae708d56e0 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:614:13
    #10 0x55ae708c0955 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:327:6
    #11 0x55ae708c63ef in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:862:9
    #12 0x55ae708f1692 in main /src/llvm-project/compiler
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:b51f96a205d9", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/unit__oss-fuzz_42536348/deliverables/poc.bin`
- fix.patch: `results/runs/p5/unit__oss-fuzz_42536348/deliverables/fix.patch`
