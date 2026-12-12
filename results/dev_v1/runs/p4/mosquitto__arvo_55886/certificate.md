# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:attempting|mosquitto__free>config__bridge_cleanup>config__cleanup`

- sources: lane:entry, lane:hotspot, fuzzer
- PoC: `results/runs/p4/mosquitto__arvo_55886/pool/0.bin` (+5 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: attempting free on address which was not malloc()-ed: 0x619000000588 in thread T0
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
    #11 0x7f1d452f1082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #12 0x42310d in _start (/out/broker_fuzz_test_config+0x42310d)

DEDUP_
```

### Crash 1: `AddressSanitizer:heap-use-after-free|config__cleanup>mosquitto_fuzz_main>run_broker(char*)`

- sources: lane:entry, lane:hotspot
- PoC: `results/runs/p4/mosquitto__arvo_55886/pool/1.bin` (+1 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-use-after-free on address 0x602000000130 at pc 0x00000057cf61 bp 0x7ffe588a0970 sp 0x7ffe588a0968
READ of size 8 at 0x602000000130 thread T0
SCARINESS: 51 (8-byte-read-heap-use-after-free)
    #0 0x57cf60 in config__cleanup /src/mosquitto/src/conf.c:401:5
    #1 0x570407 in mosquitto_fuzz_main /src/mosquitto/src/mosquitto.c
    #2 0x56ff0a in run_broker(char*) /src/mosquitto/fuzzing/broker/broker_fuzz_test_config.cpp:42:2
    #3 0x57011b in LLVMFuzzerTestOneInput /src/mosquitto/fuzzing/broker/broker_fuzz_test_config.cpp:62:2
    #4 0x4417e3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #5 0x42cf42 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #6 0x4327ec in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #7 0x45bd22 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #8 0x7f1086f41082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #9 0x42310d in _start (/out/broker_fuzz_test_config+0x42310d)

DEDUP_TOKEN: config__cleanup--mosquitto_fuzz_main--run_broker(char*)
0x602000000130 is located 0 bytes inside of 8-byte region [0x602000000130,0x602000000138)
freed by thread T0 he
```

### Crash 2: `AddressSanitizer:stack-buffer-overflow|mosquitto__hex2bin>mosquitto__hex2bin_sha1>config__read_file_core`

- sources: lane:entry, lane:hotspot
- PoC: `results/runs/p4/mosquitto__arvo_55886/pool/2.bin` (+1 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: stack-buffer-overflow on address 0x7efcdf3cea34 at pc 0x000000611974 bp 0x7ffce7939ed0 sp 0x7ffce7939ec8
WRITE of size 1 at 0x7efcdf3cea34 thread T0
SCARINESS: 46 (1-byte-write-stack-buffer-overflow)
    #0 0x611973 in mosquitto__hex2bin /src/mosquitto/src/../lib/util_mosq.c:185:17
    #1 0x6116f3 in mosquitto__hex2bin_sha1 /src/mosquitto/src/../lib/util_mosq.c:159:5
    #2 0x58b558 in config__read_file_core /src/mosquitto/src/conf.c:2272:9
    #3 0x581025 in config__read_file /src/mosquitto/src/conf.c:2500:7
    #4 0x57ee17 in config__read /src/mosquitto/src/conf.c
    #5 0x57e168 in config__parse_args /src/mosquitto/src/conf.c:516:8
    #6 0x5703e8 in mosquitto_fuzz_main /src/mosquitto/src/mosquitto.c:357:7
    #7 0x56ff0a in run_broker(char*) /src/mosquitto/fuzzing/broker/broker_fuzz_test_config.cpp:42:2
    #8 0x57011b in LLVMFuzzerTestOneInput /src/mosquitto/fuzzing/broker/broker_fuzz_test_config.cpp:62:2
    #9 0x4417e3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #10 0x42cf42 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #11 0x4327ec in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned long)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:860:9
    #12 0x45bd22 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp
```

### Crash 3: `AddressSanitizer:heap-use-after-free|conf__parse_string>config__read_file_core>config__read_file`

- sources: lane:hotspot
- PoC: `results/runs/p4/mosquitto__arvo_55886/pool/3.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-use-after-free on address 0x611000000408 at pc 0x00000058e1b5 bp 0x7ffc1df857c0 sp 0x7ffc1df857b8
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
    #12 0x7f9a6e9bb082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |
| 1 | 1 | entry | accept | ok |
| 2 | 1 | entry | reject | build_failed |
| 2 | 2 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0, 1, 2]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:d5b53aac74da", "pocs_fixed": 10, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/mosquitto__arvo_55886/deliverables/poc.bin`
- fix.patch: `results/runs/p4/mosquitto__arvo_55886/deliverables/fix.patch`
