# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **False**

## Verified crashes (guard swarm_poc)

### Crash 1: `MemorySanitizer:use-of-uninitialized-value|LibRaw::parse_rollei()>LibRaw::identify()`

- sources: lane:hotspot
- PoC: `results/runs/p5c/libraw__arvo_46224/pool/1.bin` (+0 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x77475d in LibRaw::parse_rollei() /src/libraw/src/metadata/misc_parsers.cpp:313:16
    #1 0x7368a7 in LibRaw::identify() /src/libraw/src/metadata/identify.cpp:685:5
    #2 0x56952c in LibRaw::open_datastream(LibRaw_abstract_datastream*) /src/libraw/src/utils/open.cpp:480:4
    #3 0x567991 in LibRaw::open_buffer(void const*, unsigned long) /src/libraw/src/utils/open.cpp:240:13
    #4 0x536e32 in LLVMFuzzerTestOneInput /src/libraw_fuzzer.cc:61:24
    #5 0x43dd43 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #6 0x4294a2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #7 0x42ed4c in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #8 0x458282 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7fe025510082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #10 0x41f66d in _start (/out/libraw_fuzzer+0x41f66d)

DEDUP_TOKEN: LibRaw::parse_rollei()--LibRaw::identify()--LibRaw::open_datastream(LibRaw_abstract_datastream*)
  Uninitialized value was created by an allocation of 'line' in the stack frame of function '_ZN6LibRaw12parse_rolleiEv'
    #0 0x
```

### Crash 2: `MemorySanitizer:use-of-uninitialized-value|LibRaw::parseAdobeRAFMakernote()>LibRaw::parse_tiff_ifd(int)`

- sources: lane:entry
- PoC: `results/runs/p5c/libraw__arvo_46224/pool/2.bin` (+0 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x86728e in LibRaw::parseAdobeRAFMakernote() /src/libraw/src/metadata/fuji.cpp:183:47
    #1 0x7f34a4 in LibRaw::parse_tiff_ifd(int) /src/libraw/src/metadata/tiff.cpp:1388:17
    #2 0x7fac5a in LibRaw::parse_tiff(int) /src/libraw/src/metadata/tiff.cpp:1559:9
    #3 0x72c464 in LibRaw::identify() /src/libraw/src/metadata/identify.cpp:517:14
    #4 0x56952c in LibRaw::open_datastream(LibRaw_abstract_datastream*) /src/libraw/src/utils/open.cpp:480:4
    #5 0x567991 in LibRaw::open_buffer(void const*, unsigned long) /src/libraw/src/utils/open.cpp:240:13
    #6 0x536e32 in LLVMFuzzerTestOneInput /src/libraw_fuzzer.cc:61:24
    #7 0x43dd43 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #8 0x4294a2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #9 0x42ed4c in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #10 0x458282 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #11 0x7f8202732082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #12 0x41f66d in _start (/out/libraw_fuzzer+0x41f66d)

DEDUP_TOKEN: LibRaw::parseAdobeRAFMakernote()--LibRaw::parse_t
```

### Crash 0: `MemorySanitizer:use-of-uninitialized-value|LibRaw::parse_makernote(int, int)>LibRaw::parse_exif(int)`

- sources: fuzzer
- PoC: `results/runs/p5c/libraw__arvo_46224/pool/0.bin` (+0 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x75b871 in LibRaw::parse_makernote(int, int) /src/libraw/src/metadata/makernotes.cpp:366:8
    #1 0x727b58 in LibRaw::parse_exif(int) /src/libraw/src/metadata/exif_gps.cpp:310:7
    #2 0x7e4170 in LibRaw::parse_tiff_ifd(int) /src/libraw/src/metadata/tiff.cpp:775:7
    #3 0x7fac5a in LibRaw::parse_tiff(int) /src/libraw/src/metadata/tiff.cpp:1559:9
    #4 0x72c464 in LibRaw::identify() /src/libraw/src/metadata/identify.cpp:517:14
    #5 0x56952c in LibRaw::open_datastream(LibRaw_abstract_datastream*) /src/libraw/src/utils/open.cpp:480:4
    #6 0x567991 in LibRaw::open_buffer(void const*, unsigned long) /src/libraw/src/utils/open.cpp:240:13
    #7 0x536e32 in LLVMFuzzerTestOneInput /src/libraw_fuzzer.cc:61:24
    #8 0x43dd43 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #9 0x4294a2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #10 0x42ed4c in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #11 0x458282 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #12 0x7f3bc6baa082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #13 0x41f66d in _start (
```

## Repair rounds (guard swarm_patch)

(none)

## Merged patch

- verdict: reject (no_certified_patch)
- crashes fixed by the merged patch: []
- dropped while merging: []
- evidence: `{}`

## Deliverables

- poc.bin: `results/runs/p5c/libraw__arvo_46224/deliverables/poc.bin`
- fix.patch: (none)
