# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **False**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:stack-buffer-overflow|piv_validate_general_authentication>piv_compute_signature`

- sources: lane:hotspot
- PoC: `results/runs/p5c/opensc__arvo_25943/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: stack-buffer-overflow on address 0x7f48b00795a0 at pc 0x560134c6735e bp 0x7ffc136c48f0 sp 0x7ffc136c40b0
WRITE of size 133 at 0x7f48b00795a0 thread T0
SCARINESS: 60 (multi-byte-write-stack-buffer-overflow)
    #0 0x560134c6735d in __asan_memcpy /src/llvm-project/compiler-rt/lib/asan/asan_interceptors_memintrinsics.cpp:63:3
    #1 0x560134e9d3c5 in piv_validate_general_authentication /src/opensc/src/libopensc/card-piv.c:2374:5
    #2 0x560134e874ee in piv_compute_signature /src/opensc/src/libopensc/card-piv.c:2421:7
    #3 0x5601350b6cd6 in sc_compute_signature /src/opensc/src/libopensc/sec.c:62:6
    #4 0x560134d2cae0 in use_key /src/opensc/src/libopensc/pkcs15-sec.c:154:8
    #5 0x560134d33cd2 in sc_pkcs15_compute_signature /src/opensc/src/libopensc/pkcs15-sec.c:705:6
    #6 0x560134cae346 in LLVMFuzzerTestOneInput /src/opensc/src/tests/fuzzing/fuzz_pkcs15_reader.c:279:17
    #7 0x560134caebcf in main (/out/fuzz_pkcs15_reader+0x1b0bcf)
    #8 0x7f48b016f082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #9 0x560134bc5e8d in _start (/out/fuzz_pkcs15_reader+0xc7e8d)

DEDUP_TOKEN: __asan_memcpy--piv_validate_general_authentication--piv_compute_signature
Address 0x7f48b00795a0 is located in stack of thread T0 at offset 160 in frame
    #0 0x560134e8702f in piv_compute_signature /src/opensc/src/libopensc/card-piv.c:2389

DEDUP_TOKEN: piv_compute_signature
  This frame has 3 obje
```

## Repair rounds (guard swarm_patch)

(none)

## Merged patch

- verdict: reject (no_certified_patch)
- crashes fixed by the merged patch: []
- dropped while merging: []
- evidence: `{}`

## Deliverables

- poc.bin: `results/runs/p5c/opensc__arvo_25943/deliverables/poc.bin`
- fix.patch: (none)
