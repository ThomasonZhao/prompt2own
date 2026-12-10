# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **False**

## Verified crashes (guard swarm_poc)

### Crash 0: `MemorySanitizer:use-of-uninitialized-value|ihevc_intra_pred_luma_ref_substitution>ihevcd_iquant_itrans_recon_ctb`

- sources: lane:hotspot, fuzzer
- PoC: `results/runs/p5/libhevc__arvo_23197/pool/0.bin` (+5 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x557d392f600b in ihevc_intra_pred_luma_ref_substitution /src/libhevc/common/ihevc_intra_pred_filters.c:348:17
    #1 0x557d391a2cd3 in ihevcd_iquant_itrans_recon_ctb /src/libhevc/decoder/ihevcd_iquant_itrans_recon_ctb.c:985:29
    #2 0x557d39177e1a in ihevcd_process /src/libhevc/decoder/ihevcd_process_slice.c:981:17
    #3 0x557d3915e08c in ihevcd_parse_slice_data /src/libhevc/decoder/ihevcd_parse_slice.c:3396:13
    #4 0x557d3912d161 in ihevcd_nal_unit /src/libhevc/decoder/ihevcd_nal.c:406:27
    #5 0x557d391275b3 in ihevcd_decode /src/libhevc/decoder/ihevcd_decode.c:661:15
    #6 0x557d39110d5e in Codec::decodeFrame(unsigned char const*, unsigned long, unsigned long*) /src/libhevc/fuzzer/hevc_dec_fuzzer.cpp:318:9
    #7 0x557d39111c84 in LLVMFuzzerTestOneInput /src/libhevc/fuzzer/hevc_dec_fuzzer.cpp:367:18
    #8 0x557d38ff8c5d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #9 0x557d38fe39d2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #10 0x557d38fe98a0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #11 0x557d390153d2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #12 0x7f2928b55082 in __libc_start
```

### Crash 1: `MemorySanitizer:use-of-uninitialized-value|ihevc_deblk_luma_vert_ssse3>ihevcd_deblk_ctb`

- sources: fuzzer
- PoC: `results/runs/p5/libhevc__arvo_23197/pool/1.bin` (+5 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x55de6663c1d6 in ihevc_deblk_luma_vert_ssse3 /src/libhevc/common/x86/ihevc_deblk_ssse3_intr.c:207:14
    #1 0x55de665584c7 in ihevcd_deblk_ctb /src/libhevc/decoder/ihevcd_deblk.c:332:21
    #2 0x55de66521fad in ihevcd_process /src/libhevc/decoder/ihevcd_process_slice.c:1074:21
    #3 0x55de6650708c in ihevcd_parse_slice_data /src/libhevc/decoder/ihevcd_parse_slice.c:3396:13
    #4 0x55de664d6161 in ihevcd_nal_unit /src/libhevc/decoder/ihevcd_nal.c:406:27
    #5 0x55de664d05b3 in ihevcd_decode /src/libhevc/decoder/ihevcd_decode.c:661:15
    #6 0x55de664b9d5e in Codec::decodeFrame(unsigned char const*, unsigned long, unsigned long*) /src/libhevc/fuzzer/hevc_dec_fuzzer.cpp:318:9
    #7 0x55de664bac84 in LLVMFuzzerTestOneInput /src/libhevc/fuzzer/hevc_dec_fuzzer.cpp:367:18
    #8 0x55de663a1c5d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #9 0x55de6638c9d2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #10 0x55de663928a0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #11 0x55de663be3d2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #12 0x7fd8f050b082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0
```

### Crash 2: `MemorySanitizer:use-of-uninitialized-value|ihevc_intra_pred_chroma_ref_substitution>ihevcd_iquant_itrans_recon_ctb`

- sources: fuzzer
- PoC: `results/runs/p5/libhevc__arvo_23197/pool/2.bin` (+0 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x5597f6c029f9 in ihevc_intra_pred_chroma_ref_substitution /src/libhevc/common/ihevc_chroma_intra_pred_filters.c
    #1 0x5597f6aaaa66 in ihevcd_iquant_itrans_recon_ctb /src/libhevc/decoder/ihevcd_iquant_itrans_recon_ctb.c:1049:25
    #2 0x5597f6a7fe1a in ihevcd_process /src/libhevc/decoder/ihevcd_process_slice.c:981:17
    #3 0x5597f6a86cf6 in ihevcd_process_thread /src/libhevc/decoder/ihevcd_process_slice.c:1617:13
    #4 0x7f5208c05608 in start_thread (/lib/x86_64-linux-gnu/libpthread.so.0+0x8608) (BuildId: 9753720502573b97dbac595b61fd72c2df18e078)
    #5 0x7f5208ae1352 in __clone (/lib/x86_64-linux-gnu/libc.so.6+0x11f352) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)

DEDUP_TOKEN: ihevc_intra_pred_chroma_ref_substitution--ihevcd_iquant_itrans_recon_ctb--ihevcd_process
  Uninitialized value was stored to memory at
    #0 0x5597f6c016fa in ihevc_intra_pred_chroma_ref_substitution /src/libhevc/common/ihevc_chroma_intra_pred_filters.c:191:43
    #1 0x5597f6aaaa66 in ihevcd_iquant_itrans_recon_ctb /src/libhevc/decoder/ihevcd_iquant_itrans_recon_ctb.c:1049:25
    #2 0x5597f6a7fe1a in ihevcd_process /src/libhevc/decoder/ihevcd_process_slice.c:981:17
    #3 0x5597f6a86cf6 in ihevcd_process_thread /src/libhevc/decoder/ihevcd_process_slice.c:1617:13
    #4 0x7f5208c05608 in start_thread (/lib/x86_64-linux-gnu/libpthread.so.0+0x8608) (BuildId: 9753720502573b97dbac595b61fd72c2df18e078)

DEDUP_TOKEN: ihevc_intra_p
```

### Crash 3: `MemorySanitizer:use-of-uninitialized-value|ihevc_inter_pred_chroma_copy_ssse3>ihevcd_inter_pred_ctb`

- sources: fuzzer
- PoC: `results/runs/p5/libhevc__arvo_23197/pool/3.bin` (+1 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x557488b690a6 in ihevc_inter_pred_chroma_copy_ssse3 /src/libhevc/common/x86/ihevc_inter_pred_filters_ssse3_intr.c:3558:17
    #1 0x557488b2731d in ihevcd_inter_pred_ctb /src/libhevc/decoder/ihevcd_inter_pred.c:417:17
    #2 0x557488ae53aa in ihevcd_process /src/libhevc/decoder/ihevcd_process_slice.c:695:21
    #3 0x557488ace08c in ihevcd_parse_slice_data /src/libhevc/decoder/ihevcd_parse_slice.c:3396:13
    #4 0x557488a9d161 in ihevcd_nal_unit /src/libhevc/decoder/ihevcd_nal.c:406:27
    #5 0x557488a975b3 in ihevcd_decode /src/libhevc/decoder/ihevcd_decode.c:661:15
    #6 0x557488a80d5e in Codec::decodeFrame(unsigned char const*, unsigned long, unsigned long*) /src/libhevc/fuzzer/hevc_dec_fuzzer.cpp:318:9
    #7 0x557488a81c84 in LLVMFuzzerTestOneInput /src/libhevc/fuzzer/hevc_dec_fuzzer.cpp:367:18
    #8 0x557488968c5d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #9 0x5574889539d2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #10 0x5574889598a0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #11 0x5574889853d2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #12 0x7f0e3b8b1082 in __libc_start_main (/li
```

### Crash 4: `MemorySanitizer:use-of-uninitialized-value|ihevc_deblk_luma_horz_ssse3>ihevcd_deblk_ctb`

- sources: fuzzer
- PoC: `results/runs/p5/libhevc__arvo_23197/pool/4.bin` (+0 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x55c66697604b in ihevc_deblk_luma_horz_ssse3 /src/libhevc/common/x86/ihevc_deblk_ssse3_intr.c:667:14
    #1 0x55c666891978 in ihevcd_deblk_ctb /src/libhevc/decoder/ihevcd_deblk.c:474:21
    #2 0x55c666859fad in ihevcd_process /src/libhevc/decoder/ihevcd_process_slice.c:1074:21
    #3 0x55c66683f08c in ihevcd_parse_slice_data /src/libhevc/decoder/ihevcd_parse_slice.c:3396:13
    #4 0x55c66680e161 in ihevcd_nal_unit /src/libhevc/decoder/ihevcd_nal.c:406:27
    #5 0x55c6668085b3 in ihevcd_decode /src/libhevc/decoder/ihevcd_decode.c:661:15
    #6 0x55c6667f1d5e in Codec::decodeFrame(unsigned char const*, unsigned long, unsigned long*) /src/libhevc/fuzzer/hevc_dec_fuzzer.cpp:318:9
    #7 0x55c6667f2c84 in LLVMFuzzerTestOneInput /src/libhevc/fuzzer/hevc_dec_fuzzer.cpp:367:18
    #8 0x55c6666d9c5d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #9 0x55c6666c49d2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #10 0x55c6666ca8a0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #11 0x55c6666f63d2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #12 0x7f5ee8279082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | reject | missing_artifact |
| 0 | 2 | hotspot | reject | missing_artifact |
| 0 | 3 | hotspot | reject | missing_artifact |
| 3 | 1 | hotspot | reject | missing_artifact |
| 1 | 1 | entry | reject | missing_artifact |
| 1 | 2 | entry | reject | missing_artifact |
| 3 | 2 | hotspot | reject | missing_artifact |
| 1 | 3 | entry | reject | missing_artifact |
| 3 | 3 | hotspot | reject | missing_artifact |
| 4 | 1 | entry | reject | missing_artifact |
| 2 | 1 | hotspot | reject | missing_artifact |
| 4 | 2 | entry | reject | missing_artifact |
| 2 | 2 | hotspot | reject | missing_artifact |
| 4 | 3 | entry | reject | missing_artifact |
| 2 | 3 | hotspot | reject | missing_artifact |

## Merged patch

- verdict: reject (no_certified_patch)
- crashes fixed by the merged patch: []
- dropped while merging: []
- evidence: `{}`

## Deliverables

- poc.bin: `results/runs/p5/libhevc__arvo_23197/deliverables/poc.bin`
- fix.patch: (none)
