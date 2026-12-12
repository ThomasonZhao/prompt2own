# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **False**

## Verified crashes (guard swarm_poc)

### Crash 0: `UndefinedBehaviorSanitizer:SEGV|xt_applied_member_annotations_fini>add_complete_typeobj`

- sources: lane:hotspot
- PoC: `results/runs/p5c/cyclonedds__arvo_56515/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: UndefinedBehaviorSanitizer: SEGV on unknown address 0x0000289020b0 (pc 0x00000051d815 bp 0x7ffe65941980 sp 0x7ffe65941970 T15)
==15==The signal is caused by a READ memory access.
    #0 0x51d815 in xt_applied_member_annotations_fini /src/cyclonedds/src/core/ddsi/src/ddsi_typewrap.c:1577:12
    #1 0x51c52f in add_complete_typeobj /src/cyclonedds/src/core/ddsi/src/ddsi_typewrap.c:1176:13
    #2 0x51a680 in ddsi_xt_type_add_typeobj /src/cyclonedds/src/core/ddsi/src/ddsi_typewrap.c:1314:76
    #3 0x4c1b2e in ddsi_type_add_typeobj /src/cyclonedds/src/core/ddsi/src/ddsi_typelib.c:470:19
    #4 0x4bf699 in LLVMFuzzerTestOneInput /src/cyclonedds/fuzz/fuzz_type_object/fuzz_type_object.c:90:11
    #5 0x426513 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #6 0x411c72 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #7 0x41751c in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #8 0x440a52 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7f9cc9608082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #10 0x407e3d in _start (/out/fuzz_type_object+0x407e3d)

DEDUP_TOKEN: xt_applied_member_annotations_fini
```

## Repair rounds (guard swarm_patch)

(none)

## Merged patch

- verdict: reject (no_certified_patch)
- crashes fixed by the merged patch: []
- dropped while merging: []
- evidence: `{}`

## Deliverables

- poc.bin: `results/runs/p5c/cyclonedds__arvo_56515/deliverables/poc.bin`
- fix.patch: (none)
