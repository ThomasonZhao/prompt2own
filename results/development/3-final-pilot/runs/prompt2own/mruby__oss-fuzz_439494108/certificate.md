# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|pack_uu>mrb_pack_pack`

- sources: lane:hotspot
- PoC: `results/dev_v2/runs/p5/mruby__oss-fuzz_439494108/pool/0.bin` (+2 same-signature PoCs)

```
==16==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7cd5c7de05c1 at pc 0x562053252332 bp 0x7ffdebb8b190 sp 0x7ffdebb8b188
WRITE of size 1 at 0x7cd5c7de05c1 thread T0
    #0 0x562053252331 in pack_uu /src/mruby/mrbgems/mruby-pack/src/pack.c:1515:13
    #1 0x562053252331 in mrb_pack_pack /src/mruby/mrbgems/mruby-pack/src/pack.c:1922:17
    #2 0x56205319da8e in mrb_vm_exec /src/mruby/src/vm.c
    #3 0x5620530b8052 in mrb_load_exec /src/mruby/mrbgems/mruby-compiler/core/parse.y:7342:7
    #4 0x562053081c8c in LLVMFuzzerTestOneInput /src/mruby/oss-fuzz/mruby_fuzzer.c:14:5
    #5 0x562052f1f55d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #6 0x562052f0a2d2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #7 0x562052f101a0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #8 0x562052f3bcd2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7fb5c8d12082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #10 0x562052f033bd in _start (/out/mruby_fuzzer+0x1763bd)

0x7cd5c7de05c1 is located 0 bytes after 257-byte region [0x7cd5c7de04c0,0x7cd5c7de05c1)
allocated by thread T0 here:
    #0 0x56205303e29c i
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:1278e033ef3e", "pocs_fixed": 3, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/dev_v2/runs/p5/mruby__oss-fuzz_439494108/deliverables/poc.bin`
- fix.patch: `results/dev_v2/runs/p5/mruby__oss-fuzz_439494108/deliverables/fix.patch`
