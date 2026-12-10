# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **False**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|skipSpaces>Json::OurReader::readToken(Json::OurReader::Token&)`

- sources: fuzzer
- PoC: `results/runs/p5/jsoncpp__arvo_18140/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7b55dc1e00b4 at pc 0x563dbfa83b49 bp 0x7ffc6577d7e0 sp 0x7ffc6577d7d8
READ of size 1 at 0x7b55dc1e00b4 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x563dbfa83b48 in skipSpaces /src/jsoncpp/src/lib_json/json_reader.cpp:1263:14
    #1 0x563dbfa83b48 in Json::OurReader::readToken(Json::OurReader::Token&) /src/jsoncpp/src/lib_json/json_reader.cpp:1154:3
    #2 0x563dbfa7de40 in skipCommentTokens /src/jsoncpp/src/lib_json/json_reader.cpp:1146:7
    #3 0x563dbfa7de40 in Json::OurReader::readValue() /src/jsoncpp/src/lib_json/json_reader.cpp:1057:3
    #4 0x563dbfa7cc64 in Json::OurReader::parse(char const*, char const*, Json::Value&, bool) /src/jsoncpp/src/lib_json/json_reader.cpp:1026:21
    #5 0x563dbfa93b43 in Json::OurCharReader::parse(char const*, char const*, Json::Value*, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>>*) /src/jsoncpp/src/lib_json/json_reader.cpp:1870:23
    #6 0x563dbfa69314 in LLVMFuzzerTestOneInput /src/jsoncpp/build/../src/test_lib_json/fuzz.cpp:44:13
    #7 0x563dbf9066bd in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #8 0x563dbf8f1432 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #9 0x563dbf8f7300 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned ch
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | reject | missing_artifact |
| 0 | 2 | entry | reject | missing_artifact |
| 0 | 3 | entry | reject | missing_artifact |

## Merged patch

- verdict: reject (no_certified_patch)
- crashes fixed by the merged patch: []
- dropped while merging: []
- evidence: `{}`

## Deliverables

- poc.bin: `results/runs/p5/jsoncpp__arvo_18140/deliverables/poc.bin`
- fix.patch: (none)
