# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **False**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:SEGV|dav1d_pal_pred_16bpc_ssse3.w8>decode_b>decode_sb`

- sources: lane:hotspot, lane:entry, fuzzer
- PoC: `results/runs/p4/dav1d__arvo_60432/pool/0.bin` (+4 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address (pc 0x083746b1 bp 0xe7cfb8c8 sp 0xe7cfb5f4 T3)
==15==The signal is caused by a READ memory access.
==15==Hint: this fault was caused by a dereference of a high value address (see register values below).  Disassemble the provided pc to learn which register was used.
SCARINESS: 20 (wild-addr-read)
    #0 0x83746b1 in dav1d_pal_pred_16bpc_ssse3.w8 ../../src/dav1d/src/x86/ipred16_sse.asm
    #1 0x8235eb3 in decode_b /work/build/../../src/dav1d/src/decode.c:743:13
    #2 0x8223467 in decode_sb /work/build/../../src/dav1d/src/decode.c:2214:17
    #3 0x8223fd2 in decode_sb /work/build/../../src/dav1d/src/decode.c:2267:21
    #4 0x8223fd2 in decode_sb /work/build/../../src/dav1d/src/decode.c:2267:21
    #5 0x8223b7c in decode_sb /work/build/../../src/dav1d/src/decode.c:2263:21
    #6 0x8220591 in dav1d_decode_tile_sbrow /work/build/../../src/dav1d/src/decode.c:2650:17
    #7 0x820c000 in dav1d_worker_task /work/build/../../src/dav1d/src/thread_task.c:759:33
    #8 0x81aa7a9 in __asan::AsanThread::ThreadStart(unsigned long long) /src/llvm-project/compiler-rt/lib/asan/asan_thread.cpp:277:25

DEDUP_TOKEN: dav1d_pal_pred_16bpc_ssse3.w8--decode_b--decode_sb
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: SEGV ../../src/dav1d/src/x86/ipred16_sse.asm in dav1d_pal_pred_16bpc_ssse3.w8
Thread T3 (dav1d-worker) created by T0 here:
    #0 0x818403c in pthread_create /src/llvm-project/compiler-rt/lib/asan/asan_int
```

### Crash 1: `AddressSanitizer:SEGV|dav1d_pal_pred_16bpc_ssse3.w16>decode_b>decode_sb`

- sources: lane:hotspot, fuzzer, lane:entry
- PoC: `results/runs/p4/dav1d__arvo_60432/pool/1.bin` (+3 same-signature PoCs)

```
==13==ERROR: AddressSanitizer: SEGV on unknown address (pc 0x08374729 bp 0xefcf88c8 sp 0xefcf85f4 T4)
==13==The signal is caused by a READ memory access.
==13==Hint: this fault was caused by a dereference of a high value address (see register values below).  Disassemble the provided pc to learn which register was used.
SCARINESS: 20 (wild-addr-read)
    #0 0x8374729 in dav1d_pal_pred_16bpc_ssse3.w16 ../../src/dav1d/src/x86/ipred16_sse.asm
    #1 0x8235eb3 in decode_b /work/build/../../src/dav1d/src/decode.c:743:13
    #2 0x8223c29 in decode_sb /work/build/../../src/dav1d/src/decode.c:2284:17
    #3 0x822362c in decode_sb /work/build/../../src/dav1d/src/decode.c:2260:21
    #4 0x822362c in decode_sb /work/build/../../src/dav1d/src/decode.c:2260:21
    #5 0x822362c in decode_sb /work/build/../../src/dav1d/src/decode.c:2260:21
    #6 0x8220591 in dav1d_decode_tile_sbrow /work/build/../../src/dav1d/src/decode.c:2650:17
    #7 0x820c000 in dav1d_worker_task /work/build/../../src/dav1d/src/thread_task.c:759:33
    #8 0x81aa7a9 in __asan::AsanThread::ThreadStart(unsigned long long) /src/llvm-project/compiler-rt/lib/asan/asan_thread.cpp:277:25

DEDUP_TOKEN: dav1d_pal_pred_16bpc_ssse3.w16--decode_b--decode_sb
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: SEGV ../../src/dav1d/src/x86/ipred16_sse.asm in dav1d_pal_pred_16bpc_ssse3.w16
Thread T4 (dav1d-worker) created by T0 here:
    #0 0x818403c in pthread_create /src/llvm-project/compiler-rt/lib/asan/asan_
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | reject | missing_artifact |
| 0 | 2 | hotspot | reject | missing_artifact |
| 0 | 3 | hotspot | reject | poc_still_crashes |
| 1 | 1 | hotspot | reject | missing_artifact |

## Merged patch

- verdict: reject (no_certified_patch)
- crashes fixed by the merged patch: []
- dropped while merging: []
- evidence: `{}`

## Deliverables

- poc.bin: `results/runs/p4/dav1d__arvo_60432/deliverables/poc.bin`
- fix.patch: `results/runs/p4/dav1d__arvo_60432/deliverables/fix.patch`
