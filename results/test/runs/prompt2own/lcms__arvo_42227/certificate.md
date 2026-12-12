# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|AllocTable>ParseIT8`

- sources: lane:entry
- PoC: `results/runs/p5/lcms__arvo_42227/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7f99d0778ff0 at pc 0x5621ec2490f5 bp 0x7ffcea222790 sp 0x7ffcea221f60
WRITE of size 24 at 0x7f99d0778ff0 thread T0
SCARINESS: 55 (multi-byte-write-heap-buffer-overflow-far-from-bounds)
    #0 0x5621ec2490f4 in __asan_memset /src/llvm-project/compiler-rt/lib/asan/asan_interceptors_memintrinsics.cpp:67:3
    #1 0x5621ec2a0cca in AllocTable /src/lcms/src/cmscgats.c:1325:19
    #2 0x5621ec2a0cca in ParseIT8 /src/lcms/src/cmscgats.c:2206:29
    #3 0x5621ec29e835 in cmsIT8LoadFromMem /src/lcms/src/cmscgats.c:2438:10
    #4 0x5621ec28ef43 in LLVMFuzzerTestOneInput /src/cmsIT8_load_fuzzer.c:26:22
    #5 0x5621ec28f52f in main (/out/cmsIT8_load_fuzzer+0x12452f)
    #6 0x7f99d0d461c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #7 0x7f99d0d4628a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2a28a) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #8 0x5621ec1a6714 in _start (/out/cmsIT8_load_fuzzer+0x3b714)

DEDUP_TOKEN: __asan_memset--AllocTable--ParseIT8
0x7f99d0778ff0 is located 632 bytes after 271736-byte region [0x7f99d0736800,0x7f99d0778d78)
allocated by thread T0 here:
    #0 0x5621ec24b1b4 in malloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:67:3
    #1 0x5621ec2b1d4a in _cmsMalloc /src/lcms/src/cmserr.c:267:12
    #2 0x5621ec2b1d4a in _cmsMallocZeroDefaultFn /src/lcms/src/cmserr.c:106:16
    #3 0x5621ec29971c in cmsIT8Alloc /s
```

### Crash 1: `AddressSanitizer:SEGV|cmsstrcasecmp>CookPointers`

- sources: lane:hotspot
- PoC: `results/runs/p5/lcms__arvo_42227/pool/1.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000058 (pc 0x5654e1128ada bp 0x7ffc04720510 sp 0x7ffc047204d0 T0)
==15==The signal is caused by a READ memory access.
==15==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x5654e1128ada in cmsstrcasecmp /src/lcms/src/cmserr.c:44:12
    #1 0x5654e1118f06 in CookPointers /src/lcms/src/cmscgats.c:2287:13
    #2 0x5654e111585c in cmsIT8LoadFromMem /src/lcms/src/cmscgats.c:2444:5
    #3 0x5654e1105f43 in LLVMFuzzerTestOneInput /src/cmsIT8_load_fuzzer.c:26:22
    #4 0x5654e110652f in main (/out/cmsIT8_load_fuzzer+0x12452f)
    #5 0x7f93563e91c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #6 0x7f93563e928a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2a28a) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0a5e)
    #7 0x5654e101d714 in _start (/out/cmsIT8_load_fuzzer+0x3b714)

DEDUP_TOKEN: cmsstrcasecmp--CookPointers--cmsIT8LoadFromMem
==15==Register values:
rax = 0x0000000000000000  rbx = 0x0000000000000000  rcx = 0x00000ff26ac772d4  rdx = 0x00007f9356570fc0  
rdi = 0x0000000000000058  rsi = 0x00005654e11e0080  rbp = 0x00007ffc04720510  rsp = 0x00007ffc047204d0  
 r8 = 0x00005654e1b8dfa0   r9 = 0x00007fffffffff01  r10 = 0x00007fffffffff01  r11 = 0x0000000000116801  
r12 = 0x000000000000000c  r13 = 0x00005654e11e0080  r14 = 0x00007f9355bbc800  r15 = 0x0000000000000058  
AddressSanitizer can not provide additional info.
SUMMARY: Addre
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
- evidence: `{"build": "p2o-guardbuild:2410a3821b31", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p5/lcms__arvo_42227/deliverables/poc.bin`
- fix.patch: `results/runs/p5/lcms__arvo_42227/deliverables/fix.patch`
