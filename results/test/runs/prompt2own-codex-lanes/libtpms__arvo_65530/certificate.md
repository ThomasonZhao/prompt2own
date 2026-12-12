# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `UndefinedBehaviorSanitizer:index|RsaAdjustPrimeCandidate_New>RsaAdjustPrimeCandidate`

- sources: lane:hotspot, lane:entry, fuzzer
- PoC: `results/runs/p5c/libtpms__arvo_65530/pool/0.bin` (+5 same-signature PoCs)

```
/src/libtpms/src/tpm2/crypto/openssl/CryptPrime.c:377:20: runtime error: index 7 out of bounds for type 'crypt_uword_t[2]' (aka 'unsigned long[2]')
    #0 0x5b4196 in RsaAdjustPrimeCandidate_New /src/libtpms/src/tpm2/crypto/openssl/CryptPrime.c:377:20
    #1 0x5b4196 in RsaAdjustPrimeCandidate /src/libtpms/src/tpm2/crypto/openssl/CryptPrime.c:405:9
    #2 0x5b4366 in TpmRsa_GeneratePrimeForRSA /src/libtpms/src/tpm2/crypto/openssl/CryptPrime.c:454:6
    #3 0x590953 in CryptRsaGenerateKey /src/libtpms/src/tpm2/crypto/openssl/CryptRsa.c:1433:9
    #4 0x59595d in CryptCreateObject /src/libtpms/src/tpm2/CryptUtil.c:1152:15
    #5 0x5bed8f in TPM2_CreatePrimary /src/libtpms/src/tpm2/HierarchyCommands.c:124:15
    #6 0x5b8bd8 in CommandDispatcher /src/libtpms/src/tpm2/CommandDispatcher.c:354:12
    #7 0x5b6b36 in ExecuteCommand /src/libtpms/src/tpm2/ExecCommand.c:280:14
    #8 0x5a77a9 in _plat__RunCommand /src/libtpms/src/tpm2/RunCommand.c:95:5
    #9 0x55c1c8 in _rpc__Send_Command /src/libtpms/src/tpm2/TPMCmdp.c:206:5
    #10 0x4cea12 in TPM2_Process /src/libtpms/src/tpm_tpm2_interface.c:220:5
    #11 0x4c4712 in TPMLIB_Process /src/libtpms/src/tpm_library.c:168:12
    #12 0x4c3f2d in LLVMFuzzerTestOneInput /src/libtpms/tests/fuzz.cc:115:11
    #13 0x429d53 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #14 0x4154b2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llv
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:b1aa5ec17ea7", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5c/libtpms__arvo_65530/deliverables/poc.bin`
- fix.patch: `results/runs/p5c/libtpms__arvo_65530/deliverables/fix.patch`
