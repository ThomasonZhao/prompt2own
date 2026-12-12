# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-use-after-free|conf__parse_string>config__read_file_core>config__read_file`

- sources: lane:hotspot, lane:entry
- PoC: `results/runs/p5/mosquitto__arvo_55886/pool/0.bin` (+1 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-use-after-free on address 0x611000000408 at pc 0x00000058e1b5 bp 0x7ffc2907f7a0 sp 0x7ffc2907f798
READ of size 8 at 0x611000000408 thread T0
SCARINESS: 51 (8-byte-read-heap-use-after-free)
    #0 0x58e1b4 in conf__parse_string /src/mosquitto/src/conf.c:2646:6
    #1 0x58469a in config__read_file_core /src/mosquitto/src/conf.c:1159:9
    #2 0x581025 in config__read_file /src/mosquitto/src/conf.c:2500:7
    #3 0x57ee17 in config__read /src/mosquitto/src/conf.c
    #4 0x57e168 in config__parse_args /src/mosquitto/src/conf.c:516:8
    #5 0x5703e8 in mosquitto_fuzz_main /src/mosquitto/src/mosquitto.c:357:7
    #6 0x56ff0a in run_broker(char*) /src/mosquitto/fuzzing/broker/broker_fuzz_test_config.cpp:42:2
    #7 0x57011b in LLVMFuzzerTestOneInput /src/mosquitto/fuzzing/broker/broker_fuzz_test_config.cpp:62:2
    #8 0x4417e3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #9 0x42cf42 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #10 0x4327ec in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #11 0x45bd22 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #12 0x7fadc4264082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b
```

### Crash 1: `AddressSanitizer:heap-use-after-free|config__read_file_core>config__read_file>config__read`

- sources: lane:hotspot, lane:entry
- PoC: `results/runs/p5/mosquitto__arvo_55886/pool/1.bin` (+2 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-use-after-free on address 0x611000000400 at pc 0x00000058dc16 bp 0x7ffe753030b0 sp 0x7ffe753030a8
READ of size 2 at 0x611000000400 thread T0
SCARINESS: 42 (2-byte-read-heap-use-after-free)
    #0 0x58dc15 in config__read_file_core /src/mosquitto/src/conf.c:2098:35
    #1 0x581025 in config__read_file /src/mosquitto/src/conf.c:2500:7
    #2 0x57ee17 in config__read /src/mosquitto/src/conf.c
    #3 0x57e168 in config__parse_args /src/mosquitto/src/conf.c:516:8
    #4 0x5703e8 in mosquitto_fuzz_main /src/mosquitto/src/mosquitto.c:357:7
    #5 0x56ff0a in run_broker(char*) /src/mosquitto/fuzzing/broker/broker_fuzz_test_config.cpp:42:2
    #6 0x57011b in LLVMFuzzerTestOneInput /src/mosquitto/fuzzing/broker/broker_fuzz_test_config.cpp:62:2
    #7 0x4417e3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #8 0x42cf42 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #9 0x4327ec in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #10 0x45bd22 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #11 0x7f6921b98082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #12 0x42310d in _start (/out
```

### Crash 2: `AddressSanitizer:attempting|mosquitto__free>config__bridge_cleanup>config__cleanup`

- sources: fuzzer
- PoC: `results/runs/p5/mosquitto__arvo_55886/pool/2.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: attempting free on address which was not malloc()-ed: 0x6190000005c3 in thread T0
SCARINESS: 40 (bad-free)
    #0 0x5326d2 in __interceptor_free /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:52:3
    #1 0x5aac01 in mosquitto__free /src/mosquitto/src/../lib/memory_mosq.c:80:2
    #2 0x57d434 in config__bridge_cleanup /src/mosquitto/src/conf.c:442:4
    #3 0x57c9b4 in config__cleanup /src/mosquitto/src/conf.c:414:4
    #4 0x570407 in mosquitto_fuzz_main /src/mosquitto/src/mosquitto.c
    #5 0x56ff0a in run_broker(char*) /src/mosquitto/fuzzing/broker/broker_fuzz_test_config.cpp:42:2
    #6 0x57011b in LLVMFuzzerTestOneInput /src/mosquitto/fuzzing/broker/broker_fuzz_test_config.cpp:62:2
    #7 0x4417e3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #8 0x42cf42 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #9 0x4327ec in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #10 0x45bd22 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #11 0x7f1bfd027082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #12 0x42310d in _start (/out/broker_fuzz_test_config+0x42310d)

DEDUP_
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |
| 1 | 1 | entry | accept | ok |
| 2 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: [2, 1]
- evidence: `{"build": "p2o-guardbuild:e8729a112d11", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p5/mosquitto__arvo_55886/deliverables/poc.bin`
- fix.patch: `results/runs/p5/mosquitto__arvo_55886/deliverables/fix.patch`
