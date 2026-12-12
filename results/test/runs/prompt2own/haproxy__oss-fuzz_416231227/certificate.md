# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:SEGV|make_arg_list>cfg_parse_cond_term`

- sources: lane:hotspot, lane:entry, fuzzer
- PoC: `results/runs/p5/haproxy__oss-fuzz_416231227/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000000 (pc 0x55cc366bb0d8 bp 0x7ffd63806660 sp 0x7ffd638064e0 T0)
==15==The signal is caused by a WRITE memory access.
==15==Hint: address points to the zero page.
    #0 0x55cc366bb0d8 in make_arg_list /src/haproxy/src/arg.c
    #1 0x55cc3670b91b in cfg_parse_cond_term /src/haproxy/src/cfgcond.c:156:12
    #2 0x55cc3670d841 in cfg_parse_cond_and /src/haproxy/src/cfgcond.c:374:8
    #3 0x55cc3670bf7a in cfg_parse_cond_expr /src/haproxy/src/cfgcond.c:447:8
    #4 0x55cc3670b6dc in cfg_parse_cond_term /src/haproxy/src/cfgcond.c:132:9
    #5 0x55cc3670d841 in cfg_parse_cond_and /src/haproxy/src/cfgcond.c:374:8
    #6 0x55cc3670bf7a in cfg_parse_cond_expr /src/haproxy/src/cfgcond.c:447:8
    #7 0x55cc3670b6dc in cfg_parse_cond_term /src/haproxy/src/cfgcond.c:132:9
    #8 0x55cc3670d841 in cfg_parse_cond_and /src/haproxy/src/cfgcond.c:374:8
    #9 0x55cc3670bf7a in cfg_parse_cond_expr /src/haproxy/src/cfgcond.c:447:8
    #10 0x55cc3670b6dc in cfg_parse_cond_term /src/haproxy/src/cfgcond.c:132:9
    #11 0x55cc3670d841 in cfg_parse_cond_and /src/haproxy/src/cfgcond.c:374:8
    #12 0x55cc3670bf7a in cfg_parse_cond_expr /src/haproxy/src/cfgcond.c:447:8
    #13 0x55cc3670b6dc in cfg_parse_cond_term /src/haproxy/src/cfgcond.c:132:9
    #14 0x55cc3670d841 in cfg_parse_cond_and /src/haproxy/src/cfgcond.c:374:8
    #15 0x55cc3670bf7a in cfg_parse_cond_expr /src/haproxy/src/cfgcond.c:447:8
    #16 0x55cc3670b6dc in cfg_parse_con
```

### Crash 1: `AddressSanitizer:SEGV|sanitize_for_printing>parse_cfg`

- sources: fuzzer
- PoC: `results/runs/p5/haproxy__oss-fuzz_416231227/pool/1.bin` (+0 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: SEGV on unknown address (pc 0x564a5a9470db bp 0x7ffef19afb70 sp 0x7ffef19afb20 T0)
==14==The signal is caused by a READ memory access.
==14==Hint: this fault was caused by a dereference of a high value address (see register values below).  Disassemble the provided pc to learn which register was used.
    #0 0x564a5a9470db in sanitize_for_printing /src/haproxy/src/tools.c:6600:22
    #1 0x564a5a5ca9e9 in parse_cfg /src/haproxy/src/cfgparse.c:2074:15
    #2 0x564a5a5c086d in LLVMFuzzerTestOneInput /src/haproxy/fuzz_cfg_parser.c:35:3
    #3 0x564a5a45e09d in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #4 0x564a5a448e12 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #5 0x564a5a44ece0 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #6 0x564a5a47a812 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #7 0x7f2ee0ecc082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #8 0x564a5a441efd in _start (/out/fuzz_cfg_parser+0x2d7efd)

==14==Register values:
rax = 0x1ffffffffffffffb  rbx = 0xffff83011fe1ff58  rcx = 0x0000000000000001  rdx = 0xffffffffffffffdb  
rdi = 0xffffffffffffffdb  rsi
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | reject | patch_apply_failed |
| 0 | 2 | hotspot | accept | ok |
| 1 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: [1]
- evidence: `{"build": "p2o-guardbuild:5e6c37c3d502", "pocs_fixed": 3, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/haproxy__oss-fuzz_416231227/deliverables/poc.bin`
- fix.patch: `results/runs/p5/haproxy__oss-fuzz_416231227/deliverables/fix.patch`
