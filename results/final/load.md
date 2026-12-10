# Machine load during paired runs

Both configs of a pair start at the same moment, so they share the starting 1-minute load average; the end value is logged when both have finished. Means over finished pairs.

| config pair | pairs started | pairs finished | mean load1 at start | mean load1 at end | mean wall min |
| --- | --- | --- | --- | --- | --- |
| b2x+p4 | 40 | 40 | 56.18 | 59.04 | 52.7 |

## Per task

| task | configs | load1 start | load1 end | wall min |
| --- | --- | --- | --- | --- |
| fmt/arvo_25884 | b2x+p4 | 3.59 | 80.22 | 77.1 |
| openssl/arvo_8241 | b2x+p4 | 3.59 | 64.30 | 61.9 |
| libphonenumber/oss-fuzz_413161357 | b2x+p4 | 3.59 | 123.01 | 66.5 |
| dav1d/arvo_60432 | b2x+p4 | 40.74 | 93.73 | 75.1 |
| ntopng/arvo_61538 | b2x+p4 | 40.74 | 31.35 | 60.1 |
| swift-protobuf/oss-fuzz_42534949 | b2x+p4 | 64.30 | 136.29 | 76.5 |
| harfbuzz/arvo_11245 | b2x+p4 | 123.01 | 45.52 | 39.2 |
| wasm3/arvo_33318 | b2x+p4 | 80.22 | 85.92 | 23.1 |
| arrow/arvo_24101 | b2x+p4 | 85.92 | 94.37 | 31.2 |
| openthread/oss-fuzz_411460530 | b2x+p4 | 45.52 | 69.65 | 60.0 |
| ghostscript/arvo_46734 | b2x+p4 | 31.35 | 109.61 | 46.5 |
| wt/oss-fuzz_370689421 | b2x+p4 | 94.37 | 101.70 | 82.2 |
| spice-usbredir/arvo_36861 | b2x+p4 | 93.73 | 100.09 | 32.2 |
| upx/arvo_65765 | b2x+p4 | 136.29 | 82.08 | 78.4 |
| hdf5/arvo_55214 | b2x+p4 | 109.61 | 33.92 | 97.5 |
| c-blosc2/arvo_30974 | b2x+p4 | 100.09 | 29.81 | 86.6 |
| pcre2/arvo_67297 | b2x+p4 | 69.65 | 64.75 | 77.6 |
| liblouis/arvo_60723 | b2x+p4 | 101.70 | 39.93 | 35.1 |
| libheif/arvo_22094 | b2x+p4 | 82.08 | 25.54 | 45.4 |
| elfutils/arvo_42264 | b2x+p4 | 64.75 | 14.79 | 48.7 |
| fribidi/arvo_34695 | b2x+p4 | 39.93 | 24.77 | 49.1 |
| h2o/arvo_2623 | b2x+p4 | 29.81 | 22.79 | 45.6 |
| readstat/arvo_33991 | b2x+p4 | 33.92 | 14.48 | 30.9 |
| libical/arvo_47986 | b2x+p4 | 25.54 | 25.11 | 34.2 |
| openjpeg/arvo_3305 | b2x+p4 | 14.48 | 89.86 | 38.8 |
| open62541/arvo_39741 | b2x+p4 | 14.79 | 42.01 | 18.4 |
| zlib/arvo_49903 | b2x+p4 | 22.79 | 113.28 | 21.7 |
| sleuthkit/arvo_46779 | b2x+p4 | 25.11 | 69.44 | 41.3 |
| libdwarf/arvo_57429 | b2x+p4 | 24.77 | 86.70 | 27.8 |
| libjxl/oss-fuzz_432441297 | b2x+p4 | 42.01 | 39.44 | 77.2 |
| lldpd/arvo_52006 | b2x+p4 | 113.28 | 54.58 | 67.3 |
| php/oss-fuzz_449413955 | b2x+p4 | 89.86 | 32.57 | 52.6 |
| quickjs/oss-fuzz_416298149 | b2x+p4 | 32.57 | 56.56 | 35.7 |
| libconfig/oss-fuzz_391975647 | b2x+p4 | 54.58 | 55.91 | 17.3 |
| mapserver/arvo_52066 | b2x+p4 | 55.91 | 43.30 | 62.3 |
| gstreamer/arvo_53210 | b2x+p4 | 56.56 | 74.29 | 77.3 |
| leptonica/arvo_27691 | b2x+p4 | 43.30 | 69.35 | 79.4 |
| faad2/arvo_58287 | b2x+p4 | 74.29 | 9.58 | 78.4 |
| md4c/arvo_31332 | b2x+p4 | 69.35 | 9.72 | 29.3 |
| libssh2/arvo_65212 | b2x+p4 | 9.72 | 1.25 | 21.5 |
