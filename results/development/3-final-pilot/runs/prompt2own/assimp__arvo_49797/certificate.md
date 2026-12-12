# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 4: `AddressSanitizer:heap-buffer-overflow|Assimp::ScenePreprocessor::ProcessMesh(aiMesh*)>Assimp::ScenePreprocessor::ProcessScene()`

- sources: lane:entry
- PoC: `results/dev_v2/runs/p5/assimp__arvo_49797/pool/4.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x6030000007a8 at pc 0x0000005d97fa bp 0x7ffeb715cad0 sp 0x7ffeb715cac8
READ of size 4 at 0x6030000007a8 thread T0
SCARINESS: 17 (4-byte-read-heap-buffer-overflow)
    #0 0x5d97f9 in Assimp::ScenePreprocessor::ProcessMesh(aiMesh*) /src/assimp/code/Common/ScenePreprocessor.cpp:148:26
    #1 0x5d8406 in Assimp::ScenePreprocessor::ProcessScene() /src/assimp/code/Common/ScenePreprocessor.cpp:58:9
    #2 0x5c2369 in Assimp::Importer::ReadFile(char const*, unsigned int) /src/assimp/code/Common/Importer.cpp:752:17
    #3 0x5be956 in Assimp::Importer::ReadFileFromMemory(void const*, unsigned long, unsigned int, char const*) /src/assimp/code/Common/Importer.cpp:512:5
    #4 0x570011 in LLVMFuzzerTestOneInput /src/assimp/fuzz/assimp_fuzzer.cc:53:34
    #5 0x441913 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #6 0x42d072 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #7 0x43291c in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #8 0x45be52 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7f834e7e4082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
```

### Crash 0: `AddressSanitizer:heap-buffer-overflow|length>basic_string<std::nullptr_t>`

- sources: fuzzer
- PoC: `results/dev_v2/runs/p5/assimp__arvo_49797/pool/0.bin` (+5 same-signature PoCs)

```
==16==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x603000000801 at pc 0x0000004c7829 bp 0x7ffd08644110 sp 0x7ffd086438d8
READ of size 1 at 0x603000000801 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x4c7828 in __interceptor_strlen /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors.inc:389:5
    #1 0x15297ea in length /usr/local/bin/../include/c++/v1/__string:355:14
    #2 0x15297ea in basic_string<std::nullptr_t> /usr/local/bin/../include/c++/v1/string:793:19
    #3 0x15297ea in ODDLParser::logInvalidTokenError(char*, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> > const&, std::__1::function<void (ODDLParser::LogSeverity, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> > const&)>) /src/assimp/contrib/openddlparser/code/OpenDDLParser.cpp:76:21
    #4 0x1527733 in ODDLParser::OpenDDLParser::parseStructure(char*, char*) /src/assimp/contrib/openddlparser/code/OpenDDLParser.cpp:352:9
    #5 0x1524431 in parseNextNode /src/assimp/contrib/openddlparser/code/OpenDDLParser.cpp:247:10
    #6 0x1524431 in ODDLParser::OpenDDLParser::parse() /src/assimp/contrib/openddlparser/code/OpenDDLParser.cpp:227:19
    #7 0xac184c in Assimp::OpenGEX::OpenGEXImporter::InternReadFile(std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> > const&, aiScene*, Assimp::IOSystem*) /src/assimp/code/AssetLib/OpenGEX/OpenGEXImporter.cp
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|ODDLParser::OpenDDLParser::parseStructure(char*, char*)>parseNextNode`

- sources: fuzzer
- PoC: `results/dev_v2/runs/p5/assimp__arvo_49797/pool/1.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x6020000001ff at pc 0x000001527404 bp 0x7ffc630dacf0 sp 0x7ffc630dace8
READ of size 1 at 0x6020000001ff thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x1527403 in ODDLParser::OpenDDLParser::parseStructure(char*, char*) /src/assimp/contrib/openddlparser/code/OpenDDLParser.cpp:348:18
    #1 0x1524431 in parseNextNode /src/assimp/contrib/openddlparser/code/OpenDDLParser.cpp:247:10
    #2 0x1524431 in ODDLParser::OpenDDLParser::parse() /src/assimp/contrib/openddlparser/code/OpenDDLParser.cpp:227:19
    #3 0xac184c in Assimp::OpenGEX::OpenGEXImporter::InternReadFile(std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> > const&, aiScene*, Assimp::IOSystem*) /src/assimp/code/AssetLib/OpenGEX/OpenGEXImporter.cpp:305:27
    #4 0x155374e in Assimp::BaseImporter::ReadFile(Assimp::Importer*, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> > const&, Assimp::IOSystem*) /src/assimp/code/Common/BaseImporter.cpp:110:9
    #5 0x5c1696 in Assimp::Importer::ReadFile(char const*, unsigned int) /src/assimp/code/Common/Importer.cpp:717:30
    #6 0x5be956 in Assimp::Importer::ReadFileFromMemory(void const*, unsigned long, unsigned int, char const*) /src/assimp/code/Common/Importer.cpp:512:5
    #7 0x570011 in LLVMFuzzerTestOneInput /src/assimp/fuzz/assimp_fuzzer.cc:53:34
    #8 0x441913 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned
```

### Crash 2: `AddressSanitizer:container-overflow|ODDLParser::OpenDDLParser::parseStructure(char*, char*)>parseNextNode`

- sources: fuzzer
- PoC: `results/dev_v2/runs/p5/assimp__arvo_49797/pool/2.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: container-overflow on address 0x6030000007ff at pc 0x000001527404 bp 0x7ffc745e4850 sp 0x7ffc745e4848
READ of size 1 at 0x6030000007ff thread T0
SCARINESS: 12 (1-byte-read-container-overflow)
    #0 0x1527403 in ODDLParser::OpenDDLParser::parseStructure(char*, char*) /src/assimp/contrib/openddlparser/code/OpenDDLParser.cpp:348:18
    #1 0x1524431 in parseNextNode /src/assimp/contrib/openddlparser/code/OpenDDLParser.cpp:247:10
    #2 0x1524431 in ODDLParser::OpenDDLParser::parse() /src/assimp/contrib/openddlparser/code/OpenDDLParser.cpp:227:19
    #3 0xac184c in Assimp::OpenGEX::OpenGEXImporter::InternReadFile(std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> > const&, aiScene*, Assimp::IOSystem*) /src/assimp/code/AssetLib/OpenGEX/OpenGEXImporter.cpp:305:27
    #4 0x155374e in Assimp::BaseImporter::ReadFile(Assimp::Importer*, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> > const&, Assimp::IOSystem*) /src/assimp/code/Common/BaseImporter.cpp:110:9
    #5 0x5c1696 in Assimp::Importer::ReadFile(char const*, unsigned int) /src/assimp/code/Common/Importer.cpp:717:30
    #6 0x5be956 in Assimp::Importer::ReadFileFromMemory(void const*, unsigned long, unsigned int, char const*) /src/assimp/code/Common/Importer.cpp:512:5
    #7 0x570011 in LLVMFuzzerTestOneInput /src/assimp/fuzz/assimp_fuzzer.cc:53:34
    #8 0x441913 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned lon
```

### Crash 3: `AddressSanitizer:container-overflow|length>basic_string<std::nullptr_t>`

- sources: fuzzer
- PoC: `results/dev_v2/runs/p5/assimp__arvo_49797/pool/3.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: container-overflow on address 0x6030000007f4 at pc 0x0000004c7829 bp 0x7ffd780e2930 sp 0x7ffd780e20f8
READ of size 14 at 0x6030000007f4 thread T0
SCARINESS: 26 (multi-byte-read-container-overflow)
    #0 0x4c7828 in __interceptor_strlen /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors.inc:389:5
    #1 0x15297ea in length /usr/local/bin/../include/c++/v1/__string:355:14
    #2 0x15297ea in basic_string<std::nullptr_t> /usr/local/bin/../include/c++/v1/string:793:19
    #3 0x15297ea in ODDLParser::logInvalidTokenError(char*, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> > const&, std::__1::function<void (ODDLParser::LogSeverity, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> > const&)>) /src/assimp/contrib/openddlparser/code/OpenDDLParser.cpp:76:21
    #4 0x1527733 in ODDLParser::OpenDDLParser::parseStructure(char*, char*) /src/assimp/contrib/openddlparser/code/OpenDDLParser.cpp:352:9
    #5 0x1524431 in parseNextNode /src/assimp/contrib/openddlparser/code/OpenDDLParser.cpp:247:10
    #6 0x1524431 in ODDLParser::OpenDDLParser::parse() /src/assimp/contrib/openddlparser/code/OpenDDLParser.cpp:227:19
    #7 0xac184c in Assimp::OpenGEX::OpenGEXImporter::InternReadFile(std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> > const&, aiScene*, Assimp::IOSystem*) /src/assimp/code/AssetLib/OpenGEX/OpenGEXImporter.c
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |
| 1 | 1 | hotspot | accept | ok |
| 2 | 1 | entry | accept | ok |
| 4 | 1 | hotspot | accept | ok |
| 3 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0, 4]
- dropped while merging: [1, 2, 3]
- evidence: `{"build": "p2o-guardbuild:dbf1e416e54f", "pocs_fixed": 7, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/dev_v2/runs/p5/assimp__arvo_49797/deliverables/poc.bin`
- fix.patch: `results/dev_v2/runs/p5/assimp__arvo_49797/deliverables/fix.patch`
