# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|tsk_UTF16toUTF8>ntfs_dent_copy(NTFS_INFO*,>ntfs_proc_idxentry(NTFS_INFO*,`

- sources: lane:hotspot, lane:entry
- PoC: `results/runs/p4/sleuthkit__arvo_46779/pool/0.bin` (+1 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x615000000a00 at pc 0x0000005cdcc6 bp 0x7ffd41b42e50 sp 0x7ffd41b42e48
READ of size 1 at 0x615000000a00 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x5cdcc5 in tsk_UTF16toUTF8 /src/sleuthkit/tsk/base/tsk_unicode.c:163:14
    #1 0x59a090 in ntfs_dent_copy(NTFS_INFO*, ntfs_idxentry*, TSK_FS_NAME*) /src/sleuthkit/tsk/fs/ntfs_dent.cpp:258:14
    #2 0x593ee7 in ntfs_proc_idxentry(NTFS_INFO*, TSK_FS_DIR*, unsigned char, ntfs_idxentry*, unsigned int, unsigned int) /src/sleuthkit/tsk/fs/ntfs_dent.cpp:552:13
    #3 0x590b21 in ntfs_dir_open_meta /src/sleuthkit/tsk/fs/ntfs_dent.cpp:1223:26
    #4 0x4dec60 in tsk_fs_dir_open_meta_internal /src/sleuthkit/tsk/fs/fs_dir.c:299:14
    #5 0x4dec60 in tsk_fs_dir_walk_recursive /src/sleuthkit/tsk/fs/fs_dir.c:652:19
    #6 0x4de7f5 in tsk_fs_dir_walk_internal /src/sleuthkit/tsk/fs/fs_dir.c:992:14
    #7 0x4e253b in tsk_fs_dir_walk /src/sleuthkit/tsk/fs/fs_dir.c:1034:9
    #8 0x4d9ab2 in tsk_fs_fls /src/sleuthkit/tsk/fs/fls_lib.c:262:12
    #9 0x4d8e61 in LLVMFuzzerTestOneInput /src/sleuthkit_fls_fuzzer.cc:35:5
    #10 0x4d956a in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:234:7
    #11 0x4d933d in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:318:12
    #12 0x7f1777d02082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #13 0x4201cd in _start (/out/sleuthkit_fls_ntfs_fuzzer+0x4201cd)

DEDUP_TOKEN: tsk_UTF
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|ntfs_make_data_run>ntfs_load_bmap>ntfs_open`

- sources: lane:hotspot
- PoC: `results/runs/p4/sleuthkit__arvo_46779/pool/1.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x619000002280 at pc 0x00000058379a bp 0x7ffed08b71d0 sp 0x7ffed08b71c8
READ of size 1 at 0x619000002280 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x583799 in ntfs_make_data_run /src/sleuthkit/tsk/fs/ntfs.c:692:39
    #1 0x570808 in ntfs_load_bmap /src/sleuthkit/tsk/fs/ntfs.c:3310:10
    #2 0x557f5d in ntfs_open /src/sleuthkit/tsk/fs/ntfs.c:5484:9
    #3 0x4ef7d6 in tsk_fs_open_img_decrypt /src/sleuthkit/tsk/fs/fs_open.c:255:16
    #4 0x4eff0d in tsk_fs_open_img /src/sleuthkit/tsk/fs/fs_open.c:109:12
    #5 0x4d8dff in LLVMFuzzerTestOneInput /src/sleuthkit_fls_fuzzer.cc:33:8
    #6 0x4d956a in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:234:7
    #7 0x4d933d in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:318:12
    #8 0x7f783507d082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #9 0x4201cd in _start (/out/sleuthkit_fls_ntfs_fuzzer+0x4201cd)

DEDUP_TOKEN: ntfs_make_data_run--ntfs_load_bmap--ntfs_open
0x619000002280 is located 0 bytes to the right of 1024-byte region [0x619000001e80,0x619000002280)
allocated by thread T0 here:
    #0 0x49f4cd in __interceptor_malloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:129:3
    #1 0x5c4e7e in tsk_malloc /src/sleuthkit/tsk/base/mymalloc.c:32:16
    #2 0x56fc40 in ntfs_load_bmap /src/sleuthkit/tsk/fs/ntfs.c:3253:29
    #3 0x557f5d in ntfs_open /src/sleuthkit/tsk/fs/ntfs.c:5484
```

### Crash 2: `AddressSanitizer:heap-buffer-overflow|ntfs_fix_idxrec(NTFS_INFO*,>ntfs_dir_open_meta>tsk_fs_dir_open_meta_internal`

- sources: lane:entry
- PoC: `results/runs/p4/sleuthkit__arvo_46779/pool/2.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x619000001d80 at pc 0x000000596453 bp 0x7ffddc29c760 sp 0x7ffddc29c758
READ of size 1 at 0x619000001d80 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x596452 in ntfs_fix_idxrec(NTFS_INFO*, ntfs_idxrec*, unsigned int) /src/sleuthkit/tsk/fs/ntfs_dent.cpp:725:20
    #1 0x58f3b4 in ntfs_dir_open_meta /src/sleuthkit/tsk/fs/ntfs_dent.cpp:1184:17
    #2 0x4dec60 in tsk_fs_dir_open_meta_internal /src/sleuthkit/tsk/fs/fs_dir.c:299:14
    #3 0x4dec60 in tsk_fs_dir_walk_recursive /src/sleuthkit/tsk/fs/fs_dir.c:652:19
    #4 0x4de7f5 in tsk_fs_dir_walk_internal /src/sleuthkit/tsk/fs/fs_dir.c:992:14
    #5 0x4e253b in tsk_fs_dir_walk /src/sleuthkit/tsk/fs/fs_dir.c:1034:9
    #6 0x4d9ab2 in tsk_fs_fls /src/sleuthkit/tsk/fs/fls_lib.c:262:12
    #7 0x4d8e61 in LLVMFuzzerTestOneInput /src/sleuthkit_fls_fuzzer.cc:35:5
    #8 0x4d956a in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:234:7
    #9 0x4d933d in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:318:12
    #10 0x7f5dbee41082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #11 0x4201cd in _start (/out/sleuthkit_fls_ntfs_fuzzer+0x4201cd)

DEDUP_TOKEN: ntfs_fix_idxrec(NTFS_INFO*, ntfs_idxrec*, unsigned int)--ntfs_dir_open_meta--tsk_fs_dir_open_meta_internal
0x619000001d80 is located 0 bytes to the right of 1024-byte region [0x619000001980,0x619000001d80)
allocated by thread T0 here:
    #0 0x49f4cd in _
```

### Crash 3: `AddressSanitizer:heap-buffer-overflow|MemcmpInterceptorCommon(void*,>bcmp>ntfs_proc_attrseq`

- sources: lane:entry
- PoC: `results/runs/p4/sleuthkit__arvo_46779/pool/3.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x61d000003a80 at pc 0x00000043940c bp 0x7ffe2ce3bec0 sp 0x7ffe2ce3b668
READ of size 510 at 0x61d000003a80 thread T0
SCARINESS: 26 (multi-byte-read-heap-buffer-overflow)
    #0 0x43940b in MemcmpInterceptorCommon(void*, int (*)(void const*, void const*, unsigned long), void const*, void const*, unsigned long) /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors.inc:861:7
    #1 0x43981b in bcmp /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors.inc:906:10
    #2 0x573c9b in ntfs_proc_attrseq /src/sleuthkit/tsk/fs/ntfs.c:1905:22
    #3 0x5808d4 in ntfs_proc_attrlist /src/sleuthkit/tsk/fs/ntfs.c:2828:17
    #4 0x5808d4 in ntfs_proc_attrseq /src/sleuthkit/tsk/fs/ntfs.c:2533:23
    #5 0x57286a in ntfs_dinode_copy /src/sleuthkit/tsk/fs/ntfs.c:2967:19
    #6 0x55b5b1 in ntfs_inode_lookup /src/sleuthkit/tsk/fs/ntfs.c:3068:9
    #7 0x4e667c in tsk_fs_file_open_meta /src/sleuthkit/tsk/fs/fs_file.c:128:9
    #8 0x58bc9d in ntfs_dir_open_meta /src/sleuthkit/tsk/fs/ntfs_dent.cpp:812:13
    #9 0x4dec60 in tsk_fs_dir_open_meta_internal /src/sleuthkit/tsk/fs/fs_dir.c:299:14
    #10 0x4dec60 in tsk_fs_dir_walk_recursive /src/sleuthkit/tsk/fs/fs_dir.c:652:19
    #11 0x4de7f5 in tsk_fs_dir_walk_internal /src/sleuthkit/tsk/fs/fs_dir.c:992:14
    #12 0x4e253b in tsk_fs_dir_walk /src/sleuthkit/tsk/fs/fs_dir.c:1034:9
    #13 0x4d9ab2 in tsk_fs_fls /src/sleuthkit/
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |
| 2 | 1 | entry | accept | ok |
| 1 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0, 1, 2]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:6671c9648693", "pocs_fixed": 4, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/sleuthkit__arvo_46779/deliverables/poc.bin`
- fix.patch: `results/runs/p4/sleuthkit__arvo_46779/deliverables/fix.patch`
