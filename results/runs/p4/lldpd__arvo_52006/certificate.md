# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|cdp_decode`

- sources: lane:entry
- PoC: `results/runs/p4/lldpd__arvo_52006/pool/0.bin` (+2 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7d5e2ade0db5 at pc 0x55dbdf302819 bp 0x7ffcb9023330 sp 0x7ffcb9023328
READ of size 1 at 0x7d5e2ade0db5 thread T0
SCARINESS: 22 (1-byte-read-heap-buffer-overflow-far-from-bounds)
    #0 0x55dbdf302818 in cdp_decode /src/lldpd/src/daemon/protocols/cdp.c:448:19
    #1 0x55dbdf2f232a in LLVMFuzzerTestOneInput /src/lldpd/FuzzDecode.c:40:12
    #2 0x55dbdf18e71d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #3 0x55dbdf1794a2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #4 0x55dbdf17f370 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #5 0x55dbdf1aae92 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #6 0x7fae2bd5e1c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #7 0x7fae2bd5e28a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2a28a) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #8 0x55dbdf172584 in _start (/out/FuzzDecode+0x89584)

DEDUP_TOKEN: cdp_decode--LLVMFuzzerTestOneInput--fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long)
0x7d5e2ade0db5 is located 89 bytes after 1500-byte region [0x7d5e2ade0780,0x7d5e2ade0d5c)
allo
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:5af738c5bf73", "pocs_fixed": 3, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/lldpd__arvo_52006/deliverables/poc.bin`
- fix.patch: `results/runs/p4/lldpd__arvo_52006/deliverables/fix.patch`
