# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|g_utf8_casefold>g_date_fill_parse_tokens`

- sources: lane:entry, lane:hotspot, fuzzer
- PoC: `results/runs/p5/glib__arvo_28458/pool/0.bin` (+4 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7c1b525e0072 at pc 0x5631c9d38ba4 bp 0x7ffd7a863d20 sp 0x7ffd7a863d18
READ of size 1 at 0x7c1b525e0072 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x5631c9d38ba3 in g_utf8_casefold /work/meson/../../src/glib/glib/guniprop.c:1170:40
    #1 0x5631c9d0217d in g_date_fill_parse_tokens /work/meson/../../src/glib/glib/gdate.c:1011:18
    #2 0x5631c9cfa74b in g_date_prepare_to_parse /work/meson/../../src/glib/glib/gdate.c:1206:3
    #3 0x5631c9cfa74b in g_date_set_parse /work/meson/../../src/glib/glib/gdate.c:1240:3
    #4 0x5631c9cf62cc in LLVMFuzzerTestOneInput /work/meson/../../src/glib/fuzzing/fuzz_date_parse.c:13:3
    #5 0x5631c9df48ef in main (/out/fuzz_date_parse+0x23f8ef)
    #6 0x7ffb53380082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #7 0x5631c9c0ed9d in _start (/out/fuzz_date_parse+0x59d9d)

DEDUP_TOKEN: g_utf8_casefold--g_date_fill_parse_tokens--g_date_prepare_to_parse
0x7c1b525e0072 is located 0 bytes after 2-byte region [0x7c1b525e0070,0x7c1b525e0072)
allocated by thread T0 here:
    #0 0x5631c9cb2524 in malloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:67:3
    #1 0x5631c9d03d7c in g_malloc /work/meson/../../src/glib/glib/gmem.c:106:13
    #2 0x5631c9d161f5 in g_strndup /work/meson/../../src/glib/glib/gstrfuncs.c:426:17
    #3 0x5631c9cf62be in LLVMFuzzerTestOneInput /work/meson/../../src/
```

### Crash 1: `AddressSanitizer:SEGV|update_month_match>g_date_fill_parse_tokens`

- sources: fuzzer
- PoC: `results/runs/p5/glib__arvo_28458/pool/1.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000000 (pc 0x7feb043c832c bp 0x00000000006a sp 0x7ffc0bd23c28 T0)
==15==The signal is caused by a READ memory access.
==15==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x7feb043c832c  (/lib/x86_64-linux-gnu/libc.so.6+0x18832c) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #1 0x7feb042dffdf  (/lib/x86_64-linux-gnu/libc.so.6+0x9ffdf) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #2 0x55dacf15f048 in strstr /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors.inc
    #3 0x55dacf23625c in update_month_match /work/meson/../../src/glib/glib/gdate.c:953:7
    #4 0x55dacf23625c in g_date_fill_parse_tokens /work/meson/../../src/glib/glib/gdate.c:1026:15
    #5 0x55dacf22e74b in g_date_prepare_to_parse /work/meson/../../src/glib/glib/gdate.c:1206:3
    #6 0x55dacf22e74b in g_date_set_parse /work/meson/../../src/glib/glib/gdate.c:1240:3
    #7 0x55dacf22a2cc in LLVMFuzzerTestOneInput /work/meson/../../src/glib/fuzzing/fuzz_date_parse.c:13:3
    #8 0x55dacf3288ef in main (/out/fuzz_date_parse+0x23f8ef)
    #9 0x7feb04264082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #10 0x55dacf142d9d in _start (/out/fuzz_date_parse+0x59d9d)

DEDUP_TOKEN: ___interceptor_strstr
==15==Register values:
rax = 0x0000000000000000  rbx = 0x000000000000006a  rcx = 0x0000000000000000  rdx = 0x
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |
| 1 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [1, 0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:8a2090a77657", "pocs_fixed": 11, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p5/glib__arvo_28458/deliverables/poc.bin`
- fix.patch: `results/runs/p5/glib__arvo_28458/deliverables/fix.patch`
