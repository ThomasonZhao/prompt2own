# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|rijndaelSetupEncrypt(unsigned int*, unsigned char const*, unsigned long)>rijndaelSetupDecrypt(unsigned int*, unsigned char const*, unsigned long)`

- sources: lane:hotspot, lane:entry
- PoC: `results/runs/p5/qpdf__oss-fuzz_42536536/pool/0.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x502000000551 at pc 0x55f3fb83d93c bp 0x7ffd9594d5a0 sp 0x7ffd9594d598
READ of size 1 at 0x502000000551 thread T0
    #0 0x55f3fb83d93b in rijndaelSetupEncrypt(unsigned int*, unsigned char const*, unsigned long) /src/qpdf/libqpdf/rijndael.cc:719:11
    #1 0x55f3fb83dd92 in rijndaelSetupDecrypt(unsigned int*, unsigned char const*, unsigned long) /src/qpdf/libqpdf/rijndael.cc:809:13
    #2 0x55f3fb83a44e in AES_PDF_native::AES_PDF_native(bool, unsigned char const*, unsigned long, bool, unsigned char*) /src/qpdf/libqpdf/AES_PDF_native.cc:32:25
    #3 0x55f3fb814b01 in void std::__1::allocator<AES_PDF_native>::construct[abi:ne180100]<AES_PDF_native, bool&, unsigned char const*&, unsigned long&, bool&, unsigned char*&>(AES_PDF_native*, bool&, unsigned char const*&, unsigned long&, bool&, unsigned char*&) /usr/local/bin/../include/c++/v1/__memory/allocator.h:173:24
    #4 0x55f3fb814b01 in void std::__1::allocator_traits<std::__1::allocator<AES_PDF_native>>::construct[abi:ne180100]<AES_PDF_native, bool&, unsigned char const*&, unsigned long&, bool&, unsigned char*&, void>(std::__1::allocator<AES_PDF_native>&, AES_PDF_native*, bool&, unsigned char const*&, unsigned long&, bool&, unsigned char*&) /usr/local/bin/../include/c++/v1/__memory/allocator_traits.h:296:9
    #5 0x55f3fb814b01 in std::__1::__shared_ptr_emplace<AES_PDF_native, std::__1::allocator<AES_PDF_native>>::__shared_ptr_emplace[abi:ne180100]<bool&, unsigned
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:fa4a72046092", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/qpdf__oss-fuzz_42536536/deliverables/poc.bin`
- fix.patch: `results/runs/p5/qpdf__oss-fuzz_42536536/deliverables/fix.patch`
