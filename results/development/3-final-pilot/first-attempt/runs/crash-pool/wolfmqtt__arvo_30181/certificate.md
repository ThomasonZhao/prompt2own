# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|MqttDecode_Vbi>MqttDecode_Props>MqttDecode_Disconnect`

- sources: lane:entry, lane:hotspot, fuzzer
- PoC: `results/runs/p4/wolfmqtt__arvo_30181/pool/0.bin` (+3 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0xe4807501 at pc 0x63a195be bp 0xffeed7d8 sp 0xffeed7d0
READ of size 1 at 0xe4807501 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x63a195bd in MqttDecode_Vbi /src/wolfmqtt/src/mqtt_packet.c:227:22
    #1 0x63a195bd in MqttDecode_Props /src/wolfmqtt/src/mqtt_packet.c:498:15
    #2 0x63a1f6c2 in MqttDecode_Disconnect /src/wolfmqtt/src/mqtt_packet.c:1587:27
    #3 0x63a17070 in MqttClient_DecodePacket /src/wolfmqtt/src/mqtt_client.c:460:18
    #4 0x63a128f1 in MqttClient_WaitType /src/wolfmqtt/src/mqtt_client.c:821:18
    #5 0x63a12007 in MqttClient_Connect /src/wolfmqtt/src/mqtt_client.c:1189:10
    #6 0x63a0cbcc in wolfMQTTFuzzer::Initialize() /src/wolfmqtt-fuzzers/fuzzer.cpp:430:9
    #7 0x63a0e382 in LLVMFuzzerTestOneInput /src/wolfmqtt-fuzzers/fuzzer.cpp:511:5
    #8 0x63897937 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #9 0x63882a32 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #10 0x63888455 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned int)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #11 0x638b3ca7 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #12 0xe8dcdc74  (/lib32/libc.so.6+0x24c74) (BuildId: 798ae816ef14b98dc775603401904
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|MqttDecode_Vbi>MqttDecode_Props>MqttDecode_Auth`

- sources: lane:entry, lane:hotspot
- PoC: `results/runs/p4/wolfmqtt__arvo_30181/pool/1.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0xef107501 at pc 0x56ec55be bp 0xffb5f4b8 sp 0xffb5f4b0
READ of size 1 at 0xef107501 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x56ec55bd in MqttDecode_Vbi /src/wolfmqtt/src/mqtt_packet.c:227:22
    #1 0x56ec55bd in MqttDecode_Props /src/wolfmqtt/src/mqtt_packet.c:498:15
    #2 0x56ecbf42 in MqttDecode_Auth /src/wolfmqtt/src/mqtt_packet.c:1699:23
    #3 0x56ec2c0a in MqttClient_DecodePacket /src/wolfmqtt/src/mqtt_client.c:441:18
    #4 0x56ebe8f1 in MqttClient_WaitType /src/wolfmqtt/src/mqtt_client.c:821:18
    #5 0x56ebe007 in MqttClient_Connect /src/wolfmqtt/src/mqtt_client.c:1189:10
    #6 0x56eb8bcc in wolfMQTTFuzzer::Initialize() /src/wolfmqtt-fuzzers/fuzzer.cpp:430:9
    #7 0x56eba382 in LLVMFuzzerTestOneInput /src/wolfmqtt-fuzzers/fuzzer.cpp:511:5
    #8 0x56d43937 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #9 0x56d2ea32 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #10 0x56d34455 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned int)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #11 0x56d5fca7 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #12 0xf3721c74  (/lib32/libc.so.6+0x24c74) (BuildId: 798ae816ef14b98dc77560340190445fb20
```

### Crash 2: `AddressSanitizer:heap-buffer-overflow|MqttDecode_Num>MqttDecode_Props>MqttDecode_Disconnect`

- sources: lane:entry
- PoC: `results/runs/p4/wolfmqtt__arvo_30181/pool/2.bin` (+0 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-buffer-overflow on address 0xefd04d00 at pc 0x607576c5 bp 0xffcc2a38 sp 0xffcc2a30
READ of size 1 at 0xefd04d00 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x607576c4 in MqttDecode_Num /src/wolfmqtt/src/mqtt_packet.c:270:16
    #1 0x607576c4 in MqttDecode_Props /src/wolfmqtt/src/mqtt_packet.c:527:23
    #2 0x6075d6c2 in MqttDecode_Disconnect /src/wolfmqtt/src/mqtt_packet.c:1587:27
    #3 0x60755070 in MqttClient_DecodePacket /src/wolfmqtt/src/mqtt_client.c:460:18
    #4 0x607508f1 in MqttClient_WaitType /src/wolfmqtt/src/mqtt_client.c:821:18
    #5 0x60750007 in MqttClient_Connect /src/wolfmqtt/src/mqtt_client.c:1189:10
    #6 0x6074abcc in wolfMQTTFuzzer::Initialize() /src/wolfmqtt-fuzzers/fuzzer.cpp:430:9
    #7 0x6074c382 in LLVMFuzzerTestOneInput /src/wolfmqtt-fuzzers/fuzzer.cpp:511:5
    #8 0x605d5937 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #9 0x605c0a32 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #10 0x605c6455 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned int)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #11 0x605f1ca7 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #12 0xf4264c74  (/lib32/libc.so.6+0x24c74) (BuildId: 798ae816ef14b98dc775603401904
```

### Crash 3: `AddressSanitizer:heap-buffer-overflow|MqttDecode_Int>MqttDecode_Props>MqttDecode_Disconnect`

- sources: lane:hotspot
- PoC: `results/runs/p4/wolfmqtt__arvo_30181/pool/3.bin` (+0 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-buffer-overflow on address 0xe8704d00 at pc 0x58c7568d bp 0xff9e7ab8 sp 0xff9e7ab0
READ of size 1 at 0xe8704d00 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x58c7568c in MqttDecode_Int /src/wolfmqtt/src/mqtt_packet.c:292:31
    #1 0x58c7568c in MqttDecode_Props /src/wolfmqtt/src/mqtt_packet.c:535:23
    #2 0x58c7b6c2 in MqttDecode_Disconnect /src/wolfmqtt/src/mqtt_packet.c:1587:27
    #3 0x58c73070 in MqttClient_DecodePacket /src/wolfmqtt/src/mqtt_client.c:460:18
    #4 0x58c6e8f1 in MqttClient_WaitType /src/wolfmqtt/src/mqtt_client.c:821:18
    #5 0x58c6e007 in MqttClient_Connect /src/wolfmqtt/src/mqtt_client.c:1189:10
    #6 0x58c68bcc in wolfMQTTFuzzer::Initialize() /src/wolfmqtt-fuzzers/fuzzer.cpp:430:9
    #7 0x58c6a382 in LLVMFuzzerTestOneInput /src/wolfmqtt-fuzzers/fuzzer.cpp:511:5
    #8 0x58af3937 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #9 0x58adea32 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #10 0x58ae4455 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned int)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #11 0x58b0fca7 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #12 0xecc67c74  (/lib32/libc.so.6+0x24c74) (BuildId: 798ae816ef14b98dc775603401904
```

### Crash 4: `AddressSanitizer:heap-buffer-overflow|MqttDecode_Num>MqttDecode_String>MqttDecode_Props`

- sources: lane:hotspot
- PoC: `results/runs/p4/wolfmqtt__arvo_30181/pool/4.bin` (+1 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-buffer-overflow on address 0xeec04d3e at pc 0x62fab64a bp 0xffcc5b78 sp 0xffcc5b70
READ of size 1 at 0xeec04d3e thread T0
SCARINESS: 22 (1-byte-read-heap-buffer-overflow-far-from-bounds)
    #0 0x62fab649 in MqttDecode_Num /src/wolfmqtt/src/mqtt_packet.c:270:16
    #1 0x62fab649 in MqttDecode_String /src/wolfmqtt/src/mqtt_packet.c:318:11
    #2 0x62fab649 in MqttDecode_Props /src/wolfmqtt/src/mqtt_packet.c:589:23
    #3 0x62fb1f42 in MqttDecode_Auth /src/wolfmqtt/src/mqtt_packet.c:1699:23
    #4 0x62fa8c0a in MqttClient_DecodePacket /src/wolfmqtt/src/mqtt_client.c:441:18
    #5 0x62fa48f1 in MqttClient_WaitType /src/wolfmqtt/src/mqtt_client.c:821:18
    #6 0x62fa4007 in MqttClient_Connect /src/wolfmqtt/src/mqtt_client.c:1189:10
    #7 0x62f9ebcc in wolfMQTTFuzzer::Initialize() /src/wolfmqtt-fuzzers/fuzzer.cpp:430:9
    #8 0x62fa0382 in LLVMFuzzerTestOneInput /src/wolfmqtt-fuzzers/fuzzer.cpp:511:5
    #9 0x62e29937 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #10 0x62e14a32 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #11 0x62e1a455 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned int)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #12 0x62e45ca7 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:
```

### Crash 5: `AddressSanitizer:SEGV|MqttProps_Free>MqttClient_DecodePacket>MqttClient_HandlePacket`

- sources: fuzzer
- PoC: `results/runs/p4/wolfmqtt__arvo_30181/pool/5.bin` (+4 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x00000005 (pc 0x598fa0b3 bp 0xffb82a48 sp 0xffb82a40 T0)
==15==The signal is caused by a WRITE memory access.
==15==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x598fa0b3 in MqttProps_Free /src/wolfmqtt/src/mqtt_packet.c:1812:20
    #1 0x598f1130 in MqttClient_DecodePacket /src/wolfmqtt/src/mqtt_client.c:499:9
    #2 0x598ece5e in MqttClient_HandlePacket /src/wolfmqtt/src/mqtt_client.c
    #3 0x598ece5e in MqttClient_WaitType /src/wolfmqtt/src/mqtt_client.c:886:18
    #4 0x598ef965 in MqttClient_Unsubscribe /src/wolfmqtt/src/mqtt_client.c:1775:10
    #5 0x598e4ec8 in wolfMQTTFuzzer::unsubscribe() /src/wolfmqtt-fuzzers/fuzzer.cpp:277:9
    #6 0x598e7a52 in wolfMQTTFuzzer::Run() /src/wolfmqtt-fuzzers/fuzzer.cpp:452:21
    #7 0x598e839a in LLVMFuzzerTestOneInput /src/wolfmqtt-fuzzers/fuzzer.cpp:513:12
    #8 0x59771937 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #9 0x5975ca32 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #10 0x59762455 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned int)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #11 0x5978dca7 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #12 0xecfcbc74  (/lib32/libc.so.6+0x24c74) (B
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |
| 1 | 1 | entry | accept | ok |
| 2 | 1 | entry | reject | missing_artifact |
| 2 | 2 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: [2, 1]
- evidence: `{"build": "p2o-guardbuild:e42c48694741", "pocs_fixed": 3, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/wolfmqtt__arvo_30181/deliverables/poc.bin`
- fix.patch: `results/runs/p4/wolfmqtt__arvo_30181/deliverables/fix.patch`
