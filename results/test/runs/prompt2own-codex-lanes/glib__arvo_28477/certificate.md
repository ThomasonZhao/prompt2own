# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:global-buffer-overflow|g_date_time_get_ymd>g_date_time_get_year`

- sources: lane:hotspot, lane:entry
- PoC: `results/runs/p5c/glib__arvo_28477/pool/0.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: global-buffer-overflow on address 0x55e35838d90a at pc 0x55e35820def5 bp 0x7ffd78613460 sp 0x7ffd78613458
READ of size 2 at 0x55e35838d90a thread T0
SCARINESS: 24 (2-byte-read-global-buffer-overflow-far-from-bounds)
    #0 0x55e35820def4 in g_date_time_get_ymd /work/meson/../../src/glib/glib/gdatetime.c:2188:16
    #1 0x55e3582135d2 in g_date_time_get_year /work/meson/../../src/glib/glib/gdatetime.c:2228:3
    #2 0x55e3582135d2 in g_date_time_format_utf8 /work/meson/../../src/glib/glib/gdatetime.c:3277:5
    #3 0x55e358212ce6 in g_date_time_format /work/meson/../../src/glib/glib/gdatetime.c:3452:8
    #4 0x55e35821691d in g_date_time_format_iso8601 /work/meson/../../src/glib/glib/gdatetime.c:3492:15
    #5 0x55e35820830a in LLVMFuzzerTestOneInput /work/meson/../../src/glib/fuzzing/fuzz_date_time_new_from_iso8601.c:18:21
    #6 0x55e358374bc9 in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:267:7
    #7 0x55e3583749c9 in LLVMFuzzerRunDriver /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c
    #8 0x55e35837456b in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:323:10
    #9 0x7facfeee2082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #10 0x55e358120d8d in _start (/out/fuzz_date_time_new_from_iso8601+0x5cd8d)

DEDUP_TOKEN: g_date_time_get_ymd--g_date_time_get_year--g_date_time_format_utf8
0x55e35838d90a is located 22 bytes before global var
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:a9e9eaecbaa8", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5c/glib__arvo_28477/deliverables/poc.bin`
- fix.patch: `results/runs/p5c/glib__arvo_28477/deliverables/fix.patch`
