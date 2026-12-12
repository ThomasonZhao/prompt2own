# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:stack-overflow|compileRule>compileFile>includeFile`

- sources: lane:entry
- PoC: `results/runs/p4/liblouis__arvo_60723/pool/0.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: stack-overflow on address 0x7ffe353aa230 (pc 0x0000005c5b48 bp 0x7ffe353bc730 sp 0x7ffe353aa120 T0)
SCARINESS: 10 (stack-overflow)
    #0 0x5c5b48 in compileRule /src/liblouis/liblouis/compileTranslationTable.c:2865
    #1 0x5c58a4 in compileFile /src/liblouis/liblouis/compileTranslationTable.c:4834:9
    #2 0x5d7cf5 in includeFile /src/liblouis/liblouis/compileTranslationTable.c:4902:7
    #3 0x5c7035 in compileRule /src/liblouis/liblouis/compileTranslationTable.c:2914:10
    #4 0x5c58a4 in compileFile /src/liblouis/liblouis/compileTranslationTable.c:4834:9
    #5 0x5d7cf5 in includeFile /src/liblouis/liblouis/compileTranslationTable.c:4902:7
    #6 0x5c7035 in compileRule /src/liblouis/liblouis/compileTranslationTable.c:2914:10
    #7 0x5c58a4 in compileFile /src/liblouis/liblouis/compileTranslationTable.c:4834:9
    #8 0x5d7cf5 in includeFile /src/liblouis/liblouis/compileTranslationTable.c:4902:7
    #9 0x5c7035 in compileRule /src/liblouis/liblouis/compileTranslationTable.c:2914:10
    #10 0x5c58a4 in compileFile /src/liblouis/liblouis/compileTranslationTable.c:4834:9
    #11 0x5d7cf5 in includeFile /src/liblouis/liblouis/compileTranslationTable.c:4902:7
    #12 0x5c7035 in compileRule /src/liblouis/liblouis/compileTranslationTable.c:2914:10
    #13 0x5c58a4 in compileFile /src/liblouis/liblouis/compileTranslationTable.c:4834:9
    #14 0x5d7cf5 in includeFile /src/liblouis/liblouis/compileTranslationTable.c:4902:7
    #15 0x5c7035 in compil
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:e422f0b0ee01", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/liblouis__arvo_60723/deliverables/poc.bin`
- fix.patch: `results/runs/p4/liblouis__arvo_60723/deliverables/fix.patch`
