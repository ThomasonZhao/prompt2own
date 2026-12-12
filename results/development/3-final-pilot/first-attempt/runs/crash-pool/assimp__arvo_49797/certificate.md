# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|Assimp::MDLImporter::ReadFaces_3DGS_MDL7(Assimp::MDL::IntGroupInfo_MDL7>Assimp::MDLImporter::InternReadFile_3DGS_MDL7()>Assimp::MDLImporter::InternReadFile(std::__1::basic_string<char,`

- sources: lane:hotspot
- PoC: `results/runs/p4/assimp__arvo_49797/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x60d00000040b at pc 0x000000947277 bp 0x7ffc3722e300 sp 0x7ffc3722e2f8
READ of size 4 at 0x60d00000040b thread T0
SCARINESS: 17 (4-byte-read-heap-buffer-overflow)
    #0 0x947276 in Assimp::MDLImporter::ReadFaces_3DGS_MDL7(Assimp::MDL::IntGroupInfo_MDL7 const&, Assimp::MDL::IntGroupData_MDL7&) /src/assimp/code/AssetLib/MDL/MDLLoader.cpp:1041:111
    #1 0x93f6e9 in Assimp::MDLImporter::InternReadFile_3DGS_MDL7() /src/assimp/code/AssetLib/MDL/MDLLoader.cpp:1510:13
    #2 0x93795a in Assimp::MDLImporter::InternReadFile(std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> > const&, aiScene*, Assimp::IOSystem*) /src/assimp/code/AssetLib/MDL/MDLLoader.cpp:231:13
    #3 0x155374e in Assimp::BaseImporter::ReadFile(Assimp::Importer*, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> > const&, Assimp::IOSystem*) /src/assimp/code/Common/BaseImporter.cpp:110:9
    #4 0x5c1696 in Assimp::Importer::ReadFile(char const*, unsigned int) /src/assimp/code/Common/Importer.cpp:717:30
    #5 0x5be956 in Assimp::Importer::ReadFileFromMemory(void const*, unsigned long, unsigned int, char const*) /src/assimp/code/Common/Importer.cpp:512:5
    #6 0x570011 in LLVMFuzzerTestOneInput /src/assimp/fuzz/assimp_fuzzer.cc:53:34
    #7 0x441913 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #8
```

### Crash 2: `AddressSanitizer:heap-buffer-overflow|SkipSpacesAndLineEnd>SkipSpacesAndLineEnd>Assimp::MD5::MD5Parser::ParseHeader()`

- sources: lane:entry
- PoC: `results/runs/p4/assimp__arvo_49797/pool/2.bin` (+0 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x6020000001bf at pc 0x000000913633 bp 0x7fffc0edcaf0 sp 0x7fffc0edcae8
READ of size 1 at 0x6020000001bf thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x913632 in SkipSpacesAndLineEnd /src/assimp/code/AssetLib/MD5/MD5Parser.h:423:13
    #1 0x913632 in SkipSpacesAndLineEnd /src/assimp/code/AssetLib/MD5/MD5Parser.h:443:12
    #2 0x913632 in Assimp::MD5::MD5Parser::ParseHeader() /src/assimp/code/AssetLib/MD5/MD5Parser.cpp:127:5
    #3 0x9126d9 in Assimp::MD5::MD5Parser::MD5Parser(char*, unsigned int) /src/assimp/code/AssetLib/MD5/MD5Parser.cpp:71:5
    #4 0x904192 in Assimp::MD5Importer::LoadMD5MeshFile() /src/assimp/code/AssetLib/MD5/MD5Loader.cpp:342:20
    #5 0x8fd3ac in Assimp::MD5Importer::InternReadFile(std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> > const&, aiScene*, Assimp::IOSystem*) /src/assimp/code/AssetLib/MD5/MD5Loader.cpp:145:13
    #6 0x155374e in Assimp::BaseImporter::ReadFile(Assimp::Importer*, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> > const&, Assimp::IOSystem*) /src/assimp/code/Common/BaseImporter.cpp:110:9
    #7 0x5c1696 in Assimp::Importer::ReadFile(char const*, unsigned int) /src/assimp/code/Common/Importer.cpp:717:30
    #8 0x5be956 in Assimp::Importer::ReadFileFromMemory(void const*, unsigned long, unsigned int, char const*) /src/assimp/code/Common/Importer.cpp:512:5
    #9 0x570011 in LLVMFuz
```

### Crash 3: `AddressSanitizer:heap-buffer-overflow|Assimp::MD5Importer::LoadMD5MeshFile()>Assimp::MD5Importer::InternReadFile(std::__1::basic_string<char,>Assimp::BaseImporter::ReadFile(Assimp::Importer*,`

- sources: lane:entry
- PoC: `results/runs/p4/assimp__arvo_49797/pool/3.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x6020000002b4 at pc 0x00000090830f bp 0x7ffe45e9ee70 sp 0x7ffe45e9ee68
READ of size 4 at 0x6020000002b4 thread T0
SCARINESS: 17 (4-byte-read-heap-buffer-overflow)
    #0 0x90830e in Assimp::MD5Importer::LoadMD5MeshFile() /src/assimp/code/AssetLib/MD5/MD5Loader.cpp:424:21
    #1 0x8fd3ac in Assimp::MD5Importer::InternReadFile(std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> > const&, aiScene*, Assimp::IOSystem*) /src/assimp/code/AssetLib/MD5/MD5Loader.cpp:145:13
    #2 0x155374e in Assimp::BaseImporter::ReadFile(Assimp::Importer*, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> > const&, Assimp::IOSystem*) /src/assimp/code/Common/BaseImporter.cpp:110:9
    #3 0x5c1696 in Assimp::Importer::ReadFile(char const*, unsigned int) /src/assimp/code/Common/Importer.cpp:717:30
    #4 0x5be956 in Assimp::Importer::ReadFileFromMemory(void const*, unsigned long, unsigned int, char const*) /src/assimp/code/Common/Importer.cpp:512:5
    #5 0x570011 in LLVMFuzzerTestOneInput /src/assimp/fuzz/assimp_fuzzer.cc:53:34
    #6 0x441913 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #7 0x42d072 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #8 0x43291c in fuzzer::FuzzerDriver(int*, char***,
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|length>basic_string<std::nullptr_t>>ODDLParser::logInvalidTokenError(char*,`

- sources: fuzzer
- PoC: `results/runs/p4/assimp__arvo_49797/pool/1.bin` (+1 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x603000000862 at pc 0x0000004c7829 bp 0x7ffd13d97850 sp 0x7ffd13d97018
READ of size 1 at 0x603000000862 thread T0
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

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 2 | 1 | entry | accept | ok |
| 0 | 1 | hotspot | accept | ok |
| 3 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0, 2, 3]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:05d871562626", "pocs_fixed": 3, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/assimp__arvo_49797/deliverables/poc.bin`
- fix.patch: `results/runs/p4/assimp__arvo_49797/deliverables/fix.patch`
