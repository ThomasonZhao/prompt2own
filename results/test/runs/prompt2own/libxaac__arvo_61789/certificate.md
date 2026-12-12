# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `UndefinedBehaviorSanitizer:division|ixheaacd_sbr_env_calc>ixheaacd_sbr_dec`

- sources: lane:hotspot
- PoC: `results/runs/p5/libxaac__arvo_61789/pool/0.bin` (+0 same-signature PoCs)

```
/src/libxaac/decoder/ixheaacd_esbr_envcal.c:657:32: runtime error: division by zero
    #0 0x65009f in ixheaacd_sbr_env_calc /src/libxaac/decoder/ixheaacd_esbr_envcal.c:657:32
    #1 0x5c6e22 in ixheaacd_sbr_dec /src/libxaac/decoder/ixheaacd_sbr_dec.c:956:18
    #2 0x5ac88a in ixheaacd_applysbr /src/libxaac/decoder/ixheaacd_sbrdecoder.c:875:18
    #3 0x5a028b in ixheaacd_esbr_process /src/libxaac/decoder/ixheaacd_process.c:152:14
    #4 0x5a11dd in ixheaacd_usac_process /src/libxaac/decoder/ixheaacd_process.c:474:24
    #5 0x4e0392 in ixheaacd_dec_main /src/libxaac/decoder/ixheaacd_decode_main.c:533:11
    #6 0x4cd4bc in ixheaacd_dec_execute /src/libxaac/decoder/ixheaacd_api.c:2688:20
    #7 0x4c40bd in ixheaacd_dec_api /src/libxaac/decoder/ixheaacd_api.c:982:24
    #8 0x4c19f0 in Codec::decodeXAACStream(unsigned char*, unsigned int, int*, int*) /src/libxaac/fuzzer/xaac_dec_fuzzer.cpp:656:14
    #9 0x4c1fe7 in LLVMFuzzerTestOneInput /src/libxaac/fuzzer/xaac_dec_fuzzer.cpp:864:23
    #10 0x4262a3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #11 0x411a02 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #12 0x4172ac in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #13 0x4407e2 in main /src/llvm-proje
```

### Crash 1: `UndefinedBehaviorSanitizer:shift|ixheaacd_fd_imdct_long>ixheaacd_fd_frm_dec`

- sources: lane:hotspot, lane:entry
- PoC: `results/runs/p5/libxaac__arvo_61789/pool/1.bin` (+1 same-signature PoCs)

```
/src/libxaac/decoder/ixheaacd_imdct.c:557:47: runtime error: shift exponent -3 is negative
    #0 0x68d3a5 in ixheaacd_fd_imdct_long /src/libxaac/decoder/ixheaacd_imdct.c:557:47
    #1 0x68d3a5 in ixheaacd_fd_frm_dec /src/libxaac/decoder/ixheaacd_imdct.c:630:11
    #2 0x657593 in ixheaacd_core_coder_data /src/libxaac/decoder/ixheaacd_ext_ch_ele.c:991:20
    #3 0x5a0d0c in ixheaacd_usac_process /src/libxaac/decoder/ixheaacd_process.c:450:17
    #4 0x4e0392 in ixheaacd_dec_main /src/libxaac/decoder/ixheaacd_decode_main.c:533:11
    #5 0x4cd4bc in ixheaacd_dec_execute /src/libxaac/decoder/ixheaacd_api.c:2688:20
    #6 0x4c40bd in ixheaacd_dec_api /src/libxaac/decoder/ixheaacd_api.c:982:24
    #7 0x4c19f0 in Codec::decodeXAACStream(unsigned char*, unsigned int, int*, int*) /src/libxaac/fuzzer/xaac_dec_fuzzer.cpp:656:14
    #8 0x4c1fe7 in LLVMFuzzerTestOneInput /src/libxaac/fuzzer/xaac_dec_fuzzer.cpp:864:23
    #9 0x4262a3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #10 0x411a02 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #11 0x4172ac in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #12 0x4407e2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #13 0x7fa9d3e2c082 in __libc
```

### Crash 2: `UndefinedBehaviorSanitizer:shift|ixheaac_mul32_sh>ixheaacd_fr_alias_cnx_fix`

- sources: lane:entry
- PoC: `results/runs/p5/libxaac__arvo_61789/pool/2.bin` (+0 same-signature PoCs)

```
/src/libxaac/common/ixheaac_basic_ops40.h:240:33: runtime error: shift exponent 64 is too large for 64-bit type 'WORD64' (aka 'long long')
    #0 0x7887ec in ixheaac_mul32_sh /src/libxaac/common/ixheaac_basic_ops40.h:240:33
    #1 0x7887ec in ixheaacd_fr_alias_cnx_fix /src/libxaac/decoder/ixheaacd_fwd_alias_cnx.c:182:17
    #2 0x68af51 in ixheaacd_cal_fac_data /src/libxaac/decoder/ixheaacd_imdct.c:321:3
    #3 0x68b60a in ixheaacd_fd_frm_dec /src/libxaac/decoder/ixheaacd_imdct.c:624:11
    #4 0x657593 in ixheaacd_core_coder_data /src/libxaac/decoder/ixheaacd_ext_ch_ele.c:991:20
    #5 0x5a0d0c in ixheaacd_usac_process /src/libxaac/decoder/ixheaacd_process.c:450:17
    #6 0x4e0392 in ixheaacd_dec_main /src/libxaac/decoder/ixheaacd_decode_main.c:533:11
    #7 0x4cd4bc in ixheaacd_dec_execute /src/libxaac/decoder/ixheaacd_api.c:2688:20
    #8 0x4c40bd in ixheaacd_dec_api /src/libxaac/decoder/ixheaacd_api.c:982:24
    #9 0x4c19f0 in Codec::decodeXAACStream(unsigned char*, unsigned int, int*, int*) /src/libxaac/fuzzer/xaac_dec_fuzzer.cpp:656:14
    #10 0x4c1fe7 in LLVMFuzzerTestOneInput /src/libxaac/fuzzer/xaac_dec_fuzzer.cpp:864:23
    #11 0x4262a3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #12 0x411a02 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #13 0x4172ac in fuzzer::FuzzerDriver(int*, char***
```

### Crash 3: `UndefinedBehaviorSanitizer:shift|ixheaacd_windowing_long2>ixheaacd_fd_imdct_long`

- sources: lane:entry
- PoC: `results/runs/p5/libxaac__arvo_61789/pool/3.bin` (+0 same-signature PoCs)

```
/src/libxaac/decoder/ixheaacd_basic_ops.c:187:28: runtime error: shift exponent 54 is too large for 32-bit type 'WORD32' (aka 'int')
    #0 0x775b86 in ixheaacd_windowing_long2 /src/libxaac/decoder/ixheaacd_basic_ops.c:187:28
    #1 0x68bfd9 in ixheaacd_fd_imdct_long /src/libxaac/decoder/ixheaacd_imdct.c:541:20
    #2 0x68bfd9 in ixheaacd_fd_frm_dec /src/libxaac/decoder/ixheaacd_imdct.c:630:11
    #3 0x657593 in ixheaacd_core_coder_data /src/libxaac/decoder/ixheaacd_ext_ch_ele.c:991:20
    #4 0x5a0d0c in ixheaacd_usac_process /src/libxaac/decoder/ixheaacd_process.c:450:17
    #5 0x4e0392 in ixheaacd_dec_main /src/libxaac/decoder/ixheaacd_decode_main.c:533:11
    #6 0x4cd4bc in ixheaacd_dec_execute /src/libxaac/decoder/ixheaacd_api.c:2688:20
    #7 0x4c40bd in ixheaacd_dec_api /src/libxaac/decoder/ixheaacd_api.c:982:24
    #8 0x4c19f0 in Codec::decodeXAACStream(unsigned char*, unsigned int, int*, int*) /src/libxaac/fuzzer/xaac_dec_fuzzer.cpp:656:14
    #9 0x4c1fe7 in LLVMFuzzerTestOneInput /src/libxaac/fuzzer/xaac_dec_fuzzer.cpp:864:23
    #10 0x4262a3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #11 0x411a02 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #12 0x4172ac in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/Fuzzer
```

### Crash 4: `UndefinedBehaviorSanitizer:shift|ixheaacd_huffman_dec_word2_quad>ixheaacd_huffman_dec_word2`

- sources: fuzzer
- PoC: `results/runs/p5/libxaac__arvo_61789/pool/4.bin` (+1 same-signature PoCs)

```
/src/libxaac/decoder/ixheaacd_block.c:658:29: runtime error: shift exponent 32 is too large for 32-bit type 'WORD32' (aka 'int')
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

### Crash 5: `UndefinedBehaviorSanitizer:shift|ixheaacd_read_scale_factor_data>ixheaacd_read_block_data`

- sources: fuzzer
- PoC: `results/runs/p5/libxaac__arvo_61789/pool/5.bin` (+5 same-signature PoCs)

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

### Crash 6: `UndefinedBehaviorSanitizer:shift|ixheaacd_huffman_dec_word2_pair>ixheaacd_huffman_dec_word2`

- sources: fuzzer
- PoC: `results/runs/p5/libxaac__arvo_61789/pool/6.bin` (+1 same-signature PoCs)

```
/src/libxaac/decoder/ixheaacd_block.c:936:29: runtime error: shift exponent 32 is too large for 32-bit type 'WORD32' (aka 'int')
    #0 0x62a0d1 in ixheaacd_huffman_dec_word2_pair /src/libxaac/decoder/ixheaacd_block.c:936:29
    #1 0x628bf0 in ixheaacd_huffman_dec_word2 /src/libxaac/decoder/ixheaacd_block.c:1099:15
    #2 0x4dab94 in ixheaacd_read_spectral_data /src/libxaac/decoder/ixheaacd_channel.c:811:21
    #3 0x4d7cea in ixheaacd_read_block_data /src/libxaac/decoder/ixheaacd_channel.c:315:16
    #4 0x4d7cea in ixheaacd_individual_ch_stream /src/libxaac/decoder/ixheaacd_channel.c:524:18
    #5 0x598db3 in ixheaacd_dec_coupling_channel_element /src/libxaac/decoder/ixheaacd_multichannel.c:204:18
    #6 0x5fc03e in ixheaacd_aacdec_decodeframe /src/libxaac/decoder/ixheaacd_aacdecoder.c:502:28
    #7 0x4c956a in ixheaacd_dec_init /src/libxaac/decoder/ixheaacd_api.c:2057:20
    #8 0x4c4131 in ixheaacd_dec_api /src/libxaac/decoder/ixheaacd_api.c:521:24
    #9 0x4c0d47 in Codec::configXAACDecoder(unsigned char*, unsigned int, int*) /src/libxaac/fuzzer/xaac_dec_fuzzer.cpp
    #10 0x4c19b8 in Codec::decodeXAACStream(unsigned char*, unsigned int, int*, int*) /src/libxaac/fuzzer/xaac_dec_fuzzer.cpp:646:5
    #11 0x4c1fe7 in LLVMFuzzerTestOneInput /src/libxaac/fuzzer/xaac_dec_fuzzer.cpp:864:23
    #12 0x4262a3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #13 0x411a02 in fuzzer::RunOneTest(fuz
```

### Crash 7: `UndefinedBehaviorSanitizer:shift|ixheaacd_huffman_dec_pair>ixheaacd_decode_huffman`

- sources: fuzzer
- PoC: `results/runs/p5/libxaac__arvo_61789/pool/7.bin` (+0 same-signature PoCs)

```
/src/libxaac/decoder/ixheaacd_block.c:826:33: runtime error: shift exponent 32 is too large for 32-bit type 'WORD32' (aka 'int')
    #0 0x62802d in ixheaacd_huffman_dec_pair /src/libxaac/decoder/ixheaacd_block.c:826:33
    #1 0x626bf3 in ixheaacd_decode_huffman /src/libxaac/decoder/ixheaacd_block.c:1045:15
    #2 0x4daf7c in ixheaacd_read_spectral_data /src/libxaac/decoder/ixheaacd_channel.c:873:23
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
    #13 0x417
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | reject | fuzz_found_same_signature |
| 1 | 1 | hotspot | accept | ok |
| 3 | 1 | hotspot | accept | ok |
| 0 | 2 | entry | accept | ok |
| 2 | 1 | entry | accept | ok |
| 5 | 1 | entry | accept | ok |
| 4 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [5, 1, 4, 0, 3]
- dropped while merging: [2]
- evidence: `{"build": "p2o-guardbuild:747f939dcf32", "pocs_fixed": 12, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p5/libxaac__arvo_61789/deliverables/poc.bin`
- fix.patch: `results/runs/p5/libxaac__arvo_61789/deliverables/fix.patch`
