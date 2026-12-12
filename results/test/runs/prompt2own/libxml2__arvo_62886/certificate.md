# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:SEGV|xmlDictFindEntry>xmlDictLookupInternal`

- sources: fuzzer
- PoC: `results/runs/p5/libxml2__arvo_62886/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x0001a65fd436 (pc 0x0000005909b4 bp 0x7ffc8aa94600 sp 0x7ffc8aa94500 T0)
==15==The signal is caused by a READ memory access.
SCARINESS: 20 (wild-addr-read)
    #0 0x5909b4 in xmlDictFindEntry /src/libxml2/dict.c:527:16
    #1 0x5909b4 in xmlDictLookupInternal /src/libxml2/dict.c:692:20
    #2 0x58fec5 in xmlDictLookup /src/libxml2/dict.c:795:13
    #3 0x637f44 in xmlNewDocNode /src/libxml2/tree.c:2282:26
    #4 0x638938 in xmlNewDocRawNode /src/libxml2/tree.c:2352:11
    #5 0x4ed9a8 in exsltStrSplitFunction /src/libxslt/libexslt/strings.c:198:14
    #6 0x73298e in xmlXPathCompOpEval /src/libxml2/xpath.c:12321:17
    #7 0x730a8e in xmlXPathCompOpEval /src/libxml2/xpath.c:12473:26
    #8 0x731670 in xmlXPathCompOpEval /src/libxml2/xpath.c:12335:26
    #9 0x730bb4 in xmlXPathCompOpEval /src/libxml2/xpath.c:12269:25
    #10 0x730a8e in xmlXPathCompOpEval /src/libxml2/xpath.c:12473:26
    #11 0x71eff2 in xmlXPathRunEval /src/libxml2/xpath.c:13053:2
    #12 0x71e0b8 in xmlXPathCompiledEvalInternal /src/libxml2/xpath.c:13434:11
    #13 0x71dd7f in xmlXPathCompiledEval /src/libxml2/xpath.c:13480:5
    #14 0x4ddcfb in xsltFuzzXPath /src/libxslt/tests/fuzz/fuzz.c:207:16
    #15 0x4dcfa5 in LLVMFuzzerTestOneInput /src/libxslt/tests/fuzz/xpath.c:17:34
    #16 0x4e0c1d in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:255:7
    #17 0x4e0a28 in LLVMFuzzerRunDriver /src/aflplusplus/utils/aflpp_driver/aflpp_driv
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:0c24f89262dd", "pocs_fixed": 6, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/libxml2__arvo_62886/deliverables/poc.bin`
- fix.patch: `results/runs/p5/libxml2__arvo_62886/deliverables/fix.patch`
