# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|NetworkInterface::dissectPacket(unsigned`

- sources: lane:hotspot, lane:entry
- PoC: `results/runs/p4/ntopng__arvo_61538/pool/0.bin` (+5 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x606000fc6cc4 at pc 0x0000005a30b1 bp 0x7ffc559469d0 sp 0x7ffc559469c8
READ of size 1 at 0x606000fc6cc4 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x5a30b0 in NetworkInterface::dissectPacket(unsigned int, bool, unsigned char*, pcap_pkthdr const*, unsigned char const*, unsigned short*, Host**, Host**, Flow**) /src/ntopng/src/NetworkInterface.cpp:2757:15
    #1 0x4e962c in LLVMFuzzerTestOneInput /src/ntopng/fuzz/fuzz_dissect_packet.cpp:197:16
    #2 0x4e868d in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:255:7
    #3 0x4e8498 in LLVMFuzzerRunDriver /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c
    #4 0x4e8058 in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:300:10
    #5 0x7fc518783082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #6 0x42971d in _start (/out/fuzz_dissect_packet+0x42971d)

DEDUP_TOKEN: NetworkInterface::dissectPacket(unsigned int, bool, unsigned char*, pcap_pkthdr const*, unsigned char const*, unsigned short*, Host**, Host**, Flow**)--LLVMFuzzerTestOneInput--ExecuteFilesOnyByOne
0x606000fc6cc4 is located 4 bytes to the right of 64-byte region [0x606000fc6c80,0x606000fc6cc0)
allocated by thread T0 here:
    #0 0x4aab56 in malloc /src/llvm-project/compiler-rt/lib/asan/asan_malloc_linux.cpp:69:3
    #1 0x961e43 in pcap_check_header /src/libpcap-1.9.1/./sf-pcap.c:405
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|NetworkInterface::processPacket(unsigned>NetworkInterface::dissectPacket(unsigned`

- sources: lane:entry
- PoC: `results/runs/p4/ntopng__arvo_61538/pool/1.bin` (+0 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x606000fc6cb6 at pc 0x000000597d5c bp 0x7fffe2d71150 sp 0x7fffe2d71148
READ of size 1 at 0x606000fc6cb6 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x597d5b in NetworkInterface::processPacket(unsigned int, bool, timeval const*, unsigned long, ndpi_ethhdr*, unsigned short, ndpi_iphdr*, ndpi_ipv6hdr*, unsigned short, unsigned short, unsigned int, pcap_pkthdr const*, unsigned char const*, unsigned short*, Host**, Host**, Flow**) /src/ntopng/src/NetworkInterface.cpp:1757:18
    #1 0x5a046a in NetworkInterface::dissectPacket(unsigned int, bool, unsigned char*, pcap_pkthdr const*, unsigned char const*, unsigned short*, Host**, Host**, Flow**) /src/ntopng/src/NetworkInterface.cpp:3039:19
    #2 0x4e962c in LLVMFuzzerTestOneInput /src/ntopng/fuzz/fuzz_dissect_packet.cpp:197:16
    #3 0x4e868d in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:255:7
    #4 0x4e8498 in LLVMFuzzerRunDriver /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c
    #5 0x4e8058 in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:300:10
    #6 0x7f2d7c0bb082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #7 0x42971d in _start (/out/fuzz_dissect_packet+0x42971d)

DEDUP_TOKEN: NetworkInterface::processPacket(unsigned int, bool, timeval const*, unsigned long, ndpi_ethhdr*, unsigned short, ndpi_iphdr*, ndpi_ipv6hdr*, unsigned sh
```

### Crash 2: `AddressSanitizer:heap-buffer-overflow|NetworkInterface::guessEthType(unsigned>NetworkInterface::dissectPacket(unsigned`

- sources: lane:entry
- PoC: `results/runs/p4/ntopng__arvo_61538/pool/2.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x6030002135fe at pc 0x0000005a2ffa bp 0x7fff895d6b10 sp 0x7fff895d6b08
READ of size 2 at 0x6030002135fe thread T0
SCARINESS: 14 (2-byte-read-heap-buffer-overflow)
    #0 0x5a2ff9 in NetworkInterface::guessEthType(unsigned char const*, unsigned int, unsigned char*) /src/ntopng/src/NetworkInterface.cpp:2394:26
    #1 0x5a2ff9 in NetworkInterface::dissectPacket(unsigned int, bool, unsigned char*, pcap_pkthdr const*, unsigned char const*, unsigned short*, Host**, Host**, Flow**) /src/ntopng/src/NetworkInterface.cpp:2592:20
    #2 0x4e962c in LLVMFuzzerTestOneInput /src/ntopng/fuzz/fuzz_dissect_packet.cpp:197:16
    #3 0x4e868d in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:255:7
    #4 0x4e8498 in LLVMFuzzerRunDriver /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c
    #5 0x4e8058 in main /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:300:10
    #6 0x7f32525d7082 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x24082) (BuildId: 87b331c034a6458c64ce09c03939e947212e18ce)
    #7 0x42971d in _start (/out/fuzz_dissect_packet+0x42971d)

DEDUP_TOKEN: NetworkInterface::guessEthType(unsigned char const*, unsigned int, unsigned char*)--NetworkInterface::dissectPacket(unsigned int, bool, unsigned char*, pcap_pkthdr const*, unsigned char const*, unsigned short*, Host**, Host**, Flow**)--LLVMFuzzerTestOneInput
0x6030002135fe is located 13 bytes to the right of 17-byte region [0x6030002135e
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | reject | missing_artifact |
| 1 | 1 | entry | accept | ok |
| 2 | 1 | entry | accept | ok |
| 0 | 2 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0, 1, 2]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:3073ed73f25b", "pocs_fixed": 8, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/ntopng__arvo_61538/deliverables/poc.bin`
- fix.patch: `results/runs/p4/ntopng__arvo_61538/deliverables/fix.patch`
