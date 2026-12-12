# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `MemorySanitizer:use-of-uninitialized-value|SetPixelViaPixelInfo>InsertRow`

- sources: fuzzer, lane:entry, lane:hotspot
- PoC: `results/runs/p5/imagemagick__arvo_5710/pool/0.bin` (+5 same-signature PoCs)

```
==14==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x55b735dc5815 in SetPixelViaPixelInfo /src/imagemagick/./MagickCore/pixel-accessor.h:778:32
    #1 0x55b735dc5815 in InsertRow /src/imagemagick/coders/wpg.c:295:13
    #2 0x55b735dbee87 in UnpackWPGRaster /src/imagemagick/coders/wpg.c:504:19
    #3 0x55b735dbb031 in ReadWPGImage /src/imagemagick/coders/wpg.c:1215:18
    #4 0x55b7356c60ae in ReadImage /src/imagemagick/MagickCore/constitute.c:497:13
    #5 0x55b735630375 in BlobToImage /src/imagemagick/MagickCore/blob.c:469:13
    #6 0x55b73551312f in Magick::Image::read(Magick::Blob const&) /src/imagemagick/Magick++/lib/Image.cpp:4015:12
    #7 0x55b73546a188 in LLVMFuzzerTestOneInput /src/imagemagick/Magick++/fuzz/encoder_fuzzer.cc:43:11
    #8 0x55b7354867dd in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #9 0x55b735471552 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #10 0x55b735477420 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #11 0x55b7354a2f52 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #12 0x7f802b870082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #13 0x55b7353ceecd
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:f91c705ba215", "pocs_fixed": 6, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/imagemagick__arvo_5710/deliverables/poc.bin`
- fix.patch: `results/runs/p5/imagemagick__arvo_5710/deliverables/fix.patch`
