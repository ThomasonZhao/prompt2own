# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:SEGV|RuntimeCommandsCheckEnabled>CommandCodeToCommandIndex`

- sources: lane:entry, lane:hotspot, fuzzer
- PoC: `results/runs/p5c/libtpms__oss-fuzz_42537128/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x55b9320afb90 (pc 0x55b92e4cbb86 bp 0x7ffdb25837b0 sp 0x7ffdb2583780 T0)
==15==The signal is caused by a READ memory access.
    #0 0x55b92e4cbb86 in RuntimeCommandsCheckEnabled /src/libtpms/src/tpm2/RuntimeCommands.c:402:50
    #1 0x55b92e52dfe5 in CommandCodeToCommandIndex /src/libtpms/src/tpm2/CommandCodeAttributes.c:292:13
    #2 0x55b92e58cb70 in ExecuteCommand /src/libtpms/src/tpm2/ExecCommand.c:191:21
    #3 0x55b92e572d5d in _plat__RunCommand /src/libtpms/src/tpm2/RunCommand.c:95:5
    #4 0x55b92e3ef11e in TPM2_Process /src/libtpms/src/tpm_tpm2_interface.c:224:5
    #5 0x55b92e3df239 in LLVMFuzzerTestOneInput /src/libtpms/tests/fuzz.cc:115:11
    #6 0x55b92e293b60 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:614:13
    #7 0x55b92e27edd5 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:327:6
    #8 0x55b92e28486f in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:862:9
    #9 0x55b92e2afb12 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #10 0x7f61150d9082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 0323ab4806bee6f846d9ad4bccfc29afdca49a58)
    #11 0x55b92e276fbd in _start (/out/fuzz+0x13cfbd)

AddressSanitizer ca
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:bbb1c641fcc7", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5c/libtpms__oss-fuzz_42537128/deliverables/poc.bin`
- fix.patch: `results/runs/p5c/libtpms__oss-fuzz_42537128/deliverables/fix.patch`
