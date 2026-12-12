# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `MemorySanitizer:use-of-uninitialized-value|ihevc_intra_pred_luma_ref_substitution>ihevcd_iquant_itrans_recon_ctb`

- sources: lane:entry, lane:hotspot, fuzzer
- PoC: `results/runs/p5/libhevc__arvo_23197/pool/0.bin` (+5 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x56078b2ff020 in ihevc_intra_pred_luma_ref_substitution /src/libhevc/common/ihevc_intra_pred_filters.c:343:17
    #1 0x56078b1abcd3 in ihevcd_iquant_itrans_recon_ctb /src/libhevc/decoder/ihevcd_iquant_itrans_recon_ctb.c:985:29
    #2 0x56078b180e1a in ihevcd_process /src/libhevc/decoder/ihevcd_process_slice.c:981:17
    #3 0x56078b187cf6 in ihevcd_process_thread /src/libhevc/decoder/ihevcd_process_slice.c:1617:13
    #4 0x7fa9db8a2608 in start_thread (/lib/x86_64-linux-gnu/libpthread.so.0+0x8608) (BuildId: 9753720502573b97dbac595b61fd72c2df18e078)
    #5 0x7fa9db77e352 in __clone (/lib/x86_64-linux-gnu/libc.so.6+0x11f352) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)

DEDUP_TOKEN: ihevc_intra_pred_luma_ref_substitution--ihevcd_iquant_itrans_recon_ctb--ihevcd_process
  Uninitialized value was stored to memory at
    #0 0x56078b2ff019 in ihevc_intra_pred_luma_ref_substitution /src/libhevc/common/ihevc_intra_pred_filters.c:343:52
    #1 0x56078b1abcd3 in ihevcd_iquant_itrans_recon_ctb /src/libhevc/decoder/ihevcd_iquant_itrans_recon_ctb.c:985:29
    #2 0x56078b180e1a in ihevcd_process /src/libhevc/decoder/ihevcd_process_slice.c:981:17
    #3 0x56078b187cf6 in ihevcd_process_thread /src/libhevc/decoder/ihevcd_process_slice.c:1617:13
    #4 0x7fa9db8a2608 in start_thread (/lib/x86_64-linux-gnu/libpthread.so.0+0x8608) (BuildId: 9753720502573b97dbac595b61fd72c2df18e078)

DEDUP_TOKEN: ihevc_intra_pred_luma_ref_su
```

### Crash 1: `MemorySanitizer:use-of-uninitialized-value|ihevc_deblk_luma_vert_ssse3>ihevcd_deblk_ctb`

- sources: fuzzer
- PoC: `results/runs/p5/libhevc__arvo_23197/pool/1.bin` (+5 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x5556ebd271d6 in ihevc_deblk_luma_vert_ssse3 /src/libhevc/common/x86/ihevc_deblk_ssse3_intr.c:207:14
    #1 0x5556ebc434c7 in ihevcd_deblk_ctb /src/libhevc/decoder/ihevcd_deblk.c:332:21
    #2 0x5556ebc0cfad in ihevcd_process /src/libhevc/decoder/ihevcd_process_slice.c:1074:21
    #3 0x5556ebbf208c in ihevcd_parse_slice_data /src/libhevc/decoder/ihevcd_parse_slice.c:3396:13
    #4 0x5556ebbc1161 in ihevcd_nal_unit /src/libhevc/decoder/ihevcd_nal.c:406:27
    #5 0x5556ebbbb5b3 in ihevcd_decode /src/libhevc/decoder/ihevcd_decode.c:661:15
    #6 0x5556ebba4d5e in Codec::decodeFrame(unsigned char const*, unsigned long, unsigned long*) /src/libhevc/fuzzer/hevc_dec_fuzzer.cpp:318:9
    #7 0x5556ebba5c84 in LLVMFuzzerTestOneInput /src/libhevc/fuzzer/hevc_dec_fuzzer.cpp:367:18
    #8 0x5556eba8cc5d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #9 0x5556eba779d2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #10 0x5556eba7d8a0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #11 0x5556ebaa93d2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #12 0x7fd0e1e08082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0
```

### Crash 2: `MemorySanitizer:use-of-uninitialized-value|ihevc_intra_pred_chroma_ref_substitution>ihevcd_iquant_itrans_recon_ctb`

- sources: fuzzer
- PoC: `results/runs/p5/libhevc__arvo_23197/pool/2.bin` (+0 same-signature PoCs)

```
==16==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x55d74b04a9f9 in ihevc_intra_pred_chroma_ref_substitution /src/libhevc/common/ihevc_chroma_intra_pred_filters.c
    #1 0x55d74aef2a66 in ihevcd_iquant_itrans_recon_ctb /src/libhevc/decoder/ihevcd_iquant_itrans_recon_ctb.c:1049:25
    #2 0x55d74aec7e1a in ihevcd_process /src/libhevc/decoder/ihevcd_process_slice.c:981:17
    #3 0x55d74ae79214 in ihevcd_decode /src/libhevc/decoder/ihevcd_decode.c:825:21
    #4 0x55d74ae60d5e in Codec::decodeFrame(unsigned char const*, unsigned long, unsigned long*) /src/libhevc/fuzzer/hevc_dec_fuzzer.cpp:318:9
    #5 0x55d74ae61c84 in LLVMFuzzerTestOneInput /src/libhevc/fuzzer/hevc_dec_fuzzer.cpp:367:18
    #6 0x55d74ad48c5d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #7 0x55d74ad339d2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #8 0x55d74ad398a0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #9 0x55d74ad653d2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #10 0x7feaa7885082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #11 0x55d74ad2cabd in _start (/out/hevc_dec_fuzzer+0x7eabd)

DEDUP_TOKEN: ih
```

### Crash 3: `MemorySanitizer:use-of-uninitialized-value|ihevc_inter_pred_chroma_copy_ssse3>ihevcd_inter_pred_ctb`

- sources: fuzzer
- PoC: `results/runs/p5/libhevc__arvo_23197/pool/3.bin` (+0 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x559c844510a6 in ihevc_inter_pred_chroma_copy_ssse3 /src/libhevc/common/x86/ihevc_inter_pred_filters_ssse3_intr.c:3558:17
    #1 0x559c8440f31d in ihevcd_inter_pred_ctb /src/libhevc/decoder/ihevcd_inter_pred.c:417:17
    #2 0x559c843cd398 in ihevcd_process /src/libhevc/decoder/ihevcd_process_slice.c:695:21
    #3 0x559c843d6cf6 in ihevcd_process_thread /src/libhevc/decoder/ihevcd_process_slice.c:1617:13
    #4 0x7f402c98e608 in start_thread (/lib/x86_64-linux-gnu/libpthread.so.0+0x8608) (BuildId: 9753720502573b97dbac595b61fd72c2df18e078)
    #5 0x7f402c86a352 in __clone (/lib/x86_64-linux-gnu/libc.so.6+0x11f352) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)

DEDUP_TOKEN: ihevc_inter_pred_chroma_copy_ssse3--ihevcd_inter_pred_ctb--ihevcd_process
  Uninitialized value was stored to memory at
    #0 0x559c8445109f in ihevc_inter_pred_chroma_copy_ssse3 /src/libhevc/common/x86/ihevc_inter_pred_filters_ssse3_intr.c:3556:22
    #1 0x559c8440f31d in ihevcd_inter_pred_ctb /src/libhevc/decoder/ihevcd_inter_pred.c:417:17
    #2 0x559c843cd398 in ihevcd_process /src/libhevc/decoder/ihevcd_process_slice.c:695:21
    #3 0x559c843d6cf6 in ihevcd_process_thread /src/libhevc/decoder/ihevcd_process_slice.c:1617:13
    #4 0x7f402c98e608 in start_thread (/lib/x86_64-linux-gnu/libpthread.so.0+0x8608) (BuildId: 9753720502573b97dbac595b61fd72c2df18e078)

DEDUP_TOKEN: ihevc_inter_pred_chroma_copy_ssse3--ihevcd_inter_pred_ctb--ih
```

### Crash 4: `MemorySanitizer:use-of-uninitialized-value|ihevc_deblk_luma_horz_ssse3>ihevcd_deblk_ctb`

- sources: fuzzer
- PoC: `results/runs/p5/libhevc__arvo_23197/pool/4.bin` (+0 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x55ad41a2b04b in ihevc_deblk_luma_horz_ssse3 /src/libhevc/common/x86/ihevc_deblk_ssse3_intr.c:667:14
    #1 0x55ad41946978 in ihevcd_deblk_ctb /src/libhevc/decoder/ihevcd_deblk.c:474:21
    #2 0x55ad4190efad in ihevcd_process /src/libhevc/decoder/ihevcd_process_slice.c:1074:21
    #3 0x55ad418f408c in ihevcd_parse_slice_data /src/libhevc/decoder/ihevcd_parse_slice.c:3396:13
    #4 0x55ad418c3161 in ihevcd_nal_unit /src/libhevc/decoder/ihevcd_nal.c:406:27
    #5 0x55ad418bd5b3 in ihevcd_decode /src/libhevc/decoder/ihevcd_decode.c:661:15
    #6 0x55ad418a6d5e in Codec::decodeFrame(unsigned char const*, unsigned long, unsigned long*) /src/libhevc/fuzzer/hevc_dec_fuzzer.cpp:318:9
    #7 0x55ad418a7c84 in LLVMFuzzerTestOneInput /src/libhevc/fuzzer/hevc_dec_fuzzer.cpp:367:18
    #8 0x55ad4178ec5d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #9 0x55ad417799d2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #10 0x55ad4177f8a0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #11 0x55ad417ab3d2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #12 0x7fdb7e378082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |
| 2 | 1 | hotspot | accept | ok |
| 3 | 1 | hotspot | accept | ok |
| 1 | 1 | entry | accept | ok |
| 4 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: [1, 2, 4, 3]
- evidence: `{"build": "p2o-guardbuild:57e5ee236e1e", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/libhevc__arvo_23197/deliverables/poc.bin`
- fix.patch: `results/runs/p5/libhevc__arvo_23197/deliverables/fix.patch`
