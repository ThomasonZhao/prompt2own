# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|skipSpaces>Json::OurReader::readToken(Json::OurReader::Token&)`

- sources: lane:entry, fuzzer
- PoC: `results/runs/p5/jsoncpp__arvo_18140/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7b51e4de00b4 at pc 0x55e1246afb49 bp 0x7ffdf7af0a80 sp 0x7ffdf7af0a78
READ of size 1 at 0x7b51e4de00b4 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x55e1246afb48 in skipSpaces /src/jsoncpp/src/lib_json/json_reader.cpp:1263:14
    #1 0x55e1246afb48 in Json::OurReader::readToken(Json::OurReader::Token&) /src/jsoncpp/src/lib_json/json_reader.cpp:1154:3
    #2 0x55e1246a9e40 in skipCommentTokens /src/jsoncpp/src/lib_json/json_reader.cpp:1146:7
    #3 0x55e1246a9e40 in Json::OurReader::readValue() /src/jsoncpp/src/lib_json/json_reader.cpp:1057:3
    #4 0x55e1246a8c64 in Json::OurReader::parse(char const*, char const*, Json::Value&, bool) /src/jsoncpp/src/lib_json/json_reader.cpp:1026:21
    #5 0x55e1246bfb43 in Json::OurCharReader::parse(char const*, char const*, Json::Value*, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>>*) /src/jsoncpp/src/lib_json/json_reader.cpp:1870:23
    #6 0x55e124695314 in LLVMFuzzerTestOneInput /src/jsoncpp/build/../src/test_lib_json/fuzz.cpp:44:13
    #7 0x55e1245326bd in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #8 0x55e12451d432 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #9 0x55e124523300 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned ch
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|getNextChar>readString`

- sources: lane:hotspot
- PoC: `results/runs/p5/jsoncpp__arvo_18140/pool/1.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7bf2107e00fe at pc 0x564fbfede0c3 bp 0x7ffdc8d7e200 sp 0x7ffdc8d7e1f8
READ of size 1 at 0x7bf2107e00fe thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x564fbfede0c2 in getNextChar /src/jsoncpp/src/lib_json/json_reader.cpp:1767:10
    #1 0x564fbfede0c2 in readString /src/jsoncpp/src/lib_json/json_reader.cpp:1391:9
    #2 0x564fbfede0c2 in Json::OurReader::readToken(Json::OurReader::Token&) /src/jsoncpp/src/lib_json/json_reader.cpp:1173:10
    #3 0x564fbfed7e40 in skipCommentTokens /src/jsoncpp/src/lib_json/json_reader.cpp:1146:7
    #4 0x564fbfed7e40 in Json::OurReader::readValue() /src/jsoncpp/src/lib_json/json_reader.cpp:1057:3
    #5 0x564fbfedc875 in Json::OurReader::readArray(Json::OurReader::Token&) /src/jsoncpp/src/lib_json/json_reader.cpp:1489:15
    #6 0x564fbfed8772 in Json::OurReader::readValue() /src/jsoncpp/src/lib_json/json_reader.cpp:1071:18
    #7 0x564fbfed6c64 in Json::OurReader::parse(char const*, char const*, Json::Value&, bool) /src/jsoncpp/src/lib_json/json_reader.cpp:1026:21
    #8 0x564fbfeedb43 in Json::OurCharReader::parse(char const*, char const*, Json::Value*, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>>*) /src/jsoncpp/src/lib_json/json_reader.cpp:1870:23
    #9 0x564fbfec3314 in LLVMFuzzerTestOneInput /src/jsoncpp/build/../src/test_lib_json/fuzz.cpp:44:13
    #10 0x564fbfd606bd in fuzzer::Fuzzer::ExecuteCallback(unsigned char
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |
| 1 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: [1]
- evidence: `{"build": "p2o-guardbuild:fcd50abb2e1b", "pocs_fixed": 1, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/jsoncpp__arvo_18140/deliverables/poc.bin`
- fix.patch: `results/runs/p5/jsoncpp__arvo_18140/deliverables/fix.patch`
