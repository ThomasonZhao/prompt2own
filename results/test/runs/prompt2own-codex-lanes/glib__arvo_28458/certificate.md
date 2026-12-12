# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|g_utf8_casefold>g_date_fill_parse_tokens`

- sources: lane:entry, lane:hotspot, fuzzer
- PoC: `results/runs/p5c/glib__arvo_28458/pool/0.bin` (+3 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7c1b265e0076 at pc 0x557c69b99ba4 bp 0x7ffc7b1cd440 sp 0x7ffc7b1cd438
READ of size 1 at 0x7c1b265e0076 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x557c69b99ba3 in g_utf8_casefold /work/meson/../../src/glib/glib/guniprop.c:1170:40
    #1 0x557c69b6317d in g_date_fill_parse_tokens /work/meson/../../src/glib/glib/gdate.c:1011:18
    #2 0x557c69b5b74b in g_date_prepare_to_parse /work/meson/../../src/glib/glib/gdate.c:1206:3
    #3 0x557c69b5b74b in g_date_set_parse /work/meson/../../src/glib/glib/gdate.c:1240:3
    #4 0x557c69b572cc in LLVMFuzzerTestOneInput /work/meson/../../src/glib/fuzzing/fuzz_date_parse.c:13:3
    #5 0x557c69c558ef in main (/out/fuzz_date_parse+0x23f8ef)
    #6 0x7ffb272a8082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #7 0x557c69a6fd9d in _start (/out/fuzz_date_parse+0x59d9d)

DEDUP_TOKEN: g_utf8_casefold--g_date_fill_parse_tokens--g_date_prepare_to_parse
0x7c1b265e0076 is located 4 bytes after 2-byte region [0x7c1b265e0070,0x7c1b265e0072)
allocated by thread T0 here:
    #0 0x557c69b13524 in malloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:67:3
    #1 0x557c69b64d7c in g_malloc /work/meson/../../src/glib/glib/gmem.c:106:13
    #2 0x557c69b771f5 in g_strndup /work/meson/../../src/glib/glib/gstrfuncs.c:426:17
    #3 0x557c69b572be in LLVMFuzzerTestOneInput /work/meson/../../src/
```

### Crash 1: `AddressSanitizer:SEGV|update_month_match>g_date_fill_parse_tokens`

- sources: fuzzer
- PoC: `results/runs/p5c/glib__arvo_28458/pool/1.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000000 (pc 0x7f16d7b2d441 bp 0x0000d6de0301 sp 0x7ffdbb6b1568 T0)
==15==The signal is caused by a READ memory access.
==15==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x7f16d7b2d441  (/lib/x86_64-linux-gnu/libc.so.6+0xbb441) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #1 0x559dedd3b048 in strstr /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors.inc
    #2 0x559dede1225c in update_month_match /work/meson/../../src/glib/glib/gdate.c:953:7
    #3 0x559dede1225c in g_date_fill_parse_tokens /work/meson/../../src/glib/glib/gdate.c:1026:15
    #4 0x559dede0a74b in g_date_prepare_to_parse /work/meson/../../src/glib/glib/gdate.c:1206:3
    #5 0x559dede0a74b in g_date_set_parse /work/meson/../../src/glib/glib/gdate.c:1240:3
    #6 0x559dede062cc in LLVMFuzzerTestOneInput /work/meson/../../src/glib/fuzzing/fuzz_date_parse.c:13:3
    #7 0x559dedf048ef in main (/out/fuzz_date_parse+0x23f8ef)
    #8 0x7f16d7a96082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #9 0x559dedd1ed9d in _start (/out/fuzz_date_parse+0x59d9d)

DEDUP_TOKEN: ___interceptor_strstr--update_month_match
==15==Register values:
rax = 0x0000000000000000  rbx = 0x00007b36d6de0390  rcx = 0x0000000000000225  rdx = 0x0000000000000061  
rdi = 0x0000000000000000  rsi = 0x00007b36d6de0390  rbp = 0x00000000d6de0301  rs
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |
| 1 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [1]
- dropped while merging: [0]
- evidence: `{"build": "p2o-guardbuild:cd0794d2aa6a", "pocs_fixed": 6, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5c/glib__arvo_28458/deliverables/poc.bin`
- fix.patch: `results/runs/p5c/glib__arvo_28458/deliverables/fix.patch`
