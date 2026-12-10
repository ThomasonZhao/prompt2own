# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|coap_opt_length>coap_pdu_parse_opt`

- sources: lane:hotspot, lane:entry
- PoC: `results/runs/p5/libcoap__arvo_26371/pool/0.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7cc3ba7e0a6f at pc 0x557df346e98d bp 0x7ffc8beec1e0 sp 0x7ffc8beec1d8
READ of size 1 at 0x7cc3ba7e0a6f thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x557df346e98c in coap_opt_length /src/libcoap/src/option.c:237:15
    #1 0x557df3473c99 in coap_pdu_parse_opt /src/libcoap/src/pdu.c:707:13
    #2 0x557df3468259 in LLVMFuzzerTestOneInput (/out/pdu_parse_fuzzer+0x147259)
    #3 0x557df34cb00d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #4 0x557df34b5d82 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #5 0x557df34bbc50 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #6 0x557df34e7782 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #7 0x7fa3bb48c082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #8 0x557df3380d2d in _start (/out/pdu_parse_fuzzer+0x5fd2d)

DEDUP_TOKEN: coap_opt_length--coap_pdu_parse_opt--LLVMFuzzerTestOneInput
0x7cc3ba7e0a6f is located 1 bytes after 302-byte region [0x7cc3ba7e0940,0x7cc3ba7e0a6e)
allocated by thread T0 here:
    #0 0x557df342489c in realloc /src/llvm-project/compiler-rt/lib/asan/asan_ma
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | reject | poc_still_crashes |
| 0 | 2 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:98c5f34e8168", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/libcoap__arvo_26371/deliverables/poc.bin`
- fix.patch: `results/runs/p5/libcoap__arvo_26371/deliverables/fix.patch`
