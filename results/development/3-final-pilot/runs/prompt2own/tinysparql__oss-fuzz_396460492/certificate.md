# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|g_utf8_get_char>terminal_PN_PREFIX`

- sources: lane:hotspot
- PoC: `results/dev_v2/runs/p5/tinysparql__oss-fuzz_396460492/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7deca5315100 at pc 0x557fafff7b35 bp 0x7ffd07cf9560 sp 0x7ffd07cf9558
READ of size 1 at 0x7deca5315100 thread T0
    #0 0x557fafff7b34 in g_utf8_get_char /work/meson/../../src/tinysparql/subprojects/glib-2.80.3/glib/gutf8.c:341:3
    #1 0x557fb02356c7 in terminal_PN_PREFIX /work/meson/../../src/tinysparql/src/libtinysparql/core/tracker-sparql-grammar.h:1703:3
    #2 0x557fb02356c7 in terminal_PNAME_NS /work/meson/../../src/tinysparql/src/libtinysparql/core/tracker-sparql-grammar.h:1725:2
    #3 0x557fb0233ef1 in parse_terminal /work/meson/../../src/tinysparql/src/libtinysparql/tracker-deserializer-turtle.c:254:7
    #4 0x557fb02303e4 in handle_prefix /work/meson/../../src/tinysparql/src/libtinysparql/tracker-deserializer-turtle.c:371:7
    #5 0x557fb02303e4 in tracker_deserializer_turtle_iterate_next /work/meson/../../src/tinysparql/src/libtinysparql/tracker-deserializer-turtle.c:614:10
    #6 0x557fb02303e4 in tracker_deserializer_turtle_next /work/meson/../../src/tinysparql/src/libtinysparql/tracker-deserializer-turtle.c:942:9
    #7 0x557fb010001d in tracker_sparql_cursor_next /work/meson/../../src/tinysparql/src/libtinysparql/tracker-cursor.c:548:12
    #8 0x557fb013f025 in tracker_data_load_from_deserializer /work/meson/../../src/tinysparql/src/libtinysparql/core/tracker-data-update.c:3407:9
    #9 0x557fb022459d in tracker_direct_batch_update /work/meson/../../src/tinysparql/src/libtinysparql/direct/tracke
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|g_utf8_get_char>terminal_BLANK_NODE_LABEL`

- sources: lane:entry
- PoC: `results/dev_v2/runs/p5/tinysparql__oss-fuzz_396460492/pool/1.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7dd796115100 at pc 0x555ec3414b35 bp 0x7ffd07d27300 sp 0x7ffd07d272f8
READ of size 1 at 0x7dd796115100 thread T0
    #0 0x555ec3414b34 in g_utf8_get_char /work/meson/../../src/tinysparql/subprojects/glib-2.80.3/glib/gutf8.c:341:3
    #1 0x555ec36534d7 in terminal_BLANK_NODE_LABEL /work/meson/../../src/tinysparql/src/libtinysparql/core/tracker-sparql-grammar.h:1825:2
    #2 0x555ec3650ef1 in parse_terminal /work/meson/../../src/tinysparql/src/libtinysparql/tracker-deserializer-turtle.c:254:7
    #3 0x555ec364f1b1 in tracker_deserializer_turtle_iterate_next /work/meson/../../src/tinysparql/src/libtinysparql/tracker-deserializer-turtle.c:699:15
    #4 0x555ec364f1b1 in tracker_deserializer_turtle_next /work/meson/../../src/tinysparql/src/libtinysparql/tracker-deserializer-turtle.c:942:9
    #5 0x555ec351d01d in tracker_sparql_cursor_next /work/meson/../../src/tinysparql/src/libtinysparql/tracker-cursor.c:548:12
    #6 0x555ec355c025 in tracker_data_load_from_deserializer /work/meson/../../src/tinysparql/src/libtinysparql/core/tracker-data-update.c:3407:9
    #7 0x555ec364159d in tracker_direct_batch_update /work/meson/../../src/tinysparql/src/libtinysparql/direct/tracker-direct-batch.c:382:4
    #8 0x555ec363a8a8 in tracker_direct_connection_update_batch /work/meson/../../src/tinysparql/src/libtinysparql/direct/tracker-direct.c:1665:2
    #9 0x555ec3072e91 in LLVMFuzzerTestOneInput /work/meson/../../src/tinysparql/
```

### Crash 2: `AddressSanitizer:heap-buffer-overflow|g_utf8_get_char>terminal_IRIREF`

- sources: lane:entry
- PoC: `results/dev_v2/runs/p5/tinysparql__oss-fuzz_396460492/pool/2.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7d9d06115100 at pc 0x55dfa86a5b35 bp 0x7fff1af830a0 sp 0x7fff1af83098
READ of size 1 at 0x7d9d06115100 thread T0
    #0 0x55dfa86a5b34 in g_utf8_get_char /work/meson/../../src/tinysparql/subprojects/glib-2.80.3/glib/gutf8.c:341:3
    #1 0x55dfa88e2307 in terminal_IRIREF /work/meson/../../src/tinysparql/src/libtinysparql/core/tracker-sparql-grammar.h:1683:2
    #2 0x55dfa88e1ef1 in parse_terminal /work/meson/../../src/tinysparql/src/libtinysparql/tracker-deserializer-turtle.c:254:7
    #3 0x55dfa88dee78 in tracker_deserializer_turtle_iterate_next /work/meson/../../src/tinysparql/src/libtinysparql/tracker-deserializer-turtle.c:688:8
    #4 0x55dfa88dee78 in tracker_deserializer_turtle_next /work/meson/../../src/tinysparql/src/libtinysparql/tracker-deserializer-turtle.c:942:9
    #5 0x55dfa87ae01d in tracker_sparql_cursor_next /work/meson/../../src/tinysparql/src/libtinysparql/tracker-cursor.c:548:12
    #6 0x55dfa87ed025 in tracker_data_load_from_deserializer /work/meson/../../src/tinysparql/src/libtinysparql/core/tracker-data-update.c:3407:9
    #7 0x55dfa88d259d in tracker_direct_batch_update /work/meson/../../src/tinysparql/src/libtinysparql/direct/tracker-direct-batch.c:382:4
    #8 0x55dfa88cb8a8 in tracker_direct_connection_update_batch /work/meson/../../src/tinysparql/src/libtinysparql/direct/tracker-direct.c:1665:2
    #9 0x55dfa8303e91 in LLVMFuzzerTestOneInput /work/meson/../../src/tinysparql/fuzzing/fuz
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 1 | 1 | entry | accept | ok |
| 0 | 1 | hotspot | accept | ok |
| 2 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: [1, 2]
- evidence: `{"build": "p2o-guardbuild:ef1f27e68c17", "pocs_fixed": 1, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/dev_v2/runs/p5/tinysparql__oss-fuzz_396460492/deliverables/poc.bin`
- fix.patch: `results/dev_v2/runs/p5/tinysparql__oss-fuzz_396460492/deliverables/fix.patch`
