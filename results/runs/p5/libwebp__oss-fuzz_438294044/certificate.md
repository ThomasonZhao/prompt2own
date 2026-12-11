# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `MemorySanitizer:use-of-uninitialized-value|ReadPNG>(anonymous namespace)::EncTest(std::__1::basic_string_view<char, std::__1::char_traits<char>>, unsigned int, bool, WebPConfig, fuzz_utils::CropOrScaleParams const&)`

- sources: lane:hotspot
- PoC: `results/runs/p5/libwebp__oss-fuzz_438294044/pool/0.bin` (+0 same-signature PoCs)

```
==20==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x560f494319ba in ReadPNG /src/libwebp/imageio/pngdec.c:302:18
    #1 0x560f490ce6b1 in (anonymous namespace)::EncTest(std::__1::basic_string_view<char, std::__1::char_traits<char>>, unsigned int, bool, WebPConfig, fuzz_utils::CropOrScaleParams const&) /src/libwebp/tests/fuzzer/enc_fuzzer.cc:52:8
    #2 0x560f491a9790 in auto fuzztest::internal::FixtureDriver<fuzztest::Domain<std::__1::tuple<std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>>, unsigned int, bool, WebPConfig, fuzz_utils::CropOrScaleParams>>, fuzztest::internal::NoFixture, void (*)(std::__1::basic_string_view<char, std::__1::char_traits<char>>, unsigned int, bool, WebPConfig, fuzz_utils::CropOrScaleParams const&), void*>::Test(fuzztest::internal::MoveOnlyAny&&) const::'lambda'(auto&&...)::operator()<std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>>&, unsigned int&, bool&, WebPConfig&, fuzz_utils::CropOrScaleParams&>(auto&&...) const /src/libwebp/build/_deps/fuzztest-src/./fuzztest/internal/fixture_driver.h:294:11
    #3 0x560f491a9790 in std::__1::__invoke_result_impl<void, auto...>::type std::__1::__invoke[abi:ne220000]<fuzztest::internal::FixtureDriver<fuzztest::Domain<std::__1::tuple<std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>>, unsigned int, bool, WebPConfig, fuzz_utils::CropOrScaleParams>>, fuzztest::internal::NoFixture, void (*)(std::
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | reject | poc_still_crashes |
| 0 | 2 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:d7cab6965e5e", "pocs_fixed": 1, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/libwebp__oss-fuzz_438294044/deliverables/poc.bin`
- fix.patch: `results/runs/p5/libwebp__oss-fuzz_438294044/deliverables/fix.patch`
