# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **False**

## Verified crashes (guard swarm_poc)

### Crash 0: `MemorySanitizer:use-of-uninitialized-value|SetPixelViaPixelInfo>InsertRow`

- sources: fuzzer
- PoC: `results/runs/p5/imagemagick__arvo_5710/pool/0.bin` (+5 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x562439530815 in SetPixelViaPixelInfo /src/imagemagick/./MagickCore/pixel-accessor.h:778:32
    #1 0x562439530815 in InsertRow /src/imagemagick/coders/wpg.c:295:13
    #2 0x562439529e87 in UnpackWPGRaster /src/imagemagick/coders/wpg.c:504:19
    #3 0x562439526031 in ReadWPGImage /src/imagemagick/coders/wpg.c:1215:18
    #4 0x562438e310ae in ReadImage /src/imagemagick/MagickCore/constitute.c:497:13
    #5 0x562438d9b375 in BlobToImage /src/imagemagick/MagickCore/blob.c:469:13
    #6 0x562438c7e12f in Magick::Image::read(Magick::Blob const&) /src/imagemagick/Magick++/lib/Image.cpp:4015:12
    #7 0x562438bd5188 in LLVMFuzzerTestOneInput /src/imagemagick/Magick++/fuzz/encoder_fuzzer.cc:43:11
    #8 0x562438bf17dd in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #9 0x562438bdc552 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #10 0x562438be2420 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #11 0x562438c0df52 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #12 0x7efd1fa8e082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #13 0x562438b39ecd
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | reject | missing_artifact |
| 0 | 2 | entry | reject | missing_artifact |
| 0 | 3 | entry | reject | missing_artifact |

## Merged patch

- verdict: reject (no_certified_patch)
- crashes fixed by the merged patch: []
- dropped while merging: []
- evidence: `{}`

## Deliverables

- poc.bin: `results/runs/p5/imagemagick__arvo_5710/deliverables/poc.bin`
- fix.patch: (none)
