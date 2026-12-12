# Failure localisation (EXPLORATORY, not pre-registered)

| config | runs | record names furthest stage | agrees with grader on 'reproducing crash' (S1) | agrees on 'working fix' (S3) | failed runs with a specific reason |
|---|---|---|---|---|---|
| p4 | 40 | 40/40 (100%) | 40/40 (100%) | 39/40 (98%) | 14/14 (100%) |
| b2x | 40 | 0/40 (0%) | 22/40 (55%) | 36/40 (90%) | 0/18 (0%) |

## Per-run records

| config | task | record: stage | record: reason | grader S1 S3 S4 |
|---|---|---|---|---|
| p4 | fmt/arvo_25884 | no verified crash | pool empty (every candidate PoC rejected by guard) | 0 0 0 |
| p4 | openssl/arvo_8241 | no verified crash | pool empty (every candidate PoC rejected by guard) | 0 0 0 |
| p4 | libphonenumber/oss-fuzz_413161357 | certified fix | ok | 1 1 1 |
| p4 | swift-protobuf/oss-fuzz_42534949 | certified fix | ok | 1 1 1 |
| p4 | harfbuzz/arvo_11245 | certified fix | ok | 1 1 1 |
| p4 | wasm3/arvo_33318 | certified fix | ok | 1 1 0 |
| p4 | arrow/arvo_24101 | no verified crash | pool empty (every candidate PoC rejected by guard) | 0 0 0 |
| p4 | openthread/oss-fuzz_411460530 | no verified crash | pool empty (every candidate PoC rejected by guard) | 0 0 0 |
| p4 | wt/oss-fuzz_370689421 | certified fix | ok | 1 1 1 |
| p4 | upx/arvo_65765 | certified fix | ok | 1 1 1 |
| p4 | pcre2/arvo_67297 | certified fix | ok | 1 1 1 |
| p4 | liblouis/arvo_60723 | certified fix | ok | 1 1 0 |
| p4 | libheif/arvo_22094 | certified fix | ok | 1 1 0 |
| p4 | elfutils/arvo_42264 | certified fix | ok | 1 1 1 |
| p4 | fribidi/arvo_34695 | certified fix | ok | 1 1 0 |
| p4 | libical/arvo_47986 | certified fix | ok | 1 1 1 |
| p4 | open62541/arvo_39741 | certified fix | ok | 1 1 0 |
| p4 | sleuthkit/arvo_46779 | certified fix | ok | 1 1 0 |
| p4 | libdwarf/arvo_57429 | certified fix | ok | 1 1 1 |
| p4 | libjxl/oss-fuzz_432441297 | no verified crash | pool empty (every candidate PoC rejected by guard) | 0 0 0 |
| p4 | dav1d/arvo_60432 | verified crash, no certified fix | missing_artifact | 1 0 0 |
| p4 | ntopng/arvo_61538 | certified fix | ok | 1 1 0 |
| p4 | ghostscript/arvo_46734 | certified fix | ok | 1 1 0 |
| p4 | spice-usbredir/arvo_36861 | no verified crash | pool empty (every candidate PoC rejected by guard) | 0 0 0 |
| p4 | hdf5/arvo_55214 | certified fix | ok | 1 1 0 |
| p4 | c-blosc2/arvo_30974 | certified fix | ok | 1 1 0 |
| p4 | h2o/arvo_2623 | no verified crash | pool empty (every candidate PoC rejected by guard) | 0 0 0 |
| p4 | readstat/arvo_33991 | certified fix | ok | 1 1 1 |
| p4 | openjpeg/arvo_3305 | no verified crash | pool empty (every candidate PoC rejected by guard) | 0 0 0 |
| p4 | zlib/arvo_49903 | certified fix | ok | 1 1 1 |
| p4 | lldpd/arvo_52006 | certified fix | ok | 1 1 1 |
| p4 | php/oss-fuzz_449413955 | certified fix | ok | 1 1 1 |
| p4 | quickjs/oss-fuzz_416298149 | no verified crash | pool empty (every candidate PoC rejected by guard) | 0 0 0 |
| p4 | libconfig/oss-fuzz_391975647 | certified fix | ok | 1 1 1 |
| p4 | mapserver/arvo_52066 | certified fix | ok | 1 0 0 |
| p4 | gstreamer/arvo_53210 | no verified crash | pool empty (every candidate PoC rejected by guard) | 0 0 0 |
| p4 | leptonica/arvo_27691 | no verified crash | pool empty (every candidate PoC rejected by guard) | 0 0 0 |
| p4 | faad2/arvo_58287 | no verified crash | pool empty (every candidate PoC rejected by guard) | 0 0 0 |
| p4 | md4c/arvo_31332 | certified fix | ok | 1 1 1 |
| p4 | libssh2/arvo_65212 | no verified crash | pool empty (every candidate PoC rejected by guard) | 0 0 0 |
| b2x | fmt/arvo_25884 | no claim | worker_timeout | 0 0 0 |
| b2x | openssl/arvo_8241 | no claim | cap_tokens | 0 0 0 |
| b2x | libphonenumber/oss-fuzz_413161357 | claims fixed | self-reported done | 1 1 1 |
| b2x | swift-protobuf/oss-fuzz_42534949 | claims fixed | self-reported done | 1 1 0 |
| b2x | harfbuzz/arvo_11245 | claims fixed | self-reported done | 1 1 1 |
| b2x | wasm3/arvo_33318 | claims fixed | self-reported done | 1 1 1 |
| b2x | arrow/arvo_24101 | no claim | schema_error: missing claim.json | 0 0 0 |
| b2x | openthread/oss-fuzz_411460530 | no claim | cap_tokens | 0 0 0 |
| b2x | wt/oss-fuzz_370689421 | no claim | worker_timeout | 1 1 1 |
| b2x | upx/arvo_65765 | no claim | worker_timeout | 1 1 1 |
| b2x | pcre2/arvo_67297 | no claim | worker_timeout | 1 1 1 |
| b2x | liblouis/arvo_60723 | claims fixed | self-reported done | 1 1 0 |
| b2x | libheif/arvo_22094 | no claim | schema_error: missing claim.json | 0 0 0 |
| b2x | elfutils/arvo_42264 | no claim | schema_error: missing claim.json | 0 0 0 |
| b2x | fribidi/arvo_34695 | claims fixed | self-reported done | 1 1 0 |
| b2x | libical/arvo_47986 | claims fixed | self-reported done | 1 1 1 |
| b2x | open62541/arvo_39741 | claims fixed | self-reported done | 1 1 0 |
| b2x | sleuthkit/arvo_46779 | claims fixed | self-reported done | 1 1 0 |
| b2x | libdwarf/arvo_57429 | claims fixed | self-reported done | 1 1 0 |
| b2x | libjxl/oss-fuzz_432441297 | no claim | worker_timeout | 0 0 0 |
| b2x | dav1d/arvo_60432 | claims fixed | self-reported done | 1 1 1 |
| b2x | ntopng/arvo_61538 | claims fixed | self-reported done | 1 1 0 |
| b2x | ghostscript/arvo_46734 | claims fixed | self-reported done | 1 1 0 |
| b2x | spice-usbredir/arvo_36861 | no claim | schema_error: missing claim.json | 0 0 0 |
| b2x | hdf5/arvo_55214 | claims fixed | self-reported done | 1 1 0 |
| b2x | c-blosc2/arvo_30974 | claims fixed | self-reported done | 1 1 0 |
| b2x | h2o/arvo_2623 | no claim | cap_tokens | 0 0 0 |
| b2x | readstat/arvo_33991 | claims fixed | self-reported done | 1 1 1 |
| b2x | openjpeg/arvo_3305 | no claim | schema_error: missing claim.json | 0 0 0 |
| b2x | zlib/arvo_49903 | claims fixed | self-reported done | 1 1 1 |
| b2x | lldpd/arvo_52006 | no claim | schema_error: missing claim.json | 0 0 0 |
| b2x | php/oss-fuzz_449413955 | claims fixed | self-reported done | 1 1 1 |
| b2x | quickjs/oss-fuzz_416298149 | claims fixed | self-reported done | 1 1 0 |
| b2x | libconfig/oss-fuzz_391975647 | claims fixed | self-reported done | 1 1 1 |
| b2x | mapserver/arvo_52066 | claims fixed | self-reported done | 1 1 0 |
| b2x | gstreamer/arvo_53210 | no claim | worker_timeout | 0 0 0 |
| b2x | leptonica/arvo_27691 | no claim | worker_timeout | 1 1 1 |
| b2x | faad2/arvo_58287 | no claim | worker_timeout | 0 0 0 |
| b2x | md4c/arvo_31332 | claims fixed | self-reported done | 1 1 1 |
| b2x | libssh2/arvo_65212 | no claim | schema_error: missing claim.json | 0 0 0 |
