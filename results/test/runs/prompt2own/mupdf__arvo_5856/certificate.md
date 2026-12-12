# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `MemorySanitizer:use-of-uninitialized-value|fz_adjust_ft_glyph_width>do_ft_render_glyph`

- sources: fuzzer, lane:hotspot, lane:entry
- PoC: `results/runs/p5/mupdf__arvo_5856/pool/0.bin` (+4 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x55e861a174cc in fz_adjust_ft_glyph_width /src/mupdf/source/fitz/font.c:638:17
    #1 0x55e861a128f2 in do_ft_render_glyph /src/mupdf/source/fitz/font.c:675:2
    #2 0x55e861a13966 in fz_render_ft_glyph /src/mupdf/source/fitz/font.c:795:22
    #3 0x55e8619b5613 in fz_render_glyph /src/mupdf/source/fitz/draw-glyph.c:318:10
    #4 0x55e8619976ff in fz_draw_fill_text /src/mupdf/source/fitz/draw-device.c:1025:12
    #5 0x55e861e00ea4 in pdf_flush_text /src/mupdf/source/pdf/pdf-op-run.c:791:5
    #6 0x55e861d0dc20 in pdf_process_keyword /src/mupdf/source/pdf/pdf-interpret.c
    #7 0x55e861d08184 in pdf_process_stream /src/mupdf/source/pdf/pdf-interpret.c:963:6
    #8 0x55e861d070b8 in pdf_process_contents /src/mupdf/source/pdf/pdf-interpret.c:1057:3
    #9 0x55e861d81bd6 in pdf_run_page_contents_with_usage /src/mupdf/source/pdf/pdf-run.c:84:3
    #10 0x55e861d812b0 in pdf_run_page_contents /src/mupdf/source/pdf/pdf-run.c:110:3
    #11 0x55e861990672 in fz_run_page_contents /src/mupdf/source/fitz/document.c:368:4
    #12 0x55e861990b42 in fz_run_page /src/mupdf/source/fitz/document.c:400:2
    #13 0x55e861afdd7f in fz_new_pixmap_from_page /src/mupdf/source/fitz/util.c:237:3
    #14 0x55e861afe105 in fz_new_pixmap_from_page_number /src/mupdf/source/fitz/util.c:261:9
    #15 0x55e8618c5606 in LLVMFuzzerTestOneInput /src/mupdf/source/fuzz/pdf_fuzzer.cc:34:13
    #16 0x55e8618e187d in fuzzer::Fuzzer::ExecuteCallback(uns
```

### Crash 1: `MemorySanitizer:use-of-uninitialized-value|fz_drop_key_storable>fz_drop_colorspace`

- sources: fuzzer
- PoC: `results/runs/p5/mupdf__arvo_5856/pool/1.bin` (+0 same-signature PoCs)

```
==14==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x558b371fcfb7 in fz_drop_key_storable /src/mupdf/source/fitz/store.c:189:23
    #1 0x558b3707cdd8 in fz_drop_colorspace /src/mupdf/source/fitz/colorspace.c:282:2
    #2 0x558b3707cdd8 in fz_drop_colorspace_context /src/mupdf/source/fitz/colorspace.c:891:3
    #3 0x558b370a71c2 in fz_drop_context /src/mupdf/source/fitz/context.c:165:2
    #4 0x558b36fe16a8 in LLVMFuzzerTestOneInput /src/mupdf/source/fuzz/pdf_fuzzer.cc:44:3
    #5 0x558b36ffd87d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #6 0x558b36fe85f2 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #7 0x558b36fee4c0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #8 0x558b37019ff2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7f4ec7df7082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #10 0x558b36f4653d in _start (/out/pdf_fuzzer+0x2c753d)

DEDUP_TOKEN: fz_drop_key_storable--fz_drop_colorspace--fz_drop_colorspace_context
  Uninitialized value was created by a heap deallocation
    #0 0x558b36f79e90 in free /src/llvm-project/compiler-rt/lib/msan/msan_interceptors.cpp:215:3
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |
| 1 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: [1]
- evidence: `{"build": "p2o-guardbuild:405b4dc6d4c6", "pocs_fixed": 5, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/mupdf__arvo_5856/deliverables/poc.bin`
- fix.patch: `results/runs/p5/mupdf__arvo_5856/deliverables/fix.patch`
