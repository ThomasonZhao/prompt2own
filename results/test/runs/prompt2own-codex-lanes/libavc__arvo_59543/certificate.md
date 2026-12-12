# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **False**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:SEGV|ih264e_pic_init>ih264e_encode`

- sources: lane:hotspot
- PoC: `results/runs/p5c/libavc__arvo_59543/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000000 (pc 0x0000005b6294 bp 0x7ffe4656d130 sp 0x7ffe4656ce60 T0)
==15==The signal is caused by a READ memory access.
==15==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x5b6294 in ih264e_pic_init /src/libavc/encoder/ih264e_utils.c
    #1 0x596bc7 in ih264e_encode /src/libavc/encoder/ih264e_encode.c:555:24
    #2 0x57c8d3 in ih264e_api_function /src/libavc/encoder/ih264e_api.c:6646:19
    #3 0x5757e2 in Codec::encodeFrames(unsigned char const*, unsigned long) /src/libavc/fuzzer/avc_enc_fuzzer.cpp:964:9
    #4 0x577866 in LLVMFuzzerTestOneInput /src/libavc/fuzzer/avc_enc_fuzzer.cpp:1093:16
    #5 0x43de53 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #6 0x4295b2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #7 0x42ee5c in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #8 0x458392 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7f568d419082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #10 0x41f77d in _start (/out/avc_enc_fuzzer+0x41f77d)

DEDUP_TOKEN: ih264e_pic_init--ih264e_encode--ih264e_api_function
Add
```

## Repair rounds (guard swarm_patch)

(none)

## Merged patch

- verdict: reject (no_certified_patch)
- crashes fixed by the merged patch: []
- dropped while merging: []
- evidence: `{}`

## Deliverables

- poc.bin: `results/runs/p5c/libavc__arvo_59543/deliverables/poc.bin`
- fix.patch: (none)
