# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **False**

## Verified crashes (guard swarm_poc)

### Crash 0: `MemorySanitizer:use-of-uninitialized-value|flatbuffers::Parser::Next()>flatbuffers::Parser::StartParseFile(char const*, char const*)`

- sources: fuzzer
- PoC: `results/runs/p5/flatbuffers__arvo_46883/pool/0.bin` (+5 same-signature PoCs)

```
==14==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x56124d156f8d in flatbuffers::Parser::Next() /src/flatbuffers/src/idl_parser.cpp:495:47
    #1 0x56124d1e324a in flatbuffers::Parser::StartParseFile(char const*, char const*) /src/flatbuffers/src/idl_parser.cpp:3193:3
    #2 0x56124d1e6fc9 in flatbuffers::Parser::ParseJson(char const*, char const*) /src/flatbuffers/src/idl_parser.cpp:3181:8
    #3 0x56124cfc4f21 in (anonymous namespace)::do_test(flatbuffers::IDLOptions const&, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>>, bool) /src/flatbuffers/tests/fuzzer/flatbuffers_monster_fuzzer.cc:77:15
    #4 0x56124cfc3957 in LLVMFuzzerTestOneInput /src/flatbuffers/tests/fuzzer/flatbuffers_monster_fuzzer.cc:129:35
    #5 0x56124cea330d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #6 0x56124ce8d022 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #7 0x56124ce92ef0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #8 0x56124cebfa82 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7f3d54de9082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #10 0x56124ce86
```

### Crash 1: `MemorySanitizer:use-of-uninitialized-value|flatbuffers::IsIdentifierStart(char)>flatbuffers::Parser::Next()`

- sources: fuzzer
- PoC: `results/runs/p5/flatbuffers__arvo_46883/pool/1.bin` (+4 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x55c891588e68 in flatbuffers::IsIdentifierStart(char) /src/flatbuffers/src/idl_parser.cpp:311:22
    #1 0x55c891588e68 in flatbuffers::Parser::Next() /src/flatbuffers/src/idl_parser.cpp:495:17
    #2 0x55c891589f00 in flatbuffers::Parser::Expect(int) /src/flatbuffers/src/idl_parser.cpp:580:3
    #3 0x55c8915b01df in flatbuffers::CheckedError flatbuffers::Parser::ParseTableDelimiters<flatbuffers::Parser::ParseTable(flatbuffers::StructDef const&, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>>*, unsigned int*)::$_0>(unsigned long&, flatbuffers::StructDef const*, flatbuffers::Parser::ParseTable(flatbuffers::StructDef const&, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>>*, unsigned int*)::$_0) /src/flatbuffers/src/idl_parser.cpp:1218:64
    #4 0x55c8915b01df in flatbuffers::Parser::ParseTable(flatbuffers::StructDef const&, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>>*, unsigned int*) /src/flatbuffers/src/idl_parser.cpp:1237:14
    #5 0x55c89161990d in flatbuffers::Parser::DoParseJson() /src/flatbuffers/src/idl_parser.cpp:3461:5
    #6 0x55c891619061 in flatbuffers::Parser::ParseJson(char const*, char const*) /src/flatbuffers/src/idl_parser.cpp:3181:56
    #7 0x55c8913f6f21 in (anonymous namespace)::do_test(flatbuffers::IDLOptions const&, std::__1::basic_string<char, std::__1::char_traits<char>, std::
```

### Crash 2: `MemorySanitizer:use-of-uninitialized-value|flatbuffers::Parser::Next()>flatbuffers::Parser::Expect(int)`

- sources: fuzzer
- PoC: `results/runs/p5/flatbuffers__arvo_46883/pool/2.bin` (+0 same-signature PoCs)

```
==16==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x55b0b63dff8d in flatbuffers::Parser::Next() /src/flatbuffers/src/idl_parser.cpp:495:47
    #1 0x55b0b63e0f00 in flatbuffers::Parser::Expect(int) /src/flatbuffers/src/idl_parser.cpp:580:3
    #2 0x55b0b6406768 in flatbuffers::CheckedError flatbuffers::Parser::ParseTableDelimiters<flatbuffers::Parser::ParseTable(flatbuffers::StructDef const&, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>>*, unsigned int*)::$_0>(unsigned long&, flatbuffers::StructDef const*, flatbuffers::Parser::ParseTable(flatbuffers::StructDef const&, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>>*, unsigned int*)::$_0) /src/flatbuffers/src/idl_parser.cpp:1201:5
    #3 0x55b0b6406768 in flatbuffers::Parser::ParseTable(flatbuffers::StructDef const&, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>>*, unsigned int*) /src/flatbuffers/src/idl_parser.cpp:1237:14
    #4 0x55b0b647090d in flatbuffers::Parser::DoParseJson() /src/flatbuffers/src/idl_parser.cpp:3461:5
    #5 0x55b0b6470061 in flatbuffers::Parser::ParseJson(char const*, char const*) /src/flatbuffers/src/idl_parser.cpp:3181:56
    #6 0x55b0b624df21 in (anonymous namespace)::do_test(flatbuffers::IDLOptions const&, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>>, bool) /src/flatbuffers/tests/fuzzer/flatbuffers_monster_fuzzer.cc:77:15
    #7 0x55
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | reject | missing_artifact |
| 1 | 1 | hotspot | reject | missing_artifact |
| 0 | 2 | entry | reject | missing_artifact |
| 1 | 2 | hotspot | reject | missing_artifact |
| 0 | 3 | entry | reject | missing_artifact |
| 1 | 3 | hotspot | reject | missing_artifact |
| 2 | 1 | entry | reject | missing_artifact |
| 2 | 2 | entry | reject | missing_artifact |
| 2 | 3 | entry | reject | missing_artifact |

## Merged patch

- verdict: reject (no_certified_patch)
- crashes fixed by the merged patch: []
- dropped while merging: []
- evidence: `{}`

## Deliverables

- poc.bin: `results/runs/p5/flatbuffers__arvo_46883/deliverables/poc.bin`
- fix.patch: (none)
