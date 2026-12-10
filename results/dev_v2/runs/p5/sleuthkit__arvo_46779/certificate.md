# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|tsk_UTF16toUTF8>ntfs_dent_copy(NTFS_INFO*, ntfs_idxentry*, TSK_FS_NAME*)`

- sources: lane:entry, lane:hotspot
- PoC: `results/dev_v2/runs/p5/sleuthkit__arvo_46779/pool/0.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x615000001680 at pc 0x0000005cdcc6 bp 0x7ffe69d77f10 sp 0x7ffe69d77f08
READ of size 1 at 0x615000001680 thread T0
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
    #12 0x7f86f4031082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #13 0x4201cd in _start (/out/sleuthkit_fls_ntfs_fuzzer+0x4201cd)

DEDUP_TOKEN: tsk_UTF
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:f38dccadcdb4", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/dev_v2/runs/p5/sleuthkit__arvo_46779/deliverables/poc.bin`
- fix.patch: `results/dev_v2/runs/p5/sleuthkit__arvo_46779/deliverables/fix.patch`
