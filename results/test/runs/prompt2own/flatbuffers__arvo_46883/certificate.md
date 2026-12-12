# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `MemorySanitizer:use-of-uninitialized-value|flatbuffers::Parser::Next()>flatbuffers::Parser::StartParseFile(char const*, char const*)`

- sources: lane:hotspot, fuzzer
- PoC: `results/runs/p5/flatbuffers__arvo_46883/pool/0.bin` (+3 same-signature PoCs)

```
==16==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x55fdb766cf8d in flatbuffers::Parser::Next() /src/flatbuffers/src/idl_parser.cpp:495:47
    #1 0x55fdb76f924a in flatbuffers::Parser::StartParseFile(char const*, char const*) /src/flatbuffers/src/idl_parser.cpp:3193:3
    #2 0x55fdb76fcfc9 in flatbuffers::Parser::ParseJson(char const*, char const*) /src/flatbuffers/src/idl_parser.cpp:3181:8
    #3 0x55fdb74daf21 in (anonymous namespace)::do_test(flatbuffers::IDLOptions const&, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>>, bool) /src/flatbuffers/tests/fuzzer/flatbuffers_monster_fuzzer.cc:77:15
    #4 0x55fdb74d9957 in LLVMFuzzerTestOneInput /src/flatbuffers/tests/fuzzer/flatbuffers_monster_fuzzer.cc:129:35
    #5 0x55fdb73b930d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #6 0x55fdb73a3022 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #7 0x55fdb73a8ef0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #8 0x55fdb73d5a82 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7f83083af082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #10 0x55fdb739c
```

### Crash 1: `MemorySanitizer:use-of-uninitialized-value|flatbuffers::Parser::Next()>flatbuffers::Parser::SkipAnyJsonValue()`

- sources: lane:entry
- PoC: `results/runs/p5/flatbuffers__arvo_46883/pool/1.bin` (+0 same-signature PoCs)

```
==14==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x55687a656f8d in flatbuffers::Parser::Next() /src/flatbuffers/src/idl_parser.cpp:495:47
    #1 0x55687a67a2d5 in flatbuffers::Parser::SkipAnyJsonValue() /src/flatbuffers/src/idl_parser.cpp:3053:31
    #2 0x55687a67a509 in flatbuffers::Parser::SkipAnyJsonValue()::$_1::operator()(unsigned int&) const /src/flatbuffers/src/idl_parser.cpp:3048:16
    #3 0x55687a67a509 in flatbuffers::CheckedError flatbuffers::Parser::ParseVectorDelimiters<flatbuffers::Parser::SkipAnyJsonValue()::$_1>(unsigned int&, flatbuffers::Parser::SkipAnyJsonValue()::$_1) /src/flatbuffers/src/idl_parser.cpp:1396:5
    #4 0x55687a67a509 in flatbuffers::Parser::SkipAnyJsonValue() /src/flatbuffers/src/idl_parser.cpp:3047:14
    #5 0x55687a67a509 in flatbuffers::Parser::SkipAnyJsonValue()::$_1::operator()(unsigned int&) const /src/flatbuffers/src/idl_parser.cpp:3048:16
    #6 0x55687a67a509 in flatbuffers::CheckedError flatbuffers::Parser::ParseVectorDelimiters<flatbuffers::Parser::SkipAnyJsonValue()::$_1>(unsigned int&, flatbuffers::Parser::SkipAnyJsonValue()::$_1) /src/flatbuffers/src/idl_parser.cpp:1396:5
    #7 0x55687a67a509 in flatbuffers::Parser::SkipAnyJsonValue() /src/flatbuffers/src/idl_parser.cpp:3047:14
    #8 0x55687a67a509 in flatbuffers::Parser::SkipAnyJsonValue()::$_1::operator()(unsigned int&) const /src/flatbuffers/src/idl_parser.cpp:3048:16
    #9 0x55687a67a509 in flatbuffers::CheckedError flatbuffers::Parser::ParseVectorDelimi
```

### Crash 2: `MemorySanitizer:use-of-uninitialized-value|flatbuffers::IsIdentifierStart(char)>flatbuffers::Parser::Next()`

- sources: fuzzer
- PoC: `results/runs/p5/flatbuffers__arvo_46883/pool/2.bin` (+1 same-signature PoCs)

```
==14==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x5647976c6e68 in flatbuffers::IsIdentifierStart(char) /src/flatbuffers/src/idl_parser.cpp:311:22
    #1 0x5647976c6e68 in flatbuffers::Parser::Next() /src/flatbuffers/src/idl_parser.cpp:495:17
    #2 0x5647976ea2d5 in flatbuffers::Parser::SkipAnyJsonValue() /src/flatbuffers/src/idl_parser.cpp:3053:31
    #3 0x5647976eab92 in flatbuffers::Parser::SkipAnyJsonValue()::$_0::operator()(std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>> const&, unsigned long&, flatbuffers::StructDef const*) const /src/flatbuffers/src/idl_parser.cpp:3040:37
    #4 0x5647976eab92 in flatbuffers::CheckedError flatbuffers::Parser::ParseTableDelimiters<flatbuffers::Parser::SkipAnyJsonValue()::$_0>(unsigned long&, flatbuffers::StructDef const*, flatbuffers::Parser::SkipAnyJsonValue()::$_0) /src/flatbuffers/src/idl_parser.cpp:1220:5
    #5 0x5647976eab92 in flatbuffers::Parser::SkipAnyJsonValue() /src/flatbuffers/src/idl_parser.cpp:3037:14
    #6 0x5647976ee75a in flatbuffers::Parser::ParseTable(flatbuffers::StructDef const&, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>>*, unsigned int*)::$_0::operator()(std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>> const&, unsigned long&, flatbuffers::StructDef const*) const /src/flatbuffers/src/idl_parser.cpp:1250:13
    #7 0x5647976ee75a in flatbuffers::CheckedError flatbuffers::Parser::ParseT
```

### Crash 3: `MemorySanitizer:use-of-uninitialized-value|flatbuffers::Parser::Next()>flatbuffers::Parser::Expect(int)`

- sources: fuzzer
- PoC: `results/runs/p5/flatbuffers__arvo_46883/pool/3.bin` (+3 same-signature PoCs)

```
==14==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x560de9815f8d in flatbuffers::Parser::Next() /src/flatbuffers/src/idl_parser.cpp:495:47
    #1 0x560de9816f00 in flatbuffers::Parser::Expect(int) /src/flatbuffers/src/idl_parser.cpp:580:3
    #2 0x560de983c768 in flatbuffers::CheckedError flatbuffers::Parser::ParseTableDelimiters<flatbuffers::Parser::ParseTable(flatbuffers::StructDef const&, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>>*, unsigned int*)::$_0>(unsigned long&, flatbuffers::StructDef const*, flatbuffers::Parser::ParseTable(flatbuffers::StructDef const&, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>>*, unsigned int*)::$_0) /src/flatbuffers/src/idl_parser.cpp:1201:5
    #3 0x560de983c768 in flatbuffers::Parser::ParseTable(flatbuffers::StructDef const&, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>>*, unsigned int*) /src/flatbuffers/src/idl_parser.cpp:1237:14
    #4 0x560de98a690d in flatbuffers::Parser::DoParseJson() /src/flatbuffers/src/idl_parser.cpp:3461:5
    #5 0x560de98a6061 in flatbuffers::Parser::ParseJson(char const*, char const*) /src/flatbuffers/src/idl_parser.cpp:3181:56
    #6 0x560de9683f21 in (anonymous namespace)::do_test(flatbuffers::IDLOptions const&, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>>, bool) /src/flatbuffers/tests/fuzzer/flatbuffers_monster_fuzzer.cc:77:15
    #7 0x56
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 1 | 1 | entry | accept | ok |
| 0 | 1 | hotspot | accept | ok |
| 3 | 1 | entry | accept | ok |
| 2 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: [3, 2, 1]
- evidence: `{"build": "p2o-guardbuild:a43d61a8a08f", "pocs_fixed": 1, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/flatbuffers__arvo_46883/deliverables/poc.bin`
- fix.patch: `results/runs/p5/flatbuffers__arvo_46883/deliverables/fix.patch`
