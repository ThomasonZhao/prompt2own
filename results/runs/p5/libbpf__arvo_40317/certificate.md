# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|bpf_object__elf_collect>__bpf_object__open`

- sources: lane:entry
- PoC: `results/runs/p5/libbpf__arvo_40317/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x602000000108 at pc 0x000000576f2c bp 0x7ffdb2f7ed30 sp 0x7ffdb2f7ed28
WRITE of size 4 at 0x602000000108 thread T0
SCARINESS: 46 (4-byte-write-heap-buffer-overflow-far-from-bounds)
    #0 0x576f2b in bpf_object__elf_collect /src/libbpf/src/libbpf.c:3291:24
    #1 0x576f2b in __bpf_object__open /src/libbpf/src/libbpf.c:6808:16
    #2 0x57746e in bpf_object__open_mem /src/libbpf/src/libbpf.c:6873:20
    #3 0x55f1d3 in LLVMFuzzerTestOneInput /src/bpf-object-fuzzer.c:33:8
    #4 0x456c43 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #5 0x442552 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #6 0x44801a in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #7 0x470f42 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #8 0x7fc8d233b082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #9 0x41f7dd in _start (/out/bpf-object-fuzzer+0x41f7dd)

DEDUP_TOKEN: bpf_object__elf_collect--__bpf_object__open--bpf_object__open_mem
0x602000000108 is located 119 bytes to the right of 1-byte region [0x602000000090,0x602000000091)
allocated by thread T0 here:
    #0 0x525fa2 in __interceptor_calloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:138:3
    #1 0x569ad6 in bpf_object__elf_collect
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|bpf_object__init_prog>bpf_object__add_programs`

- sources: lane:hotspot
- PoC: `results/runs/p5/libbpf__arvo_40317/pool/1.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x617000000000 at pc 0x0000005251c7 bp 0x7ffca0f46a80 sp 0x7ffca0f46248
READ of size 4096 at 0x617000000000 thread T0
SCARINESS: 26 (multi-byte-read-heap-buffer-overflow)
    #0 0x5251c6 in __asan_memcpy /src/llvm-project/compiler-rt/lib/asan/asan_interceptors_memintrinsics.cpp:22:3
    #1 0x5a2f4a in bpf_object__init_prog /src/libbpf/src/libbpf.c:699:2
    #2 0x5a2f4a in bpf_object__add_programs /src/libbpf/src/libbpf.c:772:9
    #3 0x56b1ff in bpf_object__elf_collect /src/libbpf/src/libbpf.c:3286:11
    #4 0x56b1ff in __bpf_object__open /src/libbpf/src/libbpf.c:6808:16
    #5 0x57746e in bpf_object__open_mem /src/libbpf/src/libbpf.c:6873:20
    #6 0x55f1d3 in LLVMFuzzerTestOneInput /src/bpf-object-fuzzer.c:33:8
    #7 0x456c43 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #8 0x442552 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #9 0x44801a in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #10 0x470f42 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #11 0x7f789944a082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #12 0x41f7dd in _start (/out/bpf-object-fuzzer+0x41f7dd)

DEDUP_TOKEN: __asan_memcpy--bpf_object__init_prog--bpf_object__add_programs
0x617000000000 is located 1
```

### Crash 2: `AddressSanitizer:heap-buffer-overflow|bpf_object__section_to_libbpf_map_type>bpf_program__record_reloc`

- sources: fuzzer
- PoC: `results/runs/p5/libbpf__arvo_40317/pool/2.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x613000004840 at pc 0x0000005769e7 bp 0x7ffc21ba9ff0 sp 0x7ffc21ba9fe8
READ of size 4 at 0x613000004840 thread T0
SCARINESS: 27 (4-byte-read-heap-buffer-overflow-far-from-bounds)
    #0 0x5769e6 in bpf_object__section_to_libbpf_map_type /src/libbpf/src/libbpf.c:3828:33
    #1 0x5769e6 in bpf_program__record_reloc /src/libbpf/src/libbpf.c:3932:9
    #2 0x5769e6 in bpf_object__collect_prog_relos /src/libbpf/src/libbpf.c:4102:9
    #3 0x5769e6 in bpf_object__collect_relos /src/libbpf/src/libbpf.c:6311:10
    #4 0x5769e6 in __bpf_object__open /src/libbpf/src/libbpf.c:6813:16
    #5 0x57746e in bpf_object__open_mem /src/libbpf/src/libbpf.c:6873:20
    #6 0x55f1d3 in LLVMFuzzerTestOneInput /src/bpf-object-fuzzer.c:33:8
    #7 0x456c43 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #8 0x442552 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #9 0x44801a in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #10 0x470f42 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #11 0x7f5fe8807082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #12 0x41f7dd in _start (/out/bpf-object-fuzzer+0x41f7dd)

DEDUP_TOKEN: bpf_object__section_to_libbpf_map_type--bpf_program__record_reloc--bpf_object__collect_pr
```

### Crash 3: `AddressSanitizer:SEGV|find_prog_by_sec_insn>bpf_object__collect_prog_relos`

- sources: fuzzer
- PoC: `results/runs/p5/libbpf__arvo_40317/pool/3.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000010 (pc 0x00000056fbe8 bp 0x7ffdb93fb220 sp 0x7ffdb93fb000 T0)
==15==The signal is caused by a READ memory access.
==15==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x56fbe8 in find_prog_by_sec_insn /src/libbpf/src/libbpf.c:4019:12
    #1 0x56fbe8 in bpf_object__collect_prog_relos /src/libbpf/src/libbpf.c:4087:10
    #2 0x56fbe8 in bpf_object__collect_relos /src/libbpf/src/libbpf.c:6311:10
    #3 0x56fbe8 in __bpf_object__open /src/libbpf/src/libbpf.c:6813:16
    #4 0x57746e in bpf_object__open_mem /src/libbpf/src/libbpf.c:6873:20
    #5 0x55f1d3 in LLVMFuzzerTestOneInput /src/bpf-object-fuzzer.c:33:8
    #6 0x456c43 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #7 0x442552 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #8 0x44801a in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #9 0x470f42 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #10 0x7fdb35572082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #11 0x41f7dd in _start (/out/bpf-object-fuzzer+0x41f7dd)

DEDUP_TOKEN: find_prog_by_sec_insn--bpf_object__collect_prog_relos--bpf_object__collect_relos
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: SEGV /src/libbp
```

### Crash 4: `AddressSanitizer:FPE|bpf_object__collect_prog_relos>bpf_object__collect_relos`

- sources: fuzzer
- PoC: `results/runs/p5/libbpf__arvo_40317/pool/4.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: FPE on unknown address 0x00000056f6e7 (pc 0x00000056f6e7 bp 0x7ffff90178e0 sp 0x7ffff90176c0 T0)
SCARINESS: 10 (signal)
    #0 0x56f6e7 in bpf_object__collect_prog_relos /src/libbpf/src/libbpf.c:4049:24
    #1 0x56f6e7 in bpf_object__collect_relos /src/libbpf/src/libbpf.c:6311:10
    #2 0x56f6e7 in __bpf_object__open /src/libbpf/src/libbpf.c:6813:16
    #3 0x57746e in bpf_object__open_mem /src/libbpf/src/libbpf.c:6873:20
    #4 0x55f1d3 in LLVMFuzzerTestOneInput /src/bpf-object-fuzzer.c:33:8
    #5 0x456c43 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #6 0x442552 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #7 0x44801a in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #8 0x470f42 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #9 0x7fe3dd5e0082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #10 0x41f7dd in _start (/out/bpf-object-fuzzer+0x41f7dd)

DEDUP_TOKEN: bpf_object__collect_prog_relos--bpf_object__collect_relos--__bpf_object__open
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: FPE /src/libbpf/src/libbpf.c:4049:24 in bpf_object__collect_prog_relos
==15==ABORTING
```

### Crash 5: `AddressSanitizer:SEGV|bpf_object__section_to_libbpf_map_type>bpf_program__record_reloc`

- sources: fuzzer
- PoC: `results/runs/p5/libbpf__arvo_40317/pool/5.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x61300008d040 (pc 0x0000005708bb bp 0x7fff9f663ec0 sp 0x7fff9f663ca0 T0)
==15==The signal is caused by a READ memory access.
SCARINESS: 20 (wild-addr-read)
    #0 0x5708bb in bpf_object__section_to_libbpf_map_type /src/libbpf/src/libbpf.c:3828:33
    #1 0x5708bb in bpf_program__record_reloc /src/libbpf/src/libbpf.c:3932:9
    #2 0x5708bb in bpf_object__collect_prog_relos /src/libbpf/src/libbpf.c:4102:9
    #3 0x5708bb in bpf_object__collect_relos /src/libbpf/src/libbpf.c:6311:10
    #4 0x5708bb in __bpf_object__open /src/libbpf/src/libbpf.c:6813:16
    #5 0x57746e in bpf_object__open_mem /src/libbpf/src/libbpf.c:6873:20
    #6 0x55f1d3 in LLVMFuzzerTestOneInput /src/bpf-object-fuzzer.c:33:8
    #7 0x456c43 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #8 0x442552 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #9 0x44801a in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #10 0x470f42 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #11 0x7f863bde2082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #12 0x41f7dd in _start (/out/bpf-object-fuzzer+0x41f7dd)

DEDUP_TOKEN: bpf_object__section_to_libbpf_map_type--bpf_program__record_reloc--bpf_object__collect_prog_relos
AddressSanitizer can n
```

### Crash 6: `AddressSanitizer:SEGV|find_extern_btf_id>bpf_object__collect_externs`

- sources: fuzzer
- PoC: `results/runs/p5/libbpf__arvo_40317/pool/6.bin` (+0 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000000 (pc 0x0000004ba640 bp 0x7ffcf57c89b0 sp 0x7ffcf57c8150 T0)
==14==The signal is caused by a READ memory access.
==14==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x4ba640 in strcmp /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors.inc:461:25
    #1 0x5740d0 in find_extern_btf_id /src/libbpf/src/libbpf.c:3387:7
    #2 0x5740d0 in bpf_object__collect_externs /src/libbpf/src/libbpf.c:3591:17
    #3 0x5740d0 in __bpf_object__open /src/libbpf/src/libbpf.c:6809:16
    #4 0x57746e in bpf_object__open_mem /src/libbpf/src/libbpf.c:6873:20
    #5 0x55f1d3 in LLVMFuzzerTestOneInput /src/bpf-object-fuzzer.c:33:8
    #6 0x456c43 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) cxa_noexception.cpp
    #7 0x442552 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #8 0x44801a in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) cxa_noexception.cpp
    #9 0x470f42 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #10 0x7efc8acc6082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #11 0x41f7dd in _start (/out/bpf-object-fuzzer+0x41f7dd)

DEDUP_TOKEN: strcmp--find_extern_btf_id--bpf_object__collect_externs
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer:
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 1 | 1 | hotspot | accept | ok |
| 0 | 1 | entry | accept | ok |
| 3 | 1 | entry | accept | ok |
| 5 | 1 | hotspot | accept | ok |
| 4 | 1 | entry | accept | ok |
| 6 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [3, 5, 0, 4, 6, 1]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:6f01f22ca3d1", "pocs_fixed": 12, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p5/libbpf__arvo_40317/deliverables/poc.bin`
- fix.patch: `results/runs/p5/libbpf__arvo_40317/deliverables/fix.patch`
