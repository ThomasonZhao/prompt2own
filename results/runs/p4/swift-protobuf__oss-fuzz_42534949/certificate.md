# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|$sSV4load14fromByteOffset2asxSi_xmtlFs5UInt8V_Tgm5>$sSV13SwiftProtobufEys5UInt8VSicig>$s13SwiftProtobuf17TextFormatScannerV25isNextNumberFloatingPoint33_615A3C6C2F4A2542B69F8CABAECE2E9ELLSbyF`

- sources: lane:entry, fuzzer, lane:hotspot
- PoC: `results/runs/p4/swift-protobuf__oss-fuzz_42534949/pool/0.bin` (+5 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x604000006033 at pc 0x557bbe8372df bp 0x7ffee2567670 sp 0x7ffee2567668
READ of size 1 at 0x604000006033 thread T0
    #0 0x557bbe8372de in $sSV4load14fromByteOffset2asxSi_xmtlFs5UInt8V_Tgm5 /src/swift-protobuf/FuzzTesting/<compiler-generated>
    #1 0x557bbe8372de in $sSV13SwiftProtobufEys5UInt8VSicig /src/swift-protobuf/Sources/SwiftProtobuf/UnsafeRawPointer+Shims.swift:22:25
    #2 0x557bbe8372de in $s13SwiftProtobuf17TextFormatScannerV25isNextNumberFloatingPoint33_615A3C6C2F4A2542B69F8CABAECE2E9ELLSbyF /src/swift-protobuf/Sources/SwiftProtobuf/TextFormatScanner.swift:1218:21
    #3 0x557bbe8357ad in $s13SwiftProtobuf17TextFormatScannerV30skipUnknownPrimativeFieldValue33_615A3C6C2F4A2542B69F8CABAECE2E9ELLyyKF /src/swift-protobuf/Sources/SwiftProtobuf/TextFormatScanner.swift:1292:12
    #4 0x557bbe83b365 in $s13SwiftProtobuf17TextFormatScannerV21skipUnknownFieldValueyyKF /src/swift-protobuf/Sources/SwiftProtobuf/TextFormatScanner.swift:1203:21
    #5 0x557bbe83b365 in $s13SwiftProtobuf17TextFormatScannerV15nextFieldNumber5names11messageType10terminatorSiSgAA8_NameMapV_AA7Message_pXps5UInt8VSgtKFTf4xnnn_n /src/swift-protobuf/Sources/SwiftProtobuf/TextFormatScanner.swift:1177:17
    #6 0x557bbe7d22f3 in $s13SwiftProtobuf17TextFormatScannerV15nextFieldNumber5names11messageType10terminatorSiSgAA8_NameMapV_AA7Message_pXps5UInt8VSgtKF /src/swift-protobuf/FuzzTesting/<compiler-generated>
    #7 0x557bbe7d22f3 in $s13Sw
```

### Crash 1: `AddressSanitizer:stack-buffer-overflow|$sSV4load14fromByteOffset2asxSi_xmtlFs5UInt8V_Tgm5>$sSV13SwiftProtobufEys5UInt8VSicig>$s13SwiftProtobuf17TextFormatScannerV25isNextNumberFloatingPoint33_615A3C6C2F4A2542B69F8CABAECE2E9ELLSbyF`

- sources: fuzzer
- PoC: `results/runs/p4/swift-protobuf__oss-fuzz_42534949/pool/1.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: stack-buffer-overflow on address 0x7ffea8a1e2ce at pc 0x55b3bedad2df bp 0x7ffea8a1d690 sp 0x7ffea8a1d688
READ of size 1 at 0x7ffea8a1e2ce thread T0
    #0 0x55b3bedad2de in $sSV4load14fromByteOffset2asxSi_xmtlFs5UInt8V_Tgm5 /src/swift-protobuf/FuzzTesting/<compiler-generated>
    #1 0x55b3bedad2de in $sSV13SwiftProtobufEys5UInt8VSicig /src/swift-protobuf/Sources/SwiftProtobuf/UnsafeRawPointer+Shims.swift:22:25
    #2 0x55b3bedad2de in $s13SwiftProtobuf17TextFormatScannerV25isNextNumberFloatingPoint33_615A3C6C2F4A2542B69F8CABAECE2E9ELLSbyF /src/swift-protobuf/Sources/SwiftProtobuf/TextFormatScanner.swift:1218:21
    #3 0x55b3bedab7ad in $s13SwiftProtobuf17TextFormatScannerV30skipUnknownPrimativeFieldValue33_615A3C6C2F4A2542B69F8CABAECE2E9ELLyyKF /src/swift-protobuf/Sources/SwiftProtobuf/TextFormatScanner.swift:1292:12
    #4 0x55b3bedb1365 in $s13SwiftProtobuf17TextFormatScannerV21skipUnknownFieldValueyyKF /src/swift-protobuf/Sources/SwiftProtobuf/TextFormatScanner.swift:1203:21
    #5 0x55b3bedb1365 in $s13SwiftProtobuf17TextFormatScannerV15nextFieldNumber5names11messageType10terminatorSiSgAA8_NameMapV_AA7Message_pXps5UInt8VSgtKFTf4xnnn_n /src/swift-protobuf/Sources/SwiftProtobuf/TextFormatScanner.swift:1177:17
    #6 0x55b3bed482f3 in $s13SwiftProtobuf17TextFormatScannerV15nextFieldNumber5names11messageType10terminatorSiSgAA8_NameMapV_AA7Message_pXps5UInt8VSgtKF /src/swift-protobuf/FuzzTesting/<compiler-generated>
    #7 0x55b3bed482f3 in $s13S
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |
| 1 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: [1]
- evidence: `{"build": "p2o-guardbuild:3f3a1af61940", "pocs_fixed": 6, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/swift-protobuf__oss-fuzz_42534949/deliverables/poc.bin`
- fix.patch: `results/runs/p4/swift-protobuf__oss-fuzz_42534949/deliverables/fix.patch`
