# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|md_is_container_mark>md_analyze_line>md_process_doc`

- sources: lane:hotspot, lane:entry, fuzzer
- PoC: `results/runs/p4/md4c__arvo_31332/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7bd5ba1e0138 at pc 0x560eb406430e bp 0x7ffd5e789270 sp 0x7ffd5e789268
READ of size 1 at 0x7bd5ba1e0138 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x560eb406430d in md_is_container_mark /src/md4c/src/md4c.c:5688:9
    #1 0x560eb4058169 in md_analyze_line /src/md4c/src/md4c.c:5974:12
    #2 0x560eb4058169 in md_process_doc /src/md4c/src/md4c.c:6294:9
    #3 0x560eb4058169 in md_parse /src/md4c/src/md4c.c:6372:11
    #4 0x560eb405094f in md_html /src/md4c/src/md4c-html.c:571:12
    #5 0x560eb4050448 in LLVMFuzzerTestOneInput /src/md4c/build/../test/fuzzers/fuzz-mdhtml.c:24:5
    #6 0x560eb3eedddd in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #7 0x560eb3ed8b62 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #8 0x560eb3edea30 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #9 0x560eb3f0a552 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #10 0x7f95bb0e01c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #11 0x7f95bb0e028a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2a28a) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|md_is_inline_link_spec>md_resolve_links>md_analyze_inlines`

- sources: lane:hotspot, lane:entry, fuzzer
- PoC: `results/runs/p4/md4c__arvo_31332/pool/1.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7c19987e0134 at pc 0x55a39d0acdcd bp 0x7ffdd84bfe90 sp 0x7ffdd84bfe88
READ of size 1 at 0x7c19987e0134 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x55a39d0acdcc in md_is_inline_link_spec /src/md4c/src/md4c.c:2321:42
    #1 0x55a39d0acdcc in md_resolve_links /src/md4c/src/md4c.c:3543:27
    #2 0x55a39d0acdcc in md_analyze_inlines /src/md4c/src/md4c.c:4032:5
    #3 0x55a39d096802 in md_process_normal_block_contents /src/md4c/src/md4c.c:4609:5
    #4 0x55a39d08786e in md_process_leaf_block /src/md4c/src/md4c.c:4789:13
    #5 0x55a39d08786e in md_process_all_blocks /src/md4c/src/md4c.c:4871:13
    #6 0x55a39d08786e in md_process_doc /src/md4c/src/md4c.c:6304:5
    #7 0x55a39d08786e in md_parse /src/md4c/src/md4c.c:6372:11
    #8 0x55a39d07a94f in md_html /src/md4c/src/md4c-html.c:571:12
    #9 0x55a39d07a448 in LLVMFuzzerTestOneInput /src/md4c/build/../test/fuzzers/fuzz-mdhtml.c:24:5
    #10 0x55a39cf17ddd in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #11 0x55a39cf02b62 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #12 0x55a39cf08a30 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #13 0x55a39cf34552 in main /src
```

### Crash 2: `AddressSanitizer:heap-buffer-overflow|md_analyze_line>md_process_doc>md_parse`

- sources: lane:entry
- PoC: `results/runs/p4/md4c__arvo_31332/pool/2.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7bf6829e00c0 at pc 0x56013ebc5267 bp 0x7ffece59e810 sp 0x7ffece59e808
READ of size 1 at 0x7bf6829e00c0 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x56013ebc5266 in md_analyze_line /src/md4c/src/md4c.c:6104:23
    #1 0x56013ebc5266 in md_process_doc /src/md4c/src/md4c.c:6294:9
    #2 0x56013ebc5266 in md_parse /src/md4c/src/md4c.c:6372:11
    #3 0x56013ebb694f in md_html /src/md4c/src/md4c-html.c:571:12
    #4 0x56013ebb6448 in LLVMFuzzerTestOneInput /src/md4c/build/../test/fuzzers/fuzz-mdhtml.c:24:5
    #5 0x56013ea53ddd in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #6 0x56013ea3eb62 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #7 0x56013ea44a30 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #8 0x56013ea70552 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7fd68392c1c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #10 0x7fd68392c28a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2a28a) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #11 0x56013ea37c44 in _start (/out/fuzz-mdhtml+0x85c44)

DEDUP_TOKEN: md_an
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |
| 1 | 1 | hotspot | accept | ok |
| 2 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0, 1]
- dropped while merging: [2]
- evidence: `{"build": "p2o-guardbuild:4b76954f85d5", "pocs_fixed": 12, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/md4c__arvo_31332/deliverables/poc.bin`
- fix.patch: `results/runs/p4/md4c__arvo_31332/deliverables/fix.patch`
