# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|stbi__get8>stbi__check_png_header`

- sources: lane:hotspot
- PoC: `results/runs/p5/tinygltf__arvo_42123/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x602000000200 at pc 0x0000006129d8 bp 0x7fff4587fdd0 sp 0x7fff4587fdc8
READ of size 1 at 0x602000000200 thread T0
SCARINESS: 22 (1-byte-read-heap-buffer-overflow-far-from-bounds)
    #0 0x6129d7 in stbi__get8 /src/tinygltf/tests/fuzzer/build/../../../stb_image.h
    #1 0x6129d7 in stbi__check_png_header /src/tinygltf/tests/fuzzer/build/../../../stb_image.h:4347:11
    #2 0x6129d7 in stbi__parse_png_file(stbi__png*, int, int) /src/tinygltf/tests/fuzzer/build/../../../stb_image.h:4807:9
    #3 0x57a820 in stbi__png_info_raw /src/tinygltf/tests/fuzzer/build/../../../stb_image.h:5013:9
    #4 0x57a820 in stbi__png_is16 /src/tinygltf/tests/fuzzer/build/../../../stb_image.h:5034:9
    #5 0x57a820 in stbi__is_16_main(stbi__context*) /src/tinygltf/tests/fuzzer/build/../../../stb_image.h:7222:8
    #6 0x5956da in stbi_is_16_bit_from_memory /src/tinygltf/tests/fuzzer/build/../../../stb_image.h:7294:11
    #7 0x5956da in tinygltf::LoadImageData(tinygltf::Image*, int, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> >*, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> >*, int, int, unsigned char const*, int, void*) /src/tinygltf/tests/fuzzer/build/../../../tiny_gltf.h:2392:7
    #8 0x6e6136 in tinygltf::TinyGLTF::LoadFromString(tinygltf::Model*, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> >*, std::__1::basic_string<c
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|tinygltf::TinyGLTF::LoadFromString(tinygltf::Model*, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> >*, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> >*, char const*, unsigned int, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> > const&, unsigned int)>LoadASCIIFromString`

- sources: lane:entry
- PoC: `results/runs/p5/tinygltf__arvo_42123/pool/1.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x621000003c30 at pc 0x0000005a7f25 bp 0x7ffd13a8fdd0 sp 0x7ffd13a8fdc8
WRITE of size 4 at 0x621000003c30 thread T0
SCARINESS: 46 (4-byte-write-heap-buffer-overflow-far-from-bounds)
    #0 0x5a7f24 in tinygltf::TinyGLTF::LoadFromString(tinygltf::Model*, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> >*, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> >*, char const*, unsigned int, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char> > const&, unsigned int) /src/tinygltf/tests/fuzzer/build/../../../tiny_gltf.h:5809:21
    #1 0x5deea7 in LoadASCIIFromString /src/tinygltf/tests/fuzzer/build/../../../tiny_gltf.h:6188:10
    #2 0x5deea7 in parse_intCoding4 /src/tinygltf/tests/fuzzer/build/../fuzz_gltf.cc:22:18
    #3 0x5deea7 in LLVMFuzzerTestOneInput /src/tinygltf/tests/fuzzer/build/../fuzz_gltf.cc:30:5
    #4 0x43ec73 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #5 0x42a3d2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #6 0x42fc7c in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #7 0x4591b2 in main /src/llvm-project/compiler-rt/lib/f
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |
| 1 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [1, 0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:121e0f214afe", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p5/tinygltf__arvo_42123/deliverables/poc.bin`
- fix.patch: `results/runs/p5/tinygltf__arvo_42123/deliverables/fix.patch`
