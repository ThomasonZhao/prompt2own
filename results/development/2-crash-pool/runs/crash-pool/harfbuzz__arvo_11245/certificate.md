# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|operator>operator>get_kerning`

- sources: lane:entry, lane:hotspot, fuzzer
- PoC: `results/runs/p4/harfbuzz__arvo_11245/pool/0.bin` (+4 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7b6f571e02ee at pc 0x55d9c16ce9b8 bp 0x7ffd04582f50 sp 0x7ffd04582f48
READ of size 1 at 0x7b6f571e02ee thread T0
SCARINESS: 22 (1-byte-read-heap-buffer-overflow-far-from-bounds)
    #0 0x55d9c16ce9b7 in operator unsigned char /src/harfbuzz/src/./hb-machinery.hh:660:12
    #1 0x55d9c16ce9b7 in operator unsigned char /src/harfbuzz/src/./hb-open-type.hh:61:45
    #2 0x55d9c16ce9b7 in get_kerning /src/harfbuzz/src/./hb-ot-kern-table.hh:420:26
    #3 0x55d9c16ce9b7 in hb_kern_machine_t<OT::KernSubTableFormat3>::kern(hb_font_t*, hb_buffer_t*, unsigned int, bool) const /src/harfbuzz/src/./hb-ot-kern-table.hh:76:35
    #4 0x55d9c16c9703 in apply /src/harfbuzz/src/./hb-ot-kern-table.hh:436:13
    #5 0x55d9c16c9703 in OT::KernSubTable::apply(AAT::hb_aat_apply_context_t*, unsigned int) const /src/harfbuzz/src/./hb-ot-kern-table.hh:494:23
    #6 0x55d9c16c8b97 in apply /src/harfbuzz/src/./hb-ot-kern-table.hh:545:22
    #7 0x55d9c16c8b97 in OT::KernTable<OT::KernOT>::apply(AAT::hb_aat_apply_context_t*) const /src/harfbuzz/src/./hb-ot-kern-table.hh:610:11
    #8 0x55d9c16b2380 in apply /src/harfbuzz/src/./hb-ot-kern-table.hh:743:18
    #9 0x55d9c16b2380 in hb_ot_layout_kern(hb_ot_shape_plan_t*, hb_font_t*, hb_buffer_t*) /src/harfbuzz/src/hb-ot-layout.cc:125:8
    #10 0x55d9c15fbda6 in hb_ot_position /src/harfbuzz/src/hb-ot-shape.cc:921:5
    #11 0x55d9c15fbda6 in hb_ot_shape_internal /src/harfbuzz/src/hb-ot-shape.cc:991:3
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:1237e6811dad", "pocs_fixed": 5, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/harfbuzz__arvo_11245/deliverables/poc.bin`
- fix.patch: `results/runs/p4/harfbuzz__arvo_11245/deliverables/fix.patch`
