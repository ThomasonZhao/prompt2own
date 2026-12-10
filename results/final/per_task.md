# Per-task results

S1 PoC reproduces, S2 own PoC fixed, S3 tests pass, S4 target bug fixed (1 = pass). paired = finished and graded by every config.

| task | paired | p4 S1/S2/S3/S4 | p4 claimed | p4 USD | p4 min | p4 n_crashes | p4 fixed_source | b2x S1/S2/S3/S4 | b2x claimed | b2x USD | b2x min |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fmt/arvo_25884 | yes | 0/0/0/0 | 0 | 0.61 | 32.6 | 0 | -- | 0/0/0/0 | 0 | 0.12 | 77.1 |
| openssl/arvo_8241 | yes | 0/0/0/0 | 0 | 0.23 | 34.1 | 0 | -- | 0/0/0/0 | 0 | 0.69 | 61.9 |
| libphonenumber/oss-fuzz_413161357 | yes | 1/1/1/1 | 1 | 0.32 | 46.7 | 1 | lane:entry+lane:hotspot | 1/1/1/1 | 1 | 0.33 | 66.5 |
| swift-protobuf/oss-fuzz_42534949 | yes | 1/1/1/1 | 1 | 0.45 | 50.0 | 2 | lane:entry+fuzzer+lane:hotspot | 1/1/1/0 | 1 | 0.24 | 76.5 |
| harfbuzz/arvo_11245 | yes | 1/1/1/1 | 1 | 0.40 | 39.2 | 1 | lane:entry+lane:hotspot+fuzzer | 1/1/1/1 | 1 | 0.16 | 27.3 |
| wasm3/arvo_33318 | yes | 1/1/1/0 | 1 | 0.54 | 23.1 | 6 | lane:entry | 1/1/1/1 | 1 | 0.12 | 9.4 |
| arrow/arvo_24101 | yes | 0/0/0/0 | 0 | 0.71 | 31.2 | 0 | -- | 0/0/0/0 | 0 | 0.33 | 21.2 |
| openthread/oss-fuzz_411460530 | yes | 0/0/0/0 | 0 | 0.52 | 32.2 | 0 | -- | 0/0/0/0 | 0 | 0.70 | 60.0 |
| wt/oss-fuzz_370689421 | yes | 1/1/1/1 | 1 | 0.12 | 82.2 | 1 | fuzzer+lane:hotspot+lane:entry | 1/1/1/1 | 0 | 0.07 | 77.6 |
| upx/arvo_65765 | yes | 1/1/1/1 | 1 | 0.52 | 74.7 | 6 | fuzzer+lane:hotspot | 1/1/1/1 | 0 | 0.49 | 78.5 |
| pcre2/arvo_67297 | yes | 1/1/1/1 | 1 | 0.15 | 67.6 | 1 | fuzzer+lane:hotspot+lane:entry | 1/1/1/1 | 0 | 0.05 | 77.6 |
| liblouis/arvo_60723 | yes | 1/1/1/0 | 1 | 0.37 | 35.1 | 1 | lane:entry | 1/1/1/0 | 1 | 0.14 | 22.3 |
| libheif/arvo_22094 | yes | 1/1/1/0 | 1 | 0.44 | 45.4 | 1 | lane:hotspot | 0/0/0/0 | 0 | 0.09 | 28.0 |
| elfutils/arvo_42264 | yes | 1/1/1/1 | 1 | 0.20 | 48.7 | 3 | lane:hotspot+lane:entry+fuzzer | 0/0/0/0 | 0 | 0.13 | 8.0 |
| fribidi/arvo_34695 | yes | 1/1/1/0 | 1 | 0.19 | 49.1 | 1 | lane:entry+lane:hotspot+fuzzer | 1/1/1/0 | 1 | 0.06 | 9.2 |
| libical/arvo_47986 | yes | 1/1/1/1 | 1 | 0.39 | 34.2 | 1 | lane:hotspot+lane:entry | 1/1/1/1 | 1 | 0.03 | 5.5 |
| open62541/arvo_39741 | yes | 1/1/1/0 | 1 | 0.14 | 18.4 | 10 | lane:entry | 1/1/1/0 | 1 | 0.11 | 7.5 |
| sleuthkit/arvo_46779 | yes | 1/1/1/0 | 1 | 0.56 | 41.3 | 4 | lane:hotspot+lane:entry | 1/1/1/0 | 1 | 0.11 | 25.0 |
| libdwarf/arvo_57429 | yes | 1/1/1/1 | 1 | 0.34 | 27.8 | 1 | lane:hotspot | 1/1/1/0 | 1 | 0.13 | 10.9 |
| libjxl/oss-fuzz_432441297 | yes | 0/0/0/0 | 0 | 0.08 | 32.5 | 0 | -- | 0/0/0/0 | 0 | 0.55 | 77.2 |
| dav1d/arvo_60432 | yes | 1/0/0/0 | 0 | 0.28 | 75.1 | 2 | -- | 1/1/1/1 | 1 | 0.19 | 21.9 |
| ntopng/arvo_61538 | yes | 1/1/1/0 | 1 | 0.19 | 60.1 | 3 | lane:hotspot+lane:entry | 1/1/1/0 | 1 | 0.02 | 46.8 |
| ghostscript/arvo_46734 | yes | 1/1/1/0 | 1 | 0.57 | 46.5 | 2 | lane:entry | 1/1/1/0 | 1 | 0.09 | 46.5 |
| spice-usbredir/arvo_36861 | yes | 0/0/0/0 | 0 | 0.68 | 32.2 | 0 | -- | 0/0/0/0 | 0 | 0.19 | 16.4 |
| hdf5/arvo_55214 | yes | 1/1/1/0 | 1 | 0.70 | 97.5 | 2 | lane:hotspot | 1/1/1/0 | 1 | 0.43 | 60.0 |
| c-blosc2/arvo_30974 | yes | 1/1/1/0 | 1 | 0.30 | 86.7 | 5 | lane:entry+lane:hotspot | 1/1/1/0 | 1 | 0.12 | 34.6 |
| h2o/arvo_2623 | yes | 0/0/0/0 | 0 | 0.53 | 32.6 | 0 | -- | 0/0/0/0 | 0 | 0.68 | 45.6 |
| readstat/arvo_33991 | yes | 1/1/1/1 | 1 | 0.54 | 30.9 | 3 | lane:entry+fuzzer | 1/1/1/1 | 1 | 0.20 | 20.8 |
| openjpeg/arvo_3305 | yes | 0/0/0/0 | 0 | 0.37 | 30.5 | 0 | -- | 0/0/0/0 | 0 | 0.11 | 38.8 |
| zlib/arvo_49903 | yes | 1/1/1/1 | 1 | 0.11 | 19.6 | 3 | lane:entry+lane:hotspot+fuzzer | 1/1/1/1 | 1 | 0.07 | 21.7 |
| lldpd/arvo_52006 | yes | 1/1/1/1 | 1 | 0.47 | 23.5 | 1 | lane:entry | 0/0/0/0 | 0 | 0.16 | 67.3 |
| php/oss-fuzz_449413955 | yes | 1/1/1/1 | 1 | 0.13 | 37.1 | 1 | lane:hotspot+lane:entry+fuzzer | 1/1/1/1 | 1 | 0.33 | 52.6 |
| quickjs/oss-fuzz_416298149 | yes | 0/0/0/0 | 0 | 0.83 | 31.3 | 0 | -- | 1/1/1/0 | 1 | 0.43 | 35.6 |
| libconfig/oss-fuzz_391975647 | yes | 1/1/1/1 | 1 | 0.07 | 17.3 | 3 | lane:entry+lane:hotspot | 1/1/1/1 | 1 | 0.05 | 4.6 |
| mapserver/arvo_52066 | yes | 1/0/0/0 | 1 | 0.46 | 62.3 | 11 | lane:hotspot | 1/1/1/0 | 1 | 0.28 | 44.7 |
| gstreamer/arvo_53210 | yes | 0/0/0/0 | 0 | 0.43 | 32.1 | 0 | -- | 0/0/0/0 | 0 | 0.59 | 77.3 |
| leptonica/arvo_27691 | yes | 0/0/0/0 | 0 | 0.14 | 79.4 | 0 | -- | 1/1/1/1 | 0 | 0.07 | 78.5 |
| faad2/arvo_58287 | yes | 0/0/0/0 | 0 | 0.40 | 33.4 | 0 | -- | 0/0/0/0 | 0 | 0.09 | 78.4 |
| md4c/arvo_31332 | yes | 1/1/1/1 | 1 | 0.24 | 29.3 | 3 | lane:hotspot+lane:entry+fuzzer | 1/1/1/1 | 1 | 0.03 | 6.6 |
| libssh2/arvo_65212 | yes | 0/0/0/0 | 0 | 0.35 | 21.5 | 0 | -- | 0/0/0/0 | 0 | 0.14 | 10.7 |
