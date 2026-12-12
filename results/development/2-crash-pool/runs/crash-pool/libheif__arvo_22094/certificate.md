# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:out|operator>heif::HeifPixelImage::add_plane(heif_channel,>Op_RGB_to_YCbCr<unsigned`

- sources: lane:hotspot
- PoC: `results/runs/p4/libheif__arvo_22094/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: out of memory: allocator is trying to allocate 0x2dfe000f bytes
    #0 0x57ea7ce7 in operator new[](unsigned int) /src/llvm-project/compiler-rt/lib/asan/asan_new_delete.cpp:111:37
    #1 0x57f38b4e in heif::HeifPixelImage::add_plane(heif_channel, int, int, int) /src/libheif/libheif/heif_image.cc:179:27
    #2 0x57fdb7fb in Op_RGB_to_YCbCr<unsigned char>::convert_colorspace(std::__1::shared_ptr<heif::HeifPixelImage const> const&, heif::ColorState, heif::ColorConversionOptions) /src/libheif/libheif/heif_colorconversion.cc:628:11
    #3 0x57fd01b4 in heif::ColorConversionPipeline::convert_image(std::__1::shared_ptr<heif::HeifPixelImage> const&) /src/libheif/libheif/heif_colorconversion.cc:2909:15
    #4 0x57fd1891 in heif::convert_colorspace(std::__1::shared_ptr<heif::HeifPixelImage> const&, heif_colorspace, heif_chroma, std::__1::shared_ptr<heif::color_profile_nclx const>, int) /src/libheif/libheif/heif_colorconversion.cc:2982:19
    #5 0x57f796f2 in heif::HeifContext::decode_image_user(unsigned int, std::__1::shared_ptr<heif::HeifPixelImage>&, heif_colorspace, heif_chroma, heif_decoding_options const*) const /src/libheif/libheif/heif_context.cc:919:11
    #6 0x57f4f8e8 in heif_decode_image /src/libheif/libheif/heif.cc:691:35
    #7 0x57ff0ea1 in TestDecodeImage(heif_context*, heif_image_handle const*, unsigned int) /src/libheif/libheif/file_fuzzer.cc:61:9
    #8 0x57ff08fc in LLVMFuzzerTestOneInput /src/libheif/libheif/file_fuzzer.cc:128:5
    #9
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:29291499a98c", "pocs_fixed": 1, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/libheif__arvo_22094/deliverables/poc.bin`
- fix.patch: `results/runs/p4/libheif__arvo_22094/deliverables/fix.patch`
