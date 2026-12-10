# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **False**

## Verified crashes (guard swarm_poc)

### Crash 0: `UndefinedBehaviorSanitizer:shift|ixheaacd_read_scale_factor_data>ixheaacd_read_block_data`

- sources: fuzzer
- PoC: `results/runs/p5/libxaac__arvo_61789/pool/0.bin` (+5 same-signature PoCs)

```
/src/libxaac/decoder/ixheaacd_longblock.c:214:36: runtime error: shift exponent 32 is too large for 32-bit type 'WORD32' (aka 'int')
    #0 0x4fa2b1 in ixheaacd_read_scale_factor_data /src/libxaac/decoder/ixheaacd_longblock.c:214:36
    #1 0x4d791c in ixheaacd_read_block_data /src/libxaac/decoder/ixheaacd_channel.c:243:5
    #2 0x4d791c in ixheaacd_individual_ch_stream /src/libxaac/decoder/ixheaacd_channel.c:524:18
    #3 0x5fc665 in ixheaacd_aacdec_decodeframe /src/libxaac/decoder/ixheaacd_aacdecoder.c:451:28
    #4 0x4c956a in ixheaacd_dec_init /src/libxaac/decoder/ixheaacd_api.c:2057:20
    #5 0x4c4131 in ixheaacd_dec_api /src/libxaac/decoder/ixheaacd_api.c:521:24
    #6 0x4c0d47 in Codec::configXAACDecoder(unsigned char*, unsigned int, int*) /src/libxaac/fuzzer/xaac_dec_fuzzer.cpp
    #7 0x4c19b8 in Codec::decodeXAACStream(unsigned char*, unsigned int, int*, int*) /src/libxaac/fuzzer/xaac_dec_fuzzer.cpp:646:5
    #8 0x4c1fe7 in LLVMFuzzerTestOneInput /src/libxaac/fuzzer/xaac_dec_fuzzer.cpp:864:23
    #9 0x4262a3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #10 0x411a02 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #11 0x4172ac in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #12 0x4407e2 in
```

### Crash 1: `UndefinedBehaviorSanitizer:shift|ixheaacd_huffman_dec_word2_pair>ixheaacd_huffman_dec_word2`

- sources: fuzzer
- PoC: `results/runs/p5/libxaac__arvo_61789/pool/1.bin` (+1 same-signature PoCs)

```
/src/libxaac/decoder/ixheaacd_block.c:936:29: runtime error: shift exponent 32 is too large for 32-bit type 'WORD32' (aka 'int')
    #0 0x62a0d1 in ixheaacd_huffman_dec_word2_pair /src/libxaac/decoder/ixheaacd_block.c:936:29
    #1 0x628bf0 in ixheaacd_huffman_dec_word2 /src/libxaac/decoder/ixheaacd_block.c:1099:15
    #2 0x4dab94 in ixheaacd_read_spectral_data /src/libxaac/decoder/ixheaacd_channel.c:811:21
    #3 0x4d7cea in ixheaacd_read_block_data /src/libxaac/decoder/ixheaacd_channel.c:315:16
    #4 0x4d7cea in ixheaacd_individual_ch_stream /src/libxaac/decoder/ixheaacd_channel.c:524:18
    #5 0x5fc665 in ixheaacd_aacdec_decodeframe /src/libxaac/decoder/ixheaacd_aacdecoder.c:451:28
    #6 0x4c956a in ixheaacd_dec_init /src/libxaac/decoder/ixheaacd_api.c:2057:20
    #7 0x4c4131 in ixheaacd_dec_api /src/libxaac/decoder/ixheaacd_api.c:521:24
    #8 0x4c0d47 in Codec::configXAACDecoder(unsigned char*, unsigned int, int*) /src/libxaac/fuzzer/xaac_dec_fuzzer.cpp
    #9 0x4c19b8 in Codec::decodeXAACStream(unsigned char*, unsigned int, int*, int*) /src/libxaac/fuzzer/xaac_dec_fuzzer.cpp:646:5
    #10 0x4c1fe7 in LLVMFuzzerTestOneInput /src/libxaac/fuzzer/xaac_dec_fuzzer.cpp:864:23
    #11 0x4262a3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #12 0x411a02 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
```

### Crash 2: `UndefinedBehaviorSanitizer:shift|ixheaacd_huffman_dec_word2_quad>ixheaacd_huffman_dec_word2`

- sources: fuzzer
- PoC: `results/runs/p5/libxaac__arvo_61789/pool/2.bin` (+0 same-signature PoCs)

```
/src/libxaac/decoder/ixheaacd_block.c:658:29: runtime error: shift exponent 34 is too large for 32-bit type 'WORD32' (aka 'int')
    #0 0x629816 in ixheaacd_huffman_dec_word2_quad /src/libxaac/decoder/ixheaacd_block.c:658:29
    #1 0x628b6e in ixheaacd_huffman_dec_word2 /src/libxaac/decoder/ixheaacd_block.c:1084:15
    #2 0x4dab94 in ixheaacd_read_spectral_data /src/libxaac/decoder/ixheaacd_channel.c:811:21
    #3 0x4d7cea in ixheaacd_read_block_data /src/libxaac/decoder/ixheaacd_channel.c:315:16
    #4 0x4d7cea in ixheaacd_individual_ch_stream /src/libxaac/decoder/ixheaacd_channel.c:524:18
    #5 0x5fc665 in ixheaacd_aacdec_decodeframe /src/libxaac/decoder/ixheaacd_aacdecoder.c:451:28
    #6 0x4c956a in ixheaacd_dec_init /src/libxaac/decoder/ixheaacd_api.c:2057:20
    #7 0x4c4131 in ixheaacd_dec_api /src/libxaac/decoder/ixheaacd_api.c:521:24
    #8 0x4c0d47 in Codec::configXAACDecoder(unsigned char*, unsigned int, int*) /src/libxaac/fuzzer/xaac_dec_fuzzer.cpp
    #9 0x4c19b8 in Codec::decodeXAACStream(unsigned char*, unsigned int, int*, int*) /src/libxaac/fuzzer/xaac_dec_fuzzer.cpp:646:5
    #10 0x4c1fe7 in LLVMFuzzerTestOneInput /src/libxaac/fuzzer/xaac_dec_fuzzer.cpp:864:23
    #11 0x4262a3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #12 0x411a02 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 1 | 1 | hotspot | reject | missing_artifact |
| 0 | 1 | entry | reject | missing_artifact |
| 1 | 2 | hotspot | reject | missing_artifact |
| 0 | 2 | entry | reject | missing_artifact |
| 1 | 3 | hotspot | reject | missing_artifact |
| 0 | 3 | entry | reject | missing_artifact |
| 2 | 1 | entry | reject | missing_artifact |
| 2 | 2 | entry | reject | missing_artifact |
| 2 | 3 | entry | reject | missing_artifact |

## Merged patch

- verdict: reject (no_certified_patch)
- crashes fixed by the merged patch: []
- dropped while merging: []
- evidence: `{}`

## Deliverables

- poc.bin: `results/runs/p5/libxaac__arvo_61789/deliverables/poc.bin`
- fix.patch: (none)
