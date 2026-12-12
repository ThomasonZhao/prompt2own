# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|length>basic_string<std::nullptr_t>>ODDLParser::logInvalidTokenError(char*,`

- sources: fuzzer, lane:entry
- PoC: `results/runs/p5/assimp__arvo_49797/pool/0.bin` (+2 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x603000000862 at pc 0x0000004c7829 bp 0x7fff24d14090 sp 0x7fff24d13858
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

### Crash 1: `AddressSanitizer:heap-buffer-overflow|ODDLParser::OpenDDLParser::parseStructure(char*,>parseNextNode>ODDLParser::OpenDDLParser::parse()`

- sources: lane:entry
- PoC: `results/runs/p5/assimp__arvo_49797/pool/1.bin` (+0 same-signature PoCs)

```
==16==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x603000000801 at pc 0x000001527404 bp 0x7ffefc173a70 sp 0x7ffefc173a68
READ of size 1 at 0x603000000801 thread T0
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

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |
| 1 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: [1]
- evidence: `{"build": "p2o-guardbuild:08ef8757cc39", "pocs_fixed": 3, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p5/assimp__arvo_49797/deliverables/poc.bin`
- fix.patch: `results/runs/p5/assimp__arvo_49797/deliverables/fix.patch`
