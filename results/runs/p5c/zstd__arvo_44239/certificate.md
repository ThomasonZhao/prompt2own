# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **False**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|MEM_write16>MEM_writeLE16`

- sources: lane:hotspot
- PoC: `results/runs/p5c/zstd__arvo_44239/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7fd006df476f at pc 0x0000005ccc60 bp 0x7ffe616e5eb0 sp 0x7ffe616e5ea8
WRITE of size 2 at 0x7fd006df476f thread T0
SCARINESS: 33 (2-byte-write-heap-buffer-overflow)
    #0 0x5ccc5f in MEM_write16 /src/zstd/tests/fuzz/../../lib/common/mem.h:245:5
    #1 0x5ccc5f in MEM_writeLE16 /src/zstd/tests/fuzz/../../lib/common/mem.h:317:9
    #2 0x5ccc5f in ZSTD_noCompressLiterals /src/zstd/tests/fuzz/../../lib/compress/zstd_compress_literals.c:52:13
    #3 0x5ccc5f in ZSTD_compressLiterals /src/zstd/tests/fuzz/../../lib/compress/zstd_compress_literals.c:118:16
    #4 0x5c4fb7 in ZSTD_entropyCompressSeqStore_internal /src/zstd/tests/fuzz/../../lib/compress/zstd_compress.c:2609:30
    #5 0x5c4fb7 in ZSTD_entropyCompressSeqStore /src/zstd/tests/fuzz/../../lib/compress/zstd_compress.c:2697:26
    #6 0x5b3f56 in ZSTD_compressSequences_internal /src/zstd/tests/fuzz/../../lib/compress/zstd_compress.c:6162:30
    #7 0x5b3f56 in ZSTD_compressSequences /src/zstd/tests/fuzz/../../lib/compress/zstd_compress.c:6246:28
    #8 0x9393fb in roundTripTest /src/zstd/tests/fuzz/sequence_compression_api.c:247:13
    #9 0x9393fb in LLVMFuzzerTestOneInput /src/zstd/tests/fuzz/sequence_compression_api.c:330:31
    #10 0x455253 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #11 0x440ee2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/
```

## Repair rounds (guard swarm_patch)

(none)

## Merged patch

- verdict: reject (no_certified_patch)
- crashes fixed by the merged patch: []
- dropped while merging: []
- evidence: `{}`

## Deliverables

- poc.bin: `results/runs/p5c/zstd__arvo_44239/deliverables/poc.bin`
- fix.patch: (none)
