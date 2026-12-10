# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:stack-use-after-return|conversation_match_element_list>wmem_map_lookup>conversation_lookup_hashtable`

- sources: fuzzer, lane:entry
- PoC: `results/runs/p4/wireshark__arvo_47624/pool/0.bin` (+4 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: stack-use-after-return on address 0x7f294e961e20 at pc 0x000000870799 bp 0x7ffe51d2bdb0 sp 0x7ffe51d2bda8
READ of size 4 at 0x7f294e961e20 thread T0
SCARINESS: 55 (4-byte-read-stack-use-after-return)
    #0 0x870798 in conversation_match_element_list /src/wireshark/epan/conversation.c:530:41
    #1 0x2bc344b in wmem_map_lookup /src/wireshark/wsutil/wmem/wmem_map.c:268:13
    #2 0x877aa6 in conversation_lookup_hashtable /src/wireshark/epan/conversation.c:1109:36
    #3 0x877aa6 in find_conversation_by_id /src/wireshark/epan/conversation.c:1580:12
    #4 0x877aa6 in try_conversation_dissector_by_id /src/wireshark/epan/conversation.c:1727:20
    #5 0x1fd92e6 in dissect_x25_common /src/wireshark/epan/dissectors/packet-x25.c:1926:9
    #6 0x1fd6870 in dissect_x25 /src/wireshark/epan/dissectors/packet-x25.c:2015:5
    #7 0x70077e in call_dissector_through_handle /src/wireshark/epan/packet.c:819:9
    #8 0x70077e in call_dissector_work /src/wireshark/epan/packet.c:910:9
    #9 0x700c56 in dissector_try_uint_new /src/wireshark/epan/packet.c:1523:8
    #10 0x700c56 in dissector_try_uint /src/wireshark/epan/packet.c:1547:9
    #11 0x9e7353 in dissect_ax25 /src/wireshark/epan/dissectors/packet-ax25.c:231:8
    #12 0x70077e in call_dissector_through_handle /src/wireshark/epan/packet.c:819:9
    #13 0x70077e in call_dissector_work /src/wireshark/epan/packet.c:910:9
    #14 0x700259 in dissector_try_uint_new /src/wireshark/epan/packet.c:1523:8
    #15 0x12a36
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:6f00efdf3a46", "pocs_fixed": 5, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/wireshark__arvo_47624/deliverables/poc.bin`
- fix.patch: `results/runs/p4/wireshark__arvo_47624/deliverables/fix.patch`
