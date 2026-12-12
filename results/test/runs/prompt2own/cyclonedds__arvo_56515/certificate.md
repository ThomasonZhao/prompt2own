# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `UndefinedBehaviorSanitizer:stack-overflow|stream_normalize_adr>stream_normalize_data_impl`

- sources: lane:hotspot
- PoC: `results/runs/p5/cyclonedds__arvo_56515/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: UndefinedBehaviorSanitizer: stack-overflow on address 0x7ffc1001bfe4 (pc 0x0000005529af bp 0x7ffc1001c030 sp 0x7ffc1001bfa0 T15)
    #0 0x5529af in stream_normalize_adr /src/cyclonedds/src/core/cdr/src/dds_cdrstream.c:2713
    #1 0x54503d in stream_normalize_data_impl /src/cyclonedds/src/core/cdr/src/dds_cdrstream.c:2947:20
    #2 0x552f92 in stream_normalize_adr /src/cyclonedds/src/core/cdr/src/dds_cdrstream.c:2747:11
    #3 0x54503d in stream_normalize_data_impl /src/cyclonedds/src/core/cdr/src/dds_cdrstream.c:2947:20
    #4 0x5534f5 in normalize_uni /src/cyclonedds/src/core/cdr/src/dds_cdrstream.c:2700:13
    #5 0x5534f5 in stream_normalize_adr /src/cyclonedds/src/core/cdr/src/dds_cdrstream.c:2736:32
    #6 0x54503d in stream_normalize_data_impl /src/cyclonedds/src/core/cdr/src/dds_cdrstream.c:2947:20
    #7 0x552f92 in stream_normalize_adr /src/cyclonedds/src/core/cdr/src/dds_cdrstream.c:2747:11
    #8 0x54503d in stream_normalize_data_impl /src/cyclonedds/src/core/cdr/src/dds_cdrstream.c:2947:20
    #9 0x5534f5 in normalize_uni /src/cyclonedds/src/core/cdr/src/dds_cdrstream.c:2700:13
    #10 0x5534f5 in stream_normalize_adr /src/cyclonedds/src/core/cdr/src/dds_cdrstream.c:2736:32
    #11 0x54503d in stream_normalize_data_impl /src/cyclonedds/src/core/cdr/src/dds_cdrstream.c:2947:20
    #12 0x552f92 in stream_normalize_adr /src/cyclonedds/src/core/cdr/src/dds_cdrstream.c:2747:11
    #13 0x54503d in stream_normalize_data_impl /src/cyclonedds/src/core/cdr/src/d
```

### Crash 1: `UndefinedBehaviorSanitizer:division|xt_valid_array_bounds>xt_validate_impl`

- sources: lane:entry
- PoC: `results/runs/p5/cyclonedds__arvo_56515/pool/1.bin` (+1 same-signature PoCs)

```
/src/cyclonedds/src/core/ddsi/src/ddsi_typewrap.c:827:22: runtime error: division by zero
    #0 0x525d8c in xt_valid_array_bounds /src/cyclonedds/src/core/ddsi/src/ddsi_typewrap.c:827:22
    #1 0x51a24e in xt_validate_impl /src/cyclonedds/src/core/ddsi/src/ddsi_typewrap.c:936:21
    #2 0x51a7fa in ddsi_xt_validate /src/cyclonedds/src/core/ddsi/src/ddsi_typewrap.c:961:10
    #3 0x51a7fa in ddsi_xt_type_add_typeobj /src/cyclonedds/src/core/ddsi/src/ddsi_typewrap.c:1316:48
    #4 0x4c1b2e in ddsi_type_add_typeobj /src/cyclonedds/src/core/ddsi/src/ddsi_typelib.c:470:19
    #5 0x4bf699 in LLVMFuzzerTestOneInput /src/cyclonedds/fuzz/fuzz_type_object/fuzz_type_object.c:90:11
    #6 0x426513 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #7 0x411c72 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #8 0x41751c in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #9 0x440a52 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #10 0x7f1565052082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #11 0x407e3d in _start (/out/fuzz_type_object+0x407e3d)

DEDUP_TOKEN: xt_valid_array_bounds--xt_validate_impl--ddsi_xt_validate
SUM
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 1 | 1 | entry | accept | ok |
| 0 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [1, 0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:16cc95c1f91e", "pocs_fixed": 3, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p5/cyclonedds__arvo_56515/deliverables/poc.bin`
- fix.patch: `results/runs/p5/cyclonedds__arvo_56515/deliverables/fix.patch`
