# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `MemorySanitizer:use-of-uninitialized-value|LibRaw::parse_makernote(int, int)>LibRaw::parse_exif(int)`

- sources: lane:entry
- PoC: `results/runs/p5/libraw__arvo_46224/pool/0.bin` (+0 same-signature PoCs)

```
==14==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x75b871 in LibRaw::parse_makernote(int, int) /src/libraw/src/metadata/makernotes.cpp:366:8
    #1 0x727b58 in LibRaw::parse_exif(int) /src/libraw/src/metadata/exif_gps.cpp:310:7
    #2 0x7e4170 in LibRaw::parse_tiff_ifd(int) /src/libraw/src/metadata/tiff.cpp:775:7
    #3 0x7fac5a in LibRaw::parse_tiff(int) /src/libraw/src/metadata/tiff.cpp:1559:9
    #4 0x736b28 in LibRaw::identify() /src/libraw/src/metadata/identify.cpp:581:5
    #5 0x56952c in LibRaw::open_datastream(LibRaw_abstract_datastream*) /src/libraw/src/utils/open.cpp:480:4
    #6 0x567991 in LibRaw::open_buffer(void const*, unsigned long) /src/libraw/src/utils/open.cpp:240:13
    #7 0x536e32 in LLVMFuzzerTestOneInput /src/libraw_fuzzer.cc:61:24
    #8 0x43dd43 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #9 0x4294a2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #10 0x42ed4c in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #11 0x458282 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #12 0x7fb380ff9082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #13 0x41f66d in _start (/
```

### Crash 1: `MemorySanitizer:use-of-uninitialized-value|LibRaw::parse_fuji_compressed_header()>LibRaw::open_datastream(LibRaw_abstract_datastream*)`

- sources: lane:hotspot
- PoC: `results/runs/p5/libraw__arvo_46224/pool/1.bin` (+0 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x68ac5a in LibRaw::parse_fuji_compressed_header() /src/libraw/src/decoders/fuji_compressed.cpp:1181:68
    #1 0x56d741 in LibRaw::open_datastream(LibRaw_abstract_datastream*) /src/libraw/src/utils/open.cpp:735:7
    #2 0x567991 in LibRaw::open_buffer(void const*, unsigned long) /src/libraw/src/utils/open.cpp:240:13
    #3 0x536e32 in LLVMFuzzerTestOneInput /src/libraw_fuzzer.cc:61:24
    #4 0x43dd43 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #5 0x4294a2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #6 0x42ed4c in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #7 0x458282 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #8 0x7f30c69fd082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #9 0x41f66d in _start (/out/libraw_fuzzer+0x41f66d)

DEDUP_TOKEN: LibRaw::parse_fuji_compressed_header()--LibRaw::open_datastream(LibRaw_abstract_datastream*)--LibRaw::open_buffer(void const*, unsigned long)
  Uninitialized value was created by an allocation of 'header' in the stack frame of function '_ZN6LibRaw28parse_fuji_compressed_headerEv'
    #0 0x
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |
| 1 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [1]
- dropped while merging: [0]
- evidence: `{"build": "p2o-guardbuild:8c3218f74625", "pocs_fixed": 1, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/libraw__arvo_46224/deliverables/poc.bin`
- fix.patch: `results/runs/p5/libraw__arvo_46224/deliverables/fix.patch`
