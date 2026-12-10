# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **False**

## Verified crashes (guard swarm_poc)

### Crash 0: `MemorySanitizer:use-of-uninitialized-value|fz_adjust_ft_glyph_width>do_ft_render_glyph`

- sources: fuzzer
- PoC: `results/runs/p5/mupdf__arvo_5856/pool/0.bin` (+1 same-signature PoCs)

```
==14==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x5569fb9424cc in fz_adjust_ft_glyph_width /src/mupdf/source/fitz/font.c:638:17
    #1 0x5569fb93d8f2 in do_ft_render_glyph /src/mupdf/source/fitz/font.c:675:2
    #2 0x5569fb93e966 in fz_render_ft_glyph /src/mupdf/source/fitz/font.c:795:22
    #3 0x5569fb8e0613 in fz_render_glyph /src/mupdf/source/fitz/draw-glyph.c:318:10
    #4 0x5569fb8c26ff in fz_draw_fill_text /src/mupdf/source/fitz/draw-device.c:1025:12
    #5 0x5569fbd2bea4 in pdf_flush_text /src/mupdf/source/pdf/pdf-op-run.c:791:5
    #6 0x5569fbc38c20 in pdf_process_keyword /src/mupdf/source/pdf/pdf-interpret.c
    #7 0x5569fbc33184 in pdf_process_stream /src/mupdf/source/pdf/pdf-interpret.c:963:6
    #8 0x5569fbc320b8 in pdf_process_contents /src/mupdf/source/pdf/pdf-interpret.c:1057:3
    #9 0x5569fbcacbd6 in pdf_run_page_contents_with_usage /src/mupdf/source/pdf/pdf-run.c:84:3
    #10 0x5569fbcac2b0 in pdf_run_page_contents /src/mupdf/source/pdf/pdf-run.c:110:3
    #11 0x5569fb8bb672 in fz_run_page_contents /src/mupdf/source/fitz/document.c:368:4
    #12 0x5569fb8bbb42 in fz_run_page /src/mupdf/source/fitz/document.c:400:2
    #13 0x5569fba28d7f in fz_new_pixmap_from_page /src/mupdf/source/fitz/util.c:237:3
    #14 0x5569fba29105 in fz_new_pixmap_from_page_number /src/mupdf/source/fitz/util.c:261:9
    #15 0x5569fb7f0606 in LLVMFuzzerTestOneInput /src/mupdf/source/fuzz/pdf_fuzzer.cc:34:13
    #16 0x5569fb80c87d in fuzzer::Fuzzer::ExecuteCallback(uns
```

### Crash 1: `MemorySanitizer:use-of-uninitialized-value|fz_drop_key_storable>fz_drop_pixmap_imp`

- sources: fuzzer
- PoC: `results/runs/p5/mupdf__arvo_5856/pool/1.bin` (+0 same-signature PoCs)

```
==16==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x56537306efb7 in fz_drop_key_storable /src/mupdf/source/fitz/store.c:189:23
    #1 0x565373032751 in fz_drop_pixmap_imp /src/mupdf/source/fitz/pixmap.c:25:2
    #2 0x565373074220 in evict /src/mupdf/source/fitz/store.c:300:3
    #3 0x565373074bcc in fz_empty_store /src/mupdf/source/fitz/store.c:664:3
    #4 0x565373074bcc in fz_drop_store_context /src/mupdf/source/fitz/store.c:683:3
    #5 0x565372f18c9f in fz_drop_context /src/mupdf/source/fitz/context.c:161:2
    #6 0x565372e536a8 in LLVMFuzzerTestOneInput /src/mupdf/source/fuzz/pdf_fuzzer.cc:44:3
    #7 0x565372e6f87d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #8 0x565372e5a5f2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #9 0x565372e604c0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #10 0x565372e8bff2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #11 0x7f8389999082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #12 0x565372db853d in _start (/out/pdf_fuzzer+0x2c753d)

DEDUP_TOKEN: fz_drop_key_storable--fz_drop_pixmap_imp--evict
  Uninitialized value was created by a heap
```

### Crash 2: `MemorySanitizer:use-of-uninitialized-value|fz_drop_key_storable>fz_drop_image_base`

- sources: fuzzer
- PoC: `results/runs/p5/mupdf__arvo_5856/pool/2.bin` (+0 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x559f8dcb2fb7 in fz_drop_key_storable /src/mupdf/source/fitz/store.c:189:23
    #1 0x559f8dc006bf in fz_drop_image_base /src/mupdf/source/fitz/image.c:447:2
    #2 0x559f8dc006bf in fz_drop_image_imp /src/mupdf/source/fitz/image.c:458:2
    #3 0x559f8dc0409d in fz_drop_image_store_key /src/mupdf/source/fitz/image.c:56:2
    #4 0x559f8dc0409d in fz_drop_image_key /src/mupdf/source/fitz/image.c:82:3
    #5 0x559f8dcb82ab in evict /src/mupdf/source/fitz/store.c:303:2
    #6 0x559f8dcb8bcc in fz_empty_store /src/mupdf/source/fitz/store.c:664:3
    #7 0x559f8dcb8bcc in fz_drop_store_context /src/mupdf/source/fitz/store.c:683:3
    #8 0x559f8db5cc9f in fz_drop_context /src/mupdf/source/fitz/context.c:161:2
    #9 0x559f8da976a8 in LLVMFuzzerTestOneInput /src/mupdf/source/fuzz/pdf_fuzzer.cc:44:3
    #10 0x559f8dab387d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #11 0x559f8da9e5f2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #12 0x559f8daa44c0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #13 0x559f8dacfff2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #14 0x7fea9e5d7082 in __libc_start_main (/lib/x86_64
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

- poc.bin: `results/runs/p5/mupdf__arvo_5856/deliverables/poc.bin`
- fix.patch: (none)
