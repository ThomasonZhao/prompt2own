# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|unescape_tag>irc_parse_message_tags`

- sources: lane:hotspot, lane:entry
- PoC: `results/runs/p5/irssi__arvo_31491/pool/0.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7b5064a9c392 at pc 0x563e383ca966 bp 0x7ffe6429c3e0 sp 0x7ffe6429c3d8
READ of size 1 at 0x7b5064a9c392 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x563e383ca965 in unescape_tag /work/Build/../../src/irssi/src/irc/core/irc.c:395:9
    #1 0x563e383ca965 in irc_parse_message_tags /work/Build/../../src/irssi/src/irc/core/irc.c:439:3
    #2 0x563e383caeff in irc_server_event_tags /work/Build/../../src/irssi/src/irc/core/irc.c:455:15
    #3 0x563e3830fcef in signal_emit_real /work/Build/../../src/irssi/src/core/signals.c:242:3
    #4 0x563e38310657 in signal_emit_id /work/Build/../../src/irssi/src/core/signals.c:304:3
    #5 0x563e383cb78f in irc_parse_incoming_line /work/Build/../../src/irssi/src/irc/core/irc.c:526:3
    #6 0x563e3830fcef in signal_emit_real /work/Build/../../src/irssi/src/core/signals.c:242:3
    #7 0x563e3830f3a2 in signal_emit /work/Build/../../src/irssi/src/core/signals.c:286:3
    #8 0x563e382cc7f1 in LLVMFuzzerTestOneInput /work/Build/../../src/irssi/src/fe-fuzz/server.c:185:3
    #9 0x563e38455d79 in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:267:7
    #10 0x563e38455b79 in LLVMFuzzerRunDriver /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c
    #11 0x563e3845571b in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:323:10
    #12 0x7f30658cd1c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 274eec488d230825a136fa9c4d85370fed7a0
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:597df371c3c2", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/irssi__arvo_31491/deliverables/poc.bin`
- fix.patch: `results/runs/p5/irssi__arvo_31491/deliverables/fix.patch`
