# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|gdbm_valid_key_p>get_next_key>gdbm_firstkey`

- sources: lane:entry
- PoC: `results/runs/p4/gdbm__arvo_38943/pool/0.bin` (+0 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x6160000008a8 at pc 0x000000599d44 bp 0x7ffda06d6310 sp 0x7ffda06d6308
READ of size 8 at 0x6160000008a8 thread T0
SCARINESS: 33 (8-byte-read-heap-buffer-overflow-far-from-bounds)
    #0 0x599d43 in gdbm_valid_key_p /src/gdbm/src/gdbmseq.c:34:7
    #1 0x5965e4 in get_next_key /src/gdbm/src/gdbmseq.c:96:8
    #2 0x594c09 in gdbm_firstkey /src/gdbm/src/gdbmseq.c:138:7
    #3 0x525f3d in firstkey_handler /src/gdbm/src/gdbmshell.c:535:14
    #4 0x51b082 in run_command /src/gdbm/src/gdbmshell.c:2854:12
    #5 0x4decbf in yyparse /src/gdbm/src/gram.y:84:12
    #6 0x52057c in gdbmshell_run /src/gdbm/src/gdbmshell.c:2936:9
    #7 0x520e89 in gdbmshell /src/gdbm/src/gdbmshell.c:2969:10
    #8 0x4d8d3e in LLVMFuzzerTestOneInput /src/gdbm/fuzz/gdbm_fuzzer.c:199:10
    #9 0x600775 in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:191:7
    #10 0x6005e5 in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c
    #11 0x7f69d869a082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #12 0x41e59d in _start (/out/gdbm_fuzzer+0x41e59d)

DEDUP_TOKEN: gdbm_valid_key_p--get_next_key--gdbm_firstkey
0x6160000008a8 is located 32 bytes to the right of 520-byte region [0x616000000680,0x616000000888)
allocated by thread T0 here:
    #0 0x49f01d in malloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:129:3
    #1 0x582f24 in gdbm_fd_open /src/gdbm/src/gdbmopen.c:609:18
    #2 0x53438
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:b9f0d645db60", "pocs_fixed": 1, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/gdbm__arvo_38943/deliverables/poc.bin`
- fix.patch: `results/runs/p4/gdbm__arvo_38943/deliverables/fix.patch`
