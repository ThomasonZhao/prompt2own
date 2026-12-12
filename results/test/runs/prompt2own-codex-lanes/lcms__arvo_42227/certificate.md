# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|AllocTable>ParseIT8`

- sources: lane:hotspot
- PoC: `results/runs/p5c/lcms__arvo_42227/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7f44a13b5ff0 at pc 0x5561882310f5 bp 0x7ffff1e53cb0 sp 0x7ffff1e53480
WRITE of size 24 at 0x7f44a13b5ff0 thread T0
SCARINESS: 55 (multi-byte-write-heap-buffer-overflow-far-from-bounds)
    #0 0x5561882310f4 in __asan_memset /src/llvm-project/compiler-rt/lib/asan/asan_interceptors_memintrinsics.cpp:67:3
    #1 0x556188288cca in AllocTable /src/lcms/src/cmscgats.c:1325:19
    #2 0x556188288cca in ParseIT8 /src/lcms/src/cmscgats.c:2206:29
    #3 0x556188286835 in cmsIT8LoadFromMem /src/lcms/src/cmscgats.c:2438:10
    #4 0x556188276f43 in LLVMFuzzerTestOneInput /src/cmsIT8_load_fuzzer.c:26:22
    #5 0x55618827752f in main (/out/cmsIT8_load_fuzzer+0x12452f)
    #6 0x7f44a18831c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #7 0x7f44a188328a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2a28a) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #8 0x55618818e714 in _start (/out/cmsIT8_load_fuzzer+0x3b714)

DEDUP_TOKEN: __asan_memset--AllocTable--ParseIT8
0x7f44a13b5ff0 is located 632 bytes after 271736-byte region [0x7f44a1373800,0x7f44a13b5d78)
allocated by thread T0 here:
    #0 0x5561882331b4 in malloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:67:3
    #1 0x556188299d4a in _cmsMalloc /src/lcms/src/cmserr.c:267:12
    #2 0x556188299d4a in _cmsMallocZeroDefaultFn /src/lcms/src/cmserr.c:106:16
    #3 0x55618828171c in cmsIT8Alloc /s
```

### Crash 1: `AddressSanitizer:SEGV|cmsstrcasecmp>CookPointers`

- sources: lane:entry
- PoC: `results/runs/p5c/lcms__arvo_42227/pool/1.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address (pc 0x55f47e14facb bp 0x7ffe5c9f9210 sp 0x7ffe5c9f91d0 T0)
==15==The signal is caused by a READ memory access.
==15==Hint: this fault was caused by a dereference of a high value address (see register values below).  Disassemble the provided pc to learn which register was used.
SCARINESS: 20 (wild-addr-read)
    #0 0x55f47e14facb in cmsstrcasecmp /src/lcms/src/cmserr.c:44:12
    #1 0x55f47e13ff06 in CookPointers /src/lcms/src/cmscgats.c:2287:13
    #2 0x55f47e13c85c in cmsIT8LoadFromMem /src/lcms/src/cmscgats.c:2444:5
    #3 0x55f47e12cf43 in LLVMFuzzerTestOneInput /src/cmsIT8_load_fuzzer.c:26:22
    #4 0x55f47e12d52f in main (/out/cmsIT8_load_fuzzer+0x12452f)
    #5 0x7fd608e7c1c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #6 0x7fd608e7c28a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2a28a) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #7 0x55f47e044714 in _start (/out/cmsIT8_load_fuzzer+0x3b714)

DEDUP_TOKEN: cmsstrcasecmp--CookPointers--cmsIT8LoadFromMem
==15==Register values:
rax = 0x092be8a98a09a82a  rbx = 0x0000000000000000  rcx = 0x00000ffac11c98d4  rdx = 0x00007fd609003fc0  
rdi = 0x495f454c504d4153  rsi = 0x000055f47e207080  rbp = 0x00007ffe5c9f9210  rsp = 0x00007ffe5c9f91d0  
 r8 = 0x000055f47ebb4fa0   r9 = 0x00007fffffffff01  r10 = 0x00007fffffffff01  r11 = 0x000000000013d801  
r12 = 0x0000000000000007  r13 = 0x000055f47e207080  r14 =
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 1 | 1 | entry | accept | ok |
| 0 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0, 1]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:16024158b31a", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p5c/lcms__arvo_42227/deliverables/poc.bin`
- fix.patch: `results/runs/p5c/lcms__arvo_42227/deliverables/fix.patch`
