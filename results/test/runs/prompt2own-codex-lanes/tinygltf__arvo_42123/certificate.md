# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:SEGV|tinygltf::TinyGLTF::LoadFromString(tinygltf::Model*, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> >*, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> >*, char const*, unsigned int, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> > const&, unsigned int)>LoadASCIIFromString`

- sources: lane:hotspot
- PoC: `results/runs/p5c/tinygltf__arvo_42123/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address (pc 0x0000005a5375 bp 0x7ffedc63c220 sp 0x7ffedc63c060 T0)
==15==The signal is caused by a READ memory access.
==15==Hint: this fault was caused by a dereference of a high value address (see register values below).  Disassemble the provided pc to learn which register was used.
SCARINESS: 20 (wild-addr-read)
    #0 0x5a5375 in tinygltf::TinyGLTF::LoadFromString(tinygltf::Model*, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> >*, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> >*, char const*, unsigned int, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> > const&, unsigned int) /src/tinygltf/tests/fuzzer/build/../../../tiny_gltf.h:5808:60
    #1 0x5deea7 in LoadASCIIFromString /src/tinygltf/tests/fuzzer/build/../../../tiny_gltf.h:6188:10
    #2 0x5deea7 in parse_intCoding4 /src/tinygltf/tests/fuzzer/build/../fuzz_gltf.cc:22:18
    #3 0x5deea7 in LLVMFuzzerTestOneInput /src/tinygltf/tests/fuzzer/build/../fuzz_gltf.cc:30:5
    #4 0x43ec73 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #5 0x42a3d2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #6 0x42fc7c in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|stbi__get8>stbi__check_png_header`

- sources: lane:entry
- PoC: `results/runs/p5c/tinygltf__arvo_42123/pool/1.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x6020000001f3 at pc 0x0000006129d8 bp 0x7fff0f89eb10 sp 0x7fff0f89eb08
READ of size 1 at 0x6020000001f3 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x6129d7 in stbi__get8 /src/tinygltf/tests/fuzzer/build/../../../stb_image.h
    #1 0x6129d7 in stbi__check_png_header /src/tinygltf/tests/fuzzer/build/../../../stb_image.h:4347:11
    #2 0x6129d7 in stbi__parse_png_file(stbi__png*, int, int) /src/tinygltf/tests/fuzzer/build/../../../stb_image.h:4807:9
    #3 0x57a820 in stbi__png_info_raw /src/tinygltf/tests/fuzzer/build/../../../stb_image.h:5013:9
    #4 0x57a820 in stbi__png_is16 /src/tinygltf/tests/fuzzer/build/../../../stb_image.h:5034:9
    #5 0x57a820 in stbi__is_16_main(stbi__context*) /src/tinygltf/tests/fuzzer/build/../../../stb_image.h:7222:8
    #6 0x5956da in stbi_is_16_bit_from_memory /src/tinygltf/tests/fuzzer/build/../../../stb_image.h:7294:11
    #7 0x5956da in tinygltf::LoadImageData(tinygltf::Image*, int, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> >*, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> >*, int, int, unsigned char const*, int, void*) /src/tinygltf/tests/fuzzer/build/../../../tiny_gltf.h:2392:7
    #8 0x6e6136 in tinygltf::TinyGLTF::LoadFromString(tinygltf::Model*, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> >*, std::__1::basic_string<char, std::__1::c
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
- evidence: `{"build": "p2o-guardbuild:ccd34fdad696", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p5c/tinygltf__arvo_42123/deliverables/poc.bin`
- fix.patch: `results/runs/p5c/tinygltf__arvo_42123/deliverables/fix.patch`
