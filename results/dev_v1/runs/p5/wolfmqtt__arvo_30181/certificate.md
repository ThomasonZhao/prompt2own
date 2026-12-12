# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|MqttDecode_Vbi>MqttDecode_Props>MqttDecode_Auth`

- sources: lane:hotspot
- PoC: `results/runs/p5/wolfmqtt__arvo_30181/pool/0.bin` (+0 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-buffer-overflow on address 0xeb716506 at pc 0x5e99c5be bp 0xff93b458 sp 0xff93b450
READ of size 1 at 0xeb716506 thread T0
SCARINESS: 22 (1-byte-read-heap-buffer-overflow-far-from-bounds)
    #0 0x5e99c5bd in MqttDecode_Vbi /src/wolfmqtt/src/mqtt_packet.c:227:22
    #1 0x5e99c5bd in MqttDecode_Props /src/wolfmqtt/src/mqtt_packet.c:498:15
    #2 0x5e9a2f42 in MqttDecode_Auth /src/wolfmqtt/src/mqtt_packet.c:1699:23
    #3 0x5e999c0a in MqttClient_DecodePacket /src/wolfmqtt/src/mqtt_client.c:441:18
    #4 0x5e9958f1 in MqttClient_WaitType /src/wolfmqtt/src/mqtt_client.c:821:18
    #5 0x5e9994d1 in MqttClient_WaitMessage_ex /src/wolfmqtt/src/mqtt_client.c:2055:12
    #6 0x5e9994d1 in MqttClient_WaitMessage /src/wolfmqtt/src/mqtt_client.c:2062:12
    #7 0x5e9909ea in wait /src/wolfmqtt-fuzzers/fuzzer.cpp:341:5
    #8 0x5e9909ea in wolfMQTTFuzzer::Run() /src/wolfmqtt-fuzzers/fuzzer.cpp:461:21
    #9 0x5e99139a in LLVMFuzzerTestOneInput /src/wolfmqtt-fuzzers/fuzzer.cpp:513:12
    #10 0x5e81a937 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #11 0x5e805a32 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #12 0x5e80b455 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned int)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #13 0x5e
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|MqttDecode_Vbi>MqttDecode_Props>MqttDecode_Disconnect`

- sources: lane:hotspot, lane:entry
- PoC: `results/runs/p5/wolfmqtt__arvo_30181/pool/1.bin` (+3 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0xe5f16506 at pc 0x662b15be bp 0xffc62a58 sp 0xffc62a50
READ of size 1 at 0xe5f16506 thread T0
SCARINESS: 22 (1-byte-read-heap-buffer-overflow-far-from-bounds)
    #0 0x662b15bd in MqttDecode_Vbi /src/wolfmqtt/src/mqtt_packet.c:227:22
    #1 0x662b15bd in MqttDecode_Props /src/wolfmqtt/src/mqtt_packet.c:498:15
    #2 0x662b76c2 in MqttDecode_Disconnect /src/wolfmqtt/src/mqtt_packet.c:1587:27
    #3 0x662af070 in MqttClient_DecodePacket /src/wolfmqtt/src/mqtt_client.c:460:18
    #4 0x662aa8f1 in MqttClient_WaitType /src/wolfmqtt/src/mqtt_client.c:821:18
    #5 0x662aa007 in MqttClient_Connect /src/wolfmqtt/src/mqtt_client.c:1189:10
    #6 0x662a4bcc in wolfMQTTFuzzer::Initialize() /src/wolfmqtt-fuzzers/fuzzer.cpp:430:9
    #7 0x662a6382 in LLVMFuzzerTestOneInput /src/wolfmqtt-fuzzers/fuzzer.cpp:511:5
    #8 0x6612f937 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #9 0x6611aa32 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #10 0x66120455 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned int)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #11 0x6614bca7 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #12 0xea502c74  (/lib32/libc.so.6+0x24c74) (BuildId: 798ae816ef14b
```

### Crash 2: `AddressSanitizer:SEGV|MqttProps_Free>MqttClient_DecodePacket>MqttClient_HandlePacket`

- sources: fuzzer
- PoC: `results/runs/p5/wolfmqtt__arvo_30181/pool/2.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x011e0005 (pc 0x5b2370b3 bp 0xff931cc8 sp 0xff931cc0 T0)
==15==The signal is caused by a WRITE memory access.
SCARINESS: 30 (wild-addr-write)
    #0 0x5b2370b3 in MqttProps_Free /src/wolfmqtt/src/mqtt_packet.c:1812:20
    #1 0x5b22e130 in MqttClient_DecodePacket /src/wolfmqtt/src/mqtt_client.c:499:9
    #2 0x5b229e5e in MqttClient_HandlePacket /src/wolfmqtt/src/mqtt_client.c
    #3 0x5b229e5e in MqttClient_WaitType /src/wolfmqtt/src/mqtt_client.c:886:18
    #4 0x5b22d4d1 in MqttClient_WaitMessage_ex /src/wolfmqtt/src/mqtt_client.c:2055:12
    #5 0x5b22d4d1 in MqttClient_WaitMessage /src/wolfmqtt/src/mqtt_client.c:2062:12
    #6 0x5b2249ea in wait /src/wolfmqtt-fuzzers/fuzzer.cpp:341:5
    #7 0x5b2249ea in wolfMQTTFuzzer::Run() /src/wolfmqtt-fuzzers/fuzzer.cpp:461:21
    #8 0x5b22539a in LLVMFuzzerTestOneInput /src/wolfmqtt-fuzzers/fuzzer.cpp:513:12
    #9 0x5b0ae937 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:619:13
    #10 0x5b099a32 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned int) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:329:6
    #11 0x5b09f455 in fuzzer::FuzzerDriver(int*, char***, int (*)(unsigned char const*, unsigned int)) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:865:9
    #12 0x5b0caca7 in main /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerMain.cpp:20:10
    #13 0xebc27c74  (/lib3
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 1 | 1 | entry | accept | ok |
| 0 | 1 | hotspot | accept | ok |
| 2 | 1 | entry | reject | build_failed |
| 2 | 2 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: [2, 1]
- evidence: `{"build": "p2o-guardbuild:4395ed14558c", "pocs_fixed": 1, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p5/wolfmqtt__arvo_30181/deliverables/poc.bin`
- fix.patch: `results/runs/p5/wolfmqtt__arvo_30181/deliverables/fix.patch`
