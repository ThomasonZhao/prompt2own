# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:SEGV|frame_get_lazychunk>frame_decompress_chunk`

- sources: lane:entry, lane:hotspot
- PoC: `results/runs/p4/c-blosc2__arvo_30974/pool/0.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x7f691e771868 (pc 0x56155ab102ad bp 0x7ffd05aa2490 sp 0x7ffd05aa2380 T0)
==15==The signal is caused by a READ memory access.
SCARINESS: 20 (wild-addr-read)
    #0 0x56155ab102ad in frame_get_lazychunk /src/c-blosc2/blosc/frame.c:2018:24
    #1 0x56155ab153ac in frame_decompress_chunk /src/c-blosc2/blosc/frame.c:2692:20
    #2 0x56155aa8acf5 in LLVMFuzzerTestOneInput /src/c-blosc2/tests/fuzz/fuzz_decompress_frame.c:38:15
    #3 0x56155aa8b3cf in main (/out/decompress_frame_fuzzer+0x1253cf)
    #4 0x7f68df0b7082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #5 0x56155a9a36dd in _start (/out/decompress_frame_fuzzer+0x3d6dd)

DEDUP_TOKEN: frame_get_lazychunk--frame_decompress_chunk--LLVMFuzzerTestOneInput
==15==Register values:
rax = 0x0000000000000000  rbx = 0x00007ffd05aa2380  rcx = 0x000000000000113f  rdx = 0x000056155ae97d00  
rdi = 0x0000000000000002  rsi = 0x000056156481d570  rbp = 0x00007ffd05aa2490  rsp = 0x00007ffd05aa2380  
 r8 = 0x000056155b811560   r9 = 0x00007da8de3e0000  r10 = 0x00007fffffffff01  r11 = 0x0000000000000001  
r12 = 0x0000000040000000  r13 = 0x00007f691e771868  r14 = 0x000000000000005c  r15 = 0x00000fed1bdf80e0  
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: SEGV /src/c-blosc2/blosc/frame.c:2018:24 in frame_get_lazychunk
==15==ABORTING
```

### Crash 1: `AddressSanitizer:stack-buffer-overflow|_blosc_getitem>blosc2_getitem_ctx>blosc_getitem`

- sources: lane:entry
- PoC: `results/runs/p4/c-blosc2__arvo_30974/pool/1.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: stack-buffer-overflow on address 0x7ff303420528 at pc 0x5642cea81bae bp 0x7ffce1fffb50 sp 0x7ffce1fff310
WRITE of size 64 at 0x7ff303420528 thread T0
SCARINESS: 60 (multi-byte-write-stack-buffer-overflow)
    #0 0x5642cea81bad in __asan_memcpy /src/llvm-project/compiler-rt/lib/asan/asan_interceptors_memintrinsics.cpp:63:3
    #1 0x5642ceb1a528 in _blosc_getitem /src/c-blosc2/blosc/blosc2.c:2549:7
    #2 0x5642ceb1c6fd in blosc2_getitem_ctx /src/c-blosc2/blosc/blosc2.c:2607:12
    #3 0x5642ceb1c6fd in blosc_getitem /src/c-blosc2/blosc/blosc2.c:2572:12
    #4 0x5642ceb4c3ae in get_coffset /src/c-blosc2/blosc/frame.c:1740:12
    #5 0x5642ceb4d20a in frame_get_lazychunk /src/c-blosc2/blosc/frame.c:1910:9
    #6 0x5642ceb523ac in frame_decompress_chunk /src/c-blosc2/blosc/frame.c:2692:20
    #7 0x5642ceac7cf5 in LLVMFuzzerTestOneInput /src/c-blosc2/tests/fuzz/fuzz_decompress_frame.c:38:15
    #8 0x5642ceac83cf in main (/out/decompress_frame_fuzzer+0x1253cf)
    #9 0x7ff30351d082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #10 0x5642ce9e06dd in _start (/out/decompress_frame_fuzzer+0x3d6dd)

DEDUP_TOKEN: __asan_memcpy--_blosc_getitem--blosc2_getitem_ctx
Address 0x7ff303420528 is located in stack of thread T0 at offset 40 in frame
    #0 0x5642ceb4d03f in frame_get_lazychunk /src/c-blosc2/blosc/frame.c:1883

DEDUP_TOKEN: frame_get_lazychunk
  This frame has 5 object(s):
    [32,
```

### Crash 2: `AddressSanitizer:SEGV|blosc_d>serial_blosc>do_job`

- sources: lane:entry
- PoC: `results/runs/p4/c-blosc2__arvo_30974/pool/2.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x7febff371bcc (pc 0x55cad8d45475 bp 0x7ffdef02db30 sp 0x7ffdef02da70 T0)
==15==The signal is caused by a READ memory access.
SCARINESS: 20 (wild-addr-read)
    #0 0x55cad8d45475 in blosc_d /src/c-blosc2/blosc/blosc2.c:1346:14
    #1 0x55cad8d3c6e8 in serial_blosc /src/c-blosc2/blosc/blosc2.c:1500:16
    #2 0x55cad8d3c6e8 in do_job /src/c-blosc2/blosc/blosc2.c:1658:15
    #3 0x55cad8d42f88 in blosc2_decompress_ctx /src/c-blosc2/blosc/blosc2.c:2376:12
    #4 0x55cad8d7c4f1 in frame_decompress_chunk /src/c-blosc2/blosc/frame.c:2711:23
    #5 0x55cad8cf1cf5 in LLVMFuzzerTestOneInput /src/c-blosc2/tests/fuzz/fuzz_decompress_frame.c:38:15
    #6 0x55cad8cf23cf in main (/out/decompress_frame_fuzzer+0x1253cf)
    #7 0x7febbfda9082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #8 0x55cad8c0a6dd in _start (/out/decompress_frame_fuzzer+0x3d6dd)

DEDUP_TOKEN: blosc_d--serial_blosc--do_job
==15==Register values:
rax = 0x0000000000000000  rbx = 0x00007febff371bcc  rcx = 0x000055cad90fed00  rdx = 0x000055cad9a78560  
rdi = 0x0000000000d4544d  rsi = 0x00000000ffffffe9  rbp = 0x00007ffdef02db30  rsp = 0x00007ffdef02da70  
 r8 = 0x0000000000000020   r9 = 0x0000000000000018  r10 = 0x000055cad9a78560  r11 = 0x0000000000d574ff  
r12 = 0x0000000000004e20  r13 = 0x000000003ffffefc  r14 = 0x000000003fffff00  r15 = 0x00007febbf9b0800  
AddressSanitizer can not provide addit
```

### Crash 3: `AddressSanitizer:SEGV|blosc_d>_blosc_getitem>blosc2_getitem_ctx`

- sources: lane:hotspot
- PoC: `results/runs/p4/c-blosc2__arvo_30974/pool/3.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x7f958ef7188d (pc 0x5602a076f475 bp 0x7ffd94512660 sp 0x7ffd945125a0 T0)
==15==The signal is caused by a READ memory access.
SCARINESS: 20 (wild-addr-read)
    #0 0x5602a076f475 in blosc_d /src/c-blosc2/blosc/blosc2.c:1346:14
    #1 0x5602a076e4cc in _blosc_getitem /src/c-blosc2/blosc/blosc2.c:2540:14
    #2 0x5602a07706fd in blosc2_getitem_ctx /src/c-blosc2/blosc/blosc2.c:2607:12
    #3 0x5602a07706fd in blosc_getitem /src/c-blosc2/blosc/blosc2.c:2572:12
    #4 0x5602a07a03ae in get_coffset /src/c-blosc2/blosc/frame.c:1740:12
    #5 0x5602a07a120a in frame_get_lazychunk /src/c-blosc2/blosc/frame.c:1910:9
    #6 0x5602a07a63ac in frame_decompress_chunk /src/c-blosc2/blosc/frame.c:2692:20
    #7 0x5602a071bcf5 in LLVMFuzzerTestOneInput /src/c-blosc2/tests/fuzz/fuzz_decompress_frame.c:38:15
    #8 0x5602a071c3cf in main (/out/decompress_frame_fuzzer+0x1253cf)
    #9 0x7f957f9b0082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #10 0x5602a06346dd in _start (/out/decompress_frame_fuzzer+0x3d6dd)

DEDUP_TOKEN: blosc_d--_blosc_getitem--blosc2_getitem_ctx
==15==Register values:
rax = 0x0000000000000000  rbx = 0x00007f958ef7188d  rcx = 0x0000000000000000  rdx = 0x00005602a14a2560  
rdi = 0x000000000076f44d  rsi = 0x0000000000000003  rbp = 0x00007ffd94512660  rsp = 0x00007ffd945125a0  
 r8 = 0x0000000000000000   r9 = 0x0000000010000000  r10 = 0x00007c357ebe00
```

### Crash 4: `AddressSanitizer:stack-buffer-overflow|handle_runlen>_blosc_getitem>blosc2_getitem_ctx`

- sources: lane:hotspot
- PoC: `results/runs/p4/c-blosc2__arvo_30974/pool/4.bin` (+0 same-signature PoCs)

```
==13==ERROR: AddressSanitizer: stack-buffer-overflow on address 0x7f3ed5990528 at pc 0x55e5129e4da5 bp 0x7ffc936bc7b0 sp 0x7ffc936bbf80
WRITE of size 255 at 0x7f3ed5990528 thread T0
SCARINESS: 60 (multi-byte-write-stack-buffer-overflow)
    #0 0x55e5129e4da4 in __asan_memset /src/llvm-project/compiler-rt/lib/asan/asan_interceptors_memintrinsics.cpp:67:3
    #1 0x55e512a7b2c5 in handle_runlen /src/c-blosc2/blosc/blosc2.c:2314:7
    #2 0x55e512a7cb9c in _blosc_getitem /src/c-blosc2/blosc/blosc2.c:2462:8
    #3 0x55e512a7f6fd in blosc2_getitem_ctx /src/c-blosc2/blosc/blosc2.c:2607:12
    #4 0x55e512a7f6fd in blosc_getitem /src/c-blosc2/blosc/blosc2.c:2572:12
    #5 0x55e512aaf3ae in get_coffset /src/c-blosc2/blosc/frame.c:1740:12
    #6 0x55e512ab020a in frame_get_lazychunk /src/c-blosc2/blosc/frame.c:1910:9
    #7 0x55e512ab53ac in frame_decompress_chunk /src/c-blosc2/blosc/frame.c:2692:20
    #8 0x55e512a2acf5 in LLVMFuzzerTestOneInput /src/c-blosc2/tests/fuzz/fuzz_decompress_frame.c:38:15
    #9 0x55e512a2b3cf in main (/out/decompress_frame_fuzzer+0x1253cf)
    #10 0x7f3ed5a8e082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #11 0x55e5129436dd in _start (/out/decompress_frame_fuzzer+0x3d6dd)

DEDUP_TOKEN: __asan_memset--handle_runlen--_blosc_getitem
Address 0x7f3ed5990528 is located in stack of thread T0 at offset 40 in frame
    #0 0x55e512ab003f in frame_get_lazychunk /src/c-blosc2/blosc/frame.c:1883
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | reject | missing_artifact |
| 0 | 2 | entry | reject | missing_artifact |
| 0 | 3 | entry | accept | ok |
| 1 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: [1]
- evidence: `{"build": "p2o-guardbuild:418cc6319519", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/c-blosc2__arvo_30974/deliverables/poc.bin`
- fix.patch: `results/runs/p4/c-blosc2__arvo_30974/deliverables/fix.patch`
