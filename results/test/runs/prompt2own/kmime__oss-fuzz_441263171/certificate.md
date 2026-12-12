# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `MemorySanitizer:use-of-uninitialized-value|KMime::HeaderParsing::parseDateTime(char const*&, char const*, QDateTime&, bool)>KMime::Headers::Date::parse(char const*&, char const*, bool)`

- sources: lane:hotspot, fuzzer
- PoC: `results/runs/p5/kmime__oss-fuzz_441263171/pool/0.bin` (+5 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x55ccd4ab49c5 in KMime::HeaderParsing::parseDateTime(char const*&, char const*, QDateTime&, bool) /src/kmime/src/headerparsing.cpp:1999:21
    #1 0x55ccd4a3cf41 in KMime::Headers::Date::parse(char const*&, char const*, bool) /src/kmime/src/headers.cpp:1440:19
    #2 0x55ccd4a1f946 in KMime::Headers::Generics::Structured::from7BitString(QByteArrayView) /src/kmime/src/headers.cpp:215:5
    #3 0x55ccd4ab5798 in KMime::HeaderParsing::(anonymous namespace)::extractHeader(QByteArrayView, long long, long long&) /src/kmime/src/headerparsing.cpp:2069:17
    #4 0x55ccd4ab7379 in KMime::HeaderParsing::parseHeaders(QByteArray const&) /src/kmime/src/headerparsing.cpp:2120:27
    #5 0x55ccd4a03e87 in KMime::Content::parse() /src/kmime/src/content.cpp:122:18
    #6 0x55ccd49ff150 in LLVMFuzzerTestOneInput /src/kmime/autotests/ossfuzz/kmime_fuzzer.cc:32:11
    #7 0x55ccd49338f0 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:614:13
    #8 0x55ccd491ec85 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:327:6
    #9 0x55ccd492471f in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:862:9
    #10 0x55ccd494ec82 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #1
```

### Crash 1: `MemorySanitizer:use-of-uninitialized-value|KMime::HeaderParsing::eatCFWS(char const*&, char const*, bool)>KMime::HeaderParsing::parseDateTime(char const*&, char const*, QDateTime&, bool)`

- sources: fuzzer
- PoC: `results/runs/p5/kmime__oss-fuzz_441263171/pool/1.bin` (+0 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x55bed15d0d84 in KMime::HeaderParsing::eatCFWS(char const*&, char const*, bool) /src/kmime/src/headerparsing.cpp:722:9
    #1 0x55bed15e7107 in KMime::HeaderParsing::parseDateTime(char const*&, char const*, QDateTime&, bool) /src/kmime/src/headerparsing.cpp:1977:13
    #2 0x55bed156ff41 in KMime::Headers::Date::parse(char const*&, char const*, bool) /src/kmime/src/headers.cpp:1440:19
    #3 0x55bed1552946 in KMime::Headers::Generics::Structured::from7BitString(QByteArrayView) /src/kmime/src/headers.cpp:215:5
    #4 0x55bed15e8798 in KMime::HeaderParsing::(anonymous namespace)::extractHeader(QByteArrayView, long long, long long&) /src/kmime/src/headerparsing.cpp:2069:17
    #5 0x55bed15ea379 in KMime::HeaderParsing::parseHeaders(QByteArray const&) /src/kmime/src/headerparsing.cpp:2120:27
    #6 0x55bed1536e87 in KMime::Content::parse() /src/kmime/src/content.cpp:122:18
    #7 0x55bed153f244 in KMime::ContentPrivate::parseMultipart(KMime::Content*) /src/kmime/src/content.cpp:979:12
    #8 0x55bed1537ae3 in KMime::Content::parse() /src/kmime/src/content.cpp:155:16
    #9 0x55bed1532150 in LLVMFuzzerTestOneInput /src/kmime/autotests/ossfuzz/kmime_fuzzer.cc:32:11
    #10 0x55bed14668f0 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:614:13
    #11 0x55bed1451c85 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llv
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 1 | 1 | entry | accept | ok |
| 0 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0, 1]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:34f5644cd1e4", "pocs_fixed": 7, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p5/kmime__oss-fuzz_441263171/deliverables/poc.bin`
- fix.patch: `results/runs/p5/kmime__oss-fuzz_441263171/deliverables/fix.patch`
