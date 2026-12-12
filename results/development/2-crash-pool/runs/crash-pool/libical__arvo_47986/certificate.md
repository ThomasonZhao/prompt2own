# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:stack-buffer-overflow|simple_str_to_doublestr>icalvalue_new_from_string_with_error>icalvalue_new_from_string`

- sources: lane:hotspot, lane:entry
- PoC: `results/runs/p4/libical__arvo_47986/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: stack-buffer-overflow on address 0x7f140a810040 at pc 0x557da26f349b bp 0x7ffdf823d550 sp 0x7ffdf823d548
WRITE of size 1 at 0x7f140a810040 thread T0
SCARINESS: 46 (1-byte-write-stack-buffer-overflow)
    #0 0x557da26f349a in simple_str_to_doublestr /src/libical/src/libical/icalvalue.c
    #1 0x557da26ed590 in icalvalue_new_from_string_with_error /src/libical/src/libical/icalvalue.c:586:17
    #2 0x557da26ed590 in icalvalue_new_from_string /src/libical/src/libical/icalvalue.c:764:12
    #3 0x557da26af783 in icalparser_add_line /src/libical/src/libical/icalparser.c:1153:21
    #4 0x557da26ac01c in icalparser_parse /src/libical/src/libical/icalparser.c:638:18
    #5 0x557da26b32cb in icalparser_parse_string /src/libical/src/libical/icalparser.c:1355:9
    #6 0x557da268ade2 in LLVMFuzzerTestOneInput /src/libical_fuzzer.cc:38:32
    #7 0x557da268b5e9 in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:267:7
    #8 0x557da268b3e9 in LLVMFuzzerRunDriver /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c
    #9 0x557da268af8b in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:323:10
    #10 0x7f140ac471c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #11 0x7f140ac4728a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2a28a) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #12 0x557da25a2574 in _start (/out/libical_fuzzer+0x46574)

DEDUP_TOKEN: simple_str_to
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:e0ea3a69108f", "pocs_fixed": 6, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/libical__arvo_47986/deliverables/poc.bin`
- fix.patch: `results/runs/p4/libical__arvo_47986/deliverables/fix.patch`
