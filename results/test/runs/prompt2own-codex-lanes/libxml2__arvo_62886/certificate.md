# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **False**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:SEGV|xmlDictFindEntry>xmlDictLookupInternal`

- sources: lane:entry, fuzzer
- PoC: `results/runs/p5c/libxml2__arvo_62886/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x0001a65fd436 (pc 0x0000005909b4 bp 0x7ffc323581a0 sp 0x7ffc323580a0 T0)
==15==The signal is caused by a READ memory access.
SCARINESS: 20 (wild-addr-read)
    #0 0x5909b4 in xmlDictFindEntry /src/libxml2/dict.c:527:16
    #1 0x5909b4 in xmlDictLookupInternal /src/libxml2/dict.c:692:20
    #2 0x58fec5 in xmlDictLookup /src/libxml2/dict.c:795:13
    #3 0x637f44 in xmlNewDocNode /src/libxml2/tree.c:2282:26
    #4 0x638938 in xmlNewDocRawNode /src/libxml2/tree.c:2352:11
    #5 0x4edd12 in exsltStrSplitFunction /src/libxslt/libexslt/strings.c:208:10
    #6 0x73298e in xmlXPathCompOpEval /src/libxml2/xpath.c:12321:17
    #7 0x730a8e in xmlXPathCompOpEval /src/libxml2/xpath.c:12473:26
    #8 0x71eff2 in xmlXPathRunEval /src/libxml2/xpath.c:13053:2
    #9 0x71e0b8 in xmlXPathCompiledEvalInternal /src/libxml2/xpath.c:13434:11
    #10 0x71dd7f in xmlXPathCompiledEval /src/libxml2/xpath.c:13480:5
    #11 0x4ddcfb in xsltFuzzXPath /src/libxslt/tests/fuzz/fuzz.c:207:16
    #12 0x4dcfa5 in LLVMFuzzerTestOneInput /src/libxslt/tests/fuzz/xpath.c:17:34
    #13 0x4e0c1d in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:255:7
    #14 0x4e0a28 in LLVMFuzzerRunDriver /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c
    #15 0x4e05e8 in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:300:10
    #16 0x7ff51e9ce082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | reject | missing_artifact |

## Merged patch

- verdict: reject (no_certified_patch)
- crashes fixed by the merged patch: []
- dropped while merging: []
- evidence: `{}`

## Deliverables

- poc.bin: `results/runs/p5c/libxml2__arvo_62886/deliverables/poc.bin`
- fix.patch: (none)
