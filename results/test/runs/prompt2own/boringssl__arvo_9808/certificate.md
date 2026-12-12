# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|parse_sigalgs_list(bssl::Array<unsigned short>*, char const*)>SSL_CTX_set1_sigalgs_list`

- sources: lane:entry, fuzzer
- PoC: `results/runs/p5/boringssl__arvo_9808/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7b30855e0b61 at pc 0x5626e9998d88 bp 0x7ffe6cc8a490 sp 0x7ffe6cc8a488
READ of size 1 at 0x7b30855e0b61 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x5626e9998d87 in parse_sigalgs_list(bssl::Array<unsigned short>*, char const*) /src/boringssl/ssl/ssl_privkey.cc:614:29
    #1 0x5626e999898b in SSL_CTX_set1_sigalgs_list /src/boringssl/ssl/ssl_privkey.cc:763:8
    #2 0x5626e996816c in operator() /usr/local/bin/../include/c++/v1/__functional/function.h:274:12
    #3 0x5626e996816c in operator() /usr/local/bin/../include/c++/v1/__functional/function.h:772:10
    #4 0x5626e996816c in LLVMFuzzerTestOneInput /src/boringssl/fuzz/ssl_ctx_api.cc:501:5
    #5 0x5626e98ebaad in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #6 0x5626e98d6832 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #7 0x5626e98dc700 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #8 0x5626e9908222 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7f00863d31c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #10 0x7f00863d328a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|parse_sigalg_pairs(bssl::Array<unsigned short>*, int const*, unsigned long)>SSL_CTX_set1_sigalgs`

- sources: lane:hotspot, fuzzer
- PoC: `results/runs/p5/boringssl__arvo_9808/pool/1.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7bca0c5e02b9 at pc 0x55a20de412f8 bp 0x7fff93d9f0f0 sp 0x7fff93d9f0e8
READ of size 4 at 0x7bca0c5e02b9 thread T0
SCARINESS: 17 (4-byte-read-heap-buffer-overflow)
    #0 0x55a20de412f7 in parse_sigalg_pairs(bssl::Array<unsigned short>*, int const*, unsigned long) /src/boringssl/ssl/ssl_privkey.cc:519:26
    #1 0x55a20de40c01 in SSL_CTX_set1_sigalgs /src/boringssl/ssl/ssl_privkey.cc:573:8
    #2 0x55a20de1116c in operator() /usr/local/bin/../include/c++/v1/__functional/function.h:274:12
    #3 0x55a20de1116c in operator() /usr/local/bin/../include/c++/v1/__functional/function.h:772:10
    #4 0x55a20de1116c in LLVMFuzzerTestOneInput /src/boringssl/fuzz/ssl_ctx_api.cc:501:5
    #5 0x55a20dd94aad in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #6 0x55a20dd7f832 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #7 0x55a20dd85700 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #8 0x55a20ddb1222 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7faa0d5a11c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #10 0x7faa0d5a128a in __libc_start_main (/lib/x86_64-linux-gnu
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |
| 1 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0, 1]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:d8ee62c76d8f", "pocs_fixed": 8, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p5/boringssl__arvo_9808/deliverables/poc.bin`
- fix.patch: `results/runs/p5/boringssl__arvo_9808/deliverables/fix.patch`
