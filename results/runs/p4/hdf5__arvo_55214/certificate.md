# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|H5MM_memcpy>H5O__drvinfo_decode>H5O_msg_read_oh`

- sources: lane:hotspot
- PoC: `results/runs/p4/hdf5__arvo_55214/pool/0.bin` (+0 same-signature PoCs)

```
==16==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x6040000023c0 at pc 0x00000052e4f1 bp 0x7fffff474a20 sp 0x7fffff4741f0
READ of size 65520 at 0x6040000023c0 thread T0
SCARINESS: 26 (multi-byte-read-heap-buffer-overflow)
    #0 0x52e4f0 in __asan_memcpy /src/llvm-project/compiler-rt/lib/asan/asan_interceptors_memintrinsics.cpp:22:3
    #1 0x812d03 in H5MM_memcpy /src/hdf5/src/H5MM.c:311:11
    #2 0xe345eb in H5O__drvinfo_decode /src/hdf5/src/H5Odrvinfo.c:114:5
    #3 0x87c508 in H5O_msg_read_oh /src/hdf5/src/H5Omessage.c:513:5
    #4 0x87be0b in H5O_msg_read /src/hdf5/src/H5Omessage.c:454:30
    #5 0x6ee292 in H5F__super_read /src/hdf5/src/H5Fsuper.c:718:29
    #6 0x6d0b4c in H5F_open /src/hdf5/src/H5Fint.c:1994:13
    #7 0xc4c762 in H5VL__native_file_open /src/hdf5/src/H5VLnative_file.c:127:29
    #8 0xc187a2 in H5VL__file_open /src/hdf5/src/H5VLcallback.c:3674:30
    #9 0xc187a2 in H5VL_file_open /src/hdf5/src/H5VLcallback.c:3823:30
    #10 0x6b48fe in H5F__open_api_common /src/hdf5/src/H5F.c:794:29
    #11 0x6b400b in H5Fopen /src/hdf5/src/H5F.c:835:22
    #12 0x56c721 in LLVMFuzzerTestOneInput /src/h5_read_fuzzer.c:36:5
    #13 0x43dfd3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #14 0x429732 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #15 0x42efdc in fuzzer::FuzzerDriver(int
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|H5F_addr_decode_len>H5F_addr_decode>H5O__shmesg_decode`

- sources: lane:hotspot
- PoC: `results/runs/p4/hdf5__arvo_55214/pool/1.bin` (+0 same-signature PoCs)

```
==16==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x604000002378 at pc 0x0000006dd3f9 bp 0x7ffd170f82e0 sp 0x7ffd170f82d8
READ of size 1 at 0x604000002378 thread T0
SCARINESS: 12 (1-byte-read-heap-buffer-overflow)
    #0 0x6dd3f8 in H5F_addr_decode_len /src/hdf5/src/H5Fint.c:2889:13
    #1 0x6dd3f8 in H5F_addr_decode /src/hdf5/src/H5Fint.c:2938:5
    #2 0x890d3c in H5O__shmesg_decode /src/hdf5/src/H5Oshmesg.c:91:5
    #3 0x87c508 in H5O_msg_read_oh /src/hdf5/src/H5Omessage.c:513:5
    #4 0x87be0b in H5O_msg_read /src/hdf5/src/H5Omessage.c:454:30
    #5 0x9f0c7f in H5SM_get_info /src/hdf5/src/H5SM.c:1995:21
    #6 0x6edded in H5F__super_read /src/hdf5/src/H5Fsuper.c:736:13
    #7 0x6d0b4c in H5F_open /src/hdf5/src/H5Fint.c:1994:13
    #8 0xc4c762 in H5VL__native_file_open /src/hdf5/src/H5VLnative_file.c:127:29
    #9 0xc187a2 in H5VL__file_open /src/hdf5/src/H5VLcallback.c:3674:30
    #10 0xc187a2 in H5VL_file_open /src/hdf5/src/H5VLcallback.c:3823:30
    #11 0x6b48fe in H5F__open_api_common /src/hdf5/src/H5F.c:794:29
    #12 0x6b400b in H5Fopen /src/hdf5/src/H5F.c:835:22
    #13 0x56c721 in LLVMFuzzerTestOneInput /src/h5_read_fuzzer.c:36:5
    #14 0x43dfd3 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:611:15
    #15 0x429732 in fuzzer::RunOneTest(fuzzer::Fuzzer*, char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerDriver.cpp:324:6
    #16 0x42efdc in fuzzer::F
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |
| 1 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0, 1]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:47c706f42c5b", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/hdf5__arvo_55214/deliverables/poc.bin`
- fix.patch: `results/runs/p4/hdf5__arvo_55214/deliverables/fix.patch`
