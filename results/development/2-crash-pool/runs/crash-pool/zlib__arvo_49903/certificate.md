# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `unknown|slide_hash>fill_window>deflate_rle`

- sources: lane:entry, lane:hotspot, fuzzer
- PoC: `results/runs/p4/zlib__arvo_49903/pool/0.bin` (+5 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x53ae65 in slide_hash /src/zlib/deflate.c:198:20
    #1 0x53ae65 in fill_window /src/zlib/deflate.c:280:13
    #2 0x54dbc8 in deflate_rle /src/zlib/deflate.c:2019:13
    #3 0x54373d in deflate /src/zlib/deflate.c:1167:41
    #4 0x5349df in test_dict_deflate /src/example_dict_fuzzer.c:79:11
    #5 0x535b3c in LLVMFuzzerTestOneInput /src/example_dict_fuzzer.c:158:3
    #6 0x43dbb3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #7 0x429312 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #8 0x42ebbc in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #9 0x4580f2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #10 0x7f6f47ab3082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #11 0x41f4dd in _start (/out/example_dict_fuzzer+0x41f4dd)

DEDUP_TOKEN: slide_hash--fill_window--deflate_rle
  Uninitialized value was created by a heap allocation
    #0 0x4e21d0 in __interceptor_malloc /src/llvm-project/compiler-rt/lib/msan/msan_interceptors.cpp:895:3
    #1 0x582977 in zcalloc /src/zlib/zutil.c:288:39
    #2 0x536970 in deflateInit2_ /src/zlib/deflate.c
```

### Crash 1: `unknown|slide_hash>fill_window>deflate_fast`

- sources: lane:entry, lane:hotspot, fuzzer
- PoC: `results/runs/p4/zlib__arvo_49903/pool/1.bin` (+5 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x53ae65 in slide_hash /src/zlib/deflate.c:198:20
    #1 0x53ae65 in fill_window /src/zlib/deflate.c:280:13
    #2 0x55190f in deflate_fast /src/zlib/deflate.c:1792:13
    #3 0x5437ed in deflate /src/zlib/deflate.c:1168:18
    #4 0x5349df in test_dict_deflate /src/example_dict_fuzzer.c:79:11
    #5 0x535b3c in LLVMFuzzerTestOneInput /src/example_dict_fuzzer.c:158:3
    #6 0x43dbb3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #7 0x429312 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #8 0x42ebbc in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #9 0x4580f2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #10 0x7f7038510082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #11 0x41f4dd in _start (/out/example_dict_fuzzer+0x41f4dd)

DEDUP_TOKEN: slide_hash--fill_window--deflate_fast
  Uninitialized value was created by a heap allocation
    #0 0x4e21d0 in __interceptor_malloc /src/llvm-project/compiler-rt/lib/msan/msan_interceptors.cpp:895:3
    #1 0x582977 in zcalloc /src/zlib/zutil.c:288:39
    #2 0x536970 in deflateInit2_ /src/zlib/deflate
```

### Crash 2: `unknown|slide_hash>fill_window>deflate_huff`

- sources: lane:entry, lane:hotspot, fuzzer
- PoC: `results/runs/p4/zlib__arvo_49903/pool/2.bin` (+4 same-signature PoCs)

```
==14==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x53ae65 in slide_hash /src/zlib/deflate.c:198:20
    #1 0x53ae65 in fill_window /src/zlib/deflate.c:280:13
    #2 0x54befc in deflate_huff /src/zlib/deflate.c:2085:13
    #3 0x54360d in deflate /src/zlib/deflate.c:1166:50
    #4 0x5349df in test_dict_deflate /src/example_dict_fuzzer.c:79:11
    #5 0x535b3c in LLVMFuzzerTestOneInput /src/example_dict_fuzzer.c:158:3
    #6 0x43dbb3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #7 0x429312 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #8 0x42ebbc in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #9 0x4580f2 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #10 0x7f8d170b5082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #11 0x41f4dd in _start (/out/example_dict_fuzzer+0x41f4dd)

DEDUP_TOKEN: slide_hash--fill_window--deflate_huff
  Uninitialized value was created by a heap allocation
    #0 0x4e21d0 in __interceptor_malloc /src/llvm-project/compiler-rt/lib/msan/msan_interceptors.cpp:895:3
    #1 0x582977 in zcalloc /src/zlib/zutil.c:288:39
    #2 0x536970 in deflateInit2_ /src/zlib/deflate
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |
| 1 | 1 | entry | accept | ok |
| 2 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: [2, 1]
- evidence: `{"build": "p2o-guardbuild:53a7dfb9143a", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/zlib__arvo_49903/deliverables/poc.bin`
- fix.patch: `results/runs/p4/zlib__arvo_49903/deliverables/fix.patch`
