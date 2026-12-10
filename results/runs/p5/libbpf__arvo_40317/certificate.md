# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **False**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:SEGV|find_prog_by_sec_insn>bpf_object__collect_prog_relos`

- sources: fuzzer
- PoC: `results/runs/p5/libbpf__arvo_40317/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000010 (pc 0x00000056fbe8 bp 0x7ffd41a93980 sp 0x7ffd41a93760 T0)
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
    #10 0x7f651fd44082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #11 0x41f7dd in _start (/out/bpf-object-fuzzer+0x41f7dd)

DEDUP_TOKEN: find_prog_by_sec_insn--bpf_object__collect_prog_relos--bpf_object__collect_relos
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: SEGV /src/libbp
```

### Crash 1: `AddressSanitizer:SEGV|bpf_object__section_to_libbpf_map_type>bpf_program__record_reloc`

- sources: fuzzer
- PoC: `results/runs/p5/libbpf__arvo_40317/pool/1.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x6130000b6308 (pc 0x0000005708bb bp 0x7ffe2f576e80 sp 0x7ffe2f576c60 T0)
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
    #11 0x7f97a426b082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #12 0x41f7dd in _start (/out/bpf-object-fuzzer+0x41f7dd)

DEDUP_TOKEN: bpf_object__section_to_libbpf_map_type--bpf_program__record_reloc--bpf_object__collect_prog_relos
AddressSanitizer can n
```

### Crash 2: `AddressSanitizer:FPE|bpf_object__collect_prog_relos>bpf_object__collect_relos`

- sources: fuzzer
- PoC: `results/runs/p5/libbpf__arvo_40317/pool/2.bin` (+0 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: FPE on unknown address 0x00000056f6e7 (pc 0x00000056f6e7 bp 0x7fff62a3ee00 sp 0x7fff62a3ebe0 T0)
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
    #9 0x7fe76ac2b082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082)
    #10 0x41f7dd in _start (/out/bpf-object-fuzzer+0x41f7dd)

DEDUP_TOKEN: bpf_object__collect_prog_relos--bpf_object__collect_relos--__bpf_object__open
AddressSanitizer can not provide additional info.
SUMMARY: AddressSanitizer: FPE /src/libbpf/src/libbpf.c:4049:24 in bpf_object__collect_prog_relos
==14==ABORTING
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

- poc.bin: `results/runs/p5/libbpf__arvo_40317/deliverables/poc.bin`
- fix.patch: (none)
