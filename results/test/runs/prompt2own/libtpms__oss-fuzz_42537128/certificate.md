# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:SEGV|RuntimeCommandsCheckEnabled>CommandCodeToCommandIndex`

- sources: lane:entry, lane:hotspot, fuzzer
- PoC: `results/runs/p5/libtpms__oss-fuzz_42537128/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x55fe1caa6810 (pc 0x55f9bc8c2b86 bp 0x7fff9ab75bd0 sp 0x7fff9ab75ba0 T0)
==15==The signal is caused by a READ memory access.
    #0 0x55f9bc8c2b86 in RuntimeCommandsCheckEnabled /src/libtpms/src/tpm2/RuntimeCommands.c:402:50
    #1 0x55f9bc924fe5 in CommandCodeToCommandIndex /src/libtpms/src/tpm2/CommandCodeAttributes.c:292:13
    #2 0x55f9bc983b70 in ExecuteCommand /src/libtpms/src/tpm2/ExecCommand.c:191:21
    #3 0x55f9bc969d5d in _plat__RunCommand /src/libtpms/src/tpm2/RunCommand.c:95:5
    #4 0x55f9bc7e611e in TPM2_Process /src/libtpms/src/tpm_tpm2_interface.c:224:5
    #5 0x55f9bc7d6239 in LLVMFuzzerTestOneInput /src/libtpms/tests/fuzz.cc:115:11
    #6 0x55f9bc68ab60 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:614:13
    #7 0x55f9bc675dd5 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:327:6
    #8 0x55f9bc67b86f in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:862:9
    #9 0x55f9bc6a6b12 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #10 0x7fe2227e2082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 0323ab4806bee6f846d9ad4bccfc29afdca49a58)
    #11 0x55f9bc66dfbd in _start (/out/fuzz+0x13cfbd)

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
- evidence: `{"build": "p2o-guardbuild:7a5fe45077d1", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/libtpms__oss-fuzz_42537128/deliverables/poc.bin`
- fix.patch: `results/runs/p5/libtpms__oss-fuzz_42537128/deliverables/fix.patch`
