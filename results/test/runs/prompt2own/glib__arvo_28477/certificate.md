# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:ABRT|g_assertion_message>g_assertion_message_expr`

- sources: lane:entry
- PoC: `results/runs/p5/glib__arvo_28477/pool/0.bin` (+2 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: ABRT on unknown address 0x00000000000f (pc 0x7fb1f7f7c00b bp 0x7fff7447d720 sp 0x7fff7447d430 T0)
SCARINESS: 10 (signal)
    #0 0x7fb1f7f7c00b in raise (/lib/x86_64-linux-gnu/libc.so.6+0x4300b) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #1 0x7fb1f7f5b858 in abort (/lib/x86_64-linux-gnu/libc.so.6+0x22858) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #2 0x55dd8392e9f3 in g_assertion_message /work/meson/../../src/glib/glib/gtestutils.c:3044:5
    #3 0x55dd8392eac2 in g_assertion_message_expr /work/meson/../../src/glib/glib/gtestutils.c:3070:3
    #4 0x55dd838cde84 in g_date_time_get_ymd /work/meson/../../src/glib/glib/gdatetime.c:2198:3
    #5 0x55dd838d35d2 in g_date_time_get_year /work/meson/../../src/glib/glib/gdatetime.c:2228:3
    #6 0x55dd838d35d2 in g_date_time_format_utf8 /work/meson/../../src/glib/glib/gdatetime.c:3277:5
    #7 0x55dd838d2ce6 in g_date_time_format /work/meson/../../src/glib/glib/gdatetime.c:3452:8
    #8 0x55dd838d691d in g_date_time_format_iso8601 /work/meson/../../src/glib/glib/gdatetime.c:3492:15
    #9 0x55dd838c830a in LLVMFuzzerTestOneInput /work/meson/../../src/glib/fuzzing/fuzz_date_time_new_from_iso8601.c:18:21
    #10 0x55dd83a34bc9 in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:267:7
    #11 0x55dd83a349c9 in LLVMFuzzerRunDriver /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c
    #12 0x55dd83a3456b in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:3
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | reject | tests_failed: 1 |
| 0 | 2 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:e6f12e3e0995", "pocs_fixed": 3, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/glib__arvo_28477/deliverables/poc.bin`
- fix.patch: `results/runs/p5/glib__arvo_28477/deliverables/fix.patch`
