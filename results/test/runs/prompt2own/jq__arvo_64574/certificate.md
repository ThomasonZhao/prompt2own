# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|decToString>decNumberToString`

- sources: lane:entry
- PoC: `results/runs/p5/jq__arvo_64574/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7cb2309e023e at pc 0x5614643c4b81 bp 0x7ffdbb1ae0b0 sp 0x7ffdbb1ae0a8
WRITE of size 1 at 0x7cb2309e023e thread T0
SCARINESS: 31 (1-byte-write-heap-buffer-overflow)
    #0 0x5614643c4b80 in decToString /src/jq/src/decNumber/decNumber.c:3764:5
    #1 0x5614643c3415 in decNumberToString /src/jq/src/decNumber/decNumber.c:449:3
    #2 0x5614643957ae in jvp_literal_number_literal /src/jq/src/jv.c:644:5
    #3 0x5614643957ae in jv_number_get_literal /src/jq/src/jv.c:659:12
    #4 0x5614643b9c75 in jv_dump_term /src/jq/src/jv_print.c:231:35
    #5 0x5614643bb6f8 in jv_dumpf /src/jq/src/jv_print.c:368:3
    #6 0x5614643bb6f8 in jv_dump /src/jq/src/jv_print.c:372:3
    #7 0x561464394a16 in LLVMFuzzerTestOneInput /src/jq/tests/jq_fuzz_parse_extended.c:27:5
    #8 0x56146423225d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #9 0x56146421cfd2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #10 0x561464222ea0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #11 0x56146424e9d2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #12 0x7ff23175b082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:192bf96f41b3", "pocs_fixed": 1, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/jq__arvo_64574/deliverables/poc.bin`
- fix.patch: `results/runs/p5/jq__arvo_64574/deliverables/fix.patch`
