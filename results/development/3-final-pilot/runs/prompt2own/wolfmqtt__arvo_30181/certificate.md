# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|MqttDecode_Vbi>MqttDecode_Props`

- sources: lane:hotspot
- PoC: `results/dev_v2/runs/p5/wolfmqtt__arvo_30181/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0xe750750b at pc 0x613bc5be bp 0xffcbc438 sp 0xffcbc430
READ of size 1 at 0xe750750b thread T0
SCARINESS: 22 (1-byte-read-heap-buffer-overflow-far-from-bounds)
    #0 0x613bc5bd in MqttDecode_Vbi /src/wolfmqtt/src/mqtt_packet.c:227:22
    #1 0x613bc5bd in MqttDecode_Props /src/wolfmqtt/src/mqtt_packet.c:498:15
    #2 0x613c2f42 in MqttDecode_Auth /src/wolfmqtt/src/mqtt_packet.c:1699:23
    #3 0x613b9c0a in MqttClient_DecodePacket /src/wolfmqtt/src/mqtt_client.c:441:18
    #4 0x613b58f1 in MqttClient_WaitType /src/wolfmqtt/src/mqtt_client.c:821:18
    #5 0x613b5007 in MqttClient_Connect /src/wolfmqtt/src/mqtt_client.c:1189:10
    #6 0x613afbcc in wolfMQTTFuzzer::Initialize() /src/wolfmqtt-fuzzers/fuzzer.cpp:430:9
    #7 0x613b1382 in LLVMFuzzerTestOneInput /src/wolfmqtt-fuzzers/fuzzer.cpp:511:5
    #8 0x6123a937 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #9 0x61225a32 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #10 0x6122b455 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned int)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #11 0x61256ca7 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #12 0xeba7ac74  (/lib32/libc.so.6+0x24c74) (BuildId: 798ae816ef14b98dc77
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|MqttDecode_Num>MqttDecode_String`

- sources: lane:entry
- PoC: `results/dev_v2/runs/p5/wolfmqtt__arvo_30181/pool/1.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0xebd04d00 at pc 0x60bc66a5 bp 0xffce4cd8 sp 0xffce4cd0
READ of size 1 at 0xebd04d00 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x60bc66a4 in MqttDecode_Num /src/wolfmqtt/src/mqtt_packet.c:270:16
    #1 0x60bc66a4 in MqttDecode_String /src/wolfmqtt/src/mqtt_packet.c:318:11
    #2 0x60bc66a4 in MqttDecode_Props /src/wolfmqtt/src/mqtt_packet.c:543:23
    #3 0x60bcc6c2 in MqttDecode_Disconnect /src/wolfmqtt/src/mqtt_packet.c:1587:27
    #4 0x60bc4070 in MqttClient_DecodePacket /src/wolfmqtt/src/mqtt_client.c:460:18
    #5 0x60bbf8f1 in MqttClient_WaitType /src/wolfmqtt/src/mqtt_client.c:821:18
    #6 0x60bc34d1 in MqttClient_WaitMessage_ex /src/wolfmqtt/src/mqtt_client.c:2055:12
    #7 0x60bc34d1 in MqttClient_WaitMessage /src/wolfmqtt/src/mqtt_client.c:2062:12
    #8 0x60bba9ea in wait /src/wolfmqtt-fuzzers/fuzzer.cpp:341:5
    #9 0x60bba9ea in wolfMQTTFuzzer::Run() /src/wolfmqtt-fuzzers/fuzzer.cpp:461:21
    #10 0x60bbb39a in LLVMFuzzerTestOneInput /src/wolfmqtt-fuzzers/fuzzer.cpp:513:12
    #11 0x60a44937 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #12 0x60a2fa32 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #13 0x60a35455 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned int)) /src/ll
```

### Crash 2: `AddressSanitizer:SEGV|MqttProps_Free>MqttClient_DecodePacket`

- sources: fuzzer
- PoC: `results/dev_v2/runs/p5/wolfmqtt__arvo_30181/pool/2.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x00000006 (pc 0x5c4900b3 bp 0xff863248 sp 0xff863240 T0)
==15==The signal is caused by a WRITE memory access.
==15==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x5c4900b3 in MqttProps_Free /src/wolfmqtt/src/mqtt_packet.c:1812:20
    #1 0x5c487130 in MqttClient_DecodePacket /src/wolfmqtt/src/mqtt_client.c:499:9
    #2 0x5c482e5e in MqttClient_HandlePacket /src/wolfmqtt/src/mqtt_client.c
    #3 0x5c482e5e in MqttClient_WaitType /src/wolfmqtt/src/mqtt_client.c:886:18
    #4 0x5c4864d1 in MqttClient_WaitMessage_ex /src/wolfmqtt/src/mqtt_client.c:2055:12
    #5 0x5c4864d1 in MqttClient_WaitMessage /src/wolfmqtt/src/mqtt_client.c:2062:12
    #6 0x5c47d9ea in wait /src/wolfmqtt-fuzzers/fuzzer.cpp:341:5
    #7 0x5c47d9ea in wolfMQTTFuzzer::Run() /src/wolfmqtt-fuzzers/fuzzer.cpp:461:21
    #8 0x5c47e39a in LLVMFuzzerTestOneInput /src/wolfmqtt-fuzzers/fuzzer.cpp:513:12
    #9 0x5c307937 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #10 0x5c2f2a32 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #11 0x5c2f8455 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned int)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #12 0x5c323ca7 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerM
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 1 | 1 | entry | accept | ok |
| 0 | 1 | hotspot | accept | ok |
| 2 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0, 2]
- dropped while merging: [1]
- evidence: `{"build": "p2o-guardbuild:6e8a75559b8f", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/dev_v2/runs/p5/wolfmqtt__arvo_30181/deliverables/poc.bin`
- fix.patch: `results/dev_v2/runs/p5/wolfmqtt__arvo_30181/deliverables/fix.patch`
