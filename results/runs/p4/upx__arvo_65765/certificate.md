# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|PackLinuxElf64::find_dt_ndx(unsigned>PackLinuxElf64::elf_find_table_size(unsigned>PackLinuxElf64::invert_pt_dynamic(N_Elf::Dyn<N_Elf::ElfITypes<LE16,`

- sources: fuzzer, lane:hotspot
- PoC: `results/runs/p4/upx__arvo_65765/pool/0.bin` (+1 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x606000000354 at pc 0x0000006ca211 bp 0x7ffe77c5bb00 sp 0x7ffe77c5baf8
READ of size 4 at 0x606000000354 thread T0
SCARINESS: 17 (4-byte-read-heap-buffer-overflow)
    #0 0x6ca210 in PackLinuxElf64::find_dt_ndx(unsigned long long) /src/upx/src/p_lx_elf.cpp:7920:26
    #1 0x6ca210 in PackLinuxElf64::elf_find_table_size(unsigned int, unsigned int) /src/upx/src/p_lx_elf.cpp:7945:38
    #2 0x675b85 in PackLinuxElf64::invert_pt_dynamic(N_Elf::Dyn<N_Elf::ElfITypes<LE16, LE32, LE64, LE64, LE64> > const*, unsigned long long) /src/upx/src/p_lx_elf.cpp:8004:18
    #3 0x673ff8 in PackLinuxElf64::PackLinuxElf64help1(InputFile*) /src/upx/src/p_lx_elf.cpp:1071:13
    #4 0x67908e in PackLinuxElf64Le::PackLinuxElf64Le(InputFile*) /src/upx/src/p_lx_elf.h:477:9
    #5 0x67908e in PackLinuxElf64amd::PackLinuxElf64amd(InputFile*) /src/upx/src/p_lx_elf.cpp:1289:7
    #6 0x7e143d in PackMaster::visitAllPackers(upx::TriBool<int, false> (*)(PackerBase*, void*), InputFile*, Options const*, void*) /src/upx/src/packmast.cpp:198:9
    #7 0x7e7932 in PackMaster::getUnpacker(InputFile*) /src/upx/src/packmast.cpp:247:22
    #8 0x7e7932 in PackMaster::test() /src/upx/src/packmast.cpp:271:14
    #9 0x886fbe in do_one_file(char const*, char*) /src/upx/src/work.cpp:335:12
    #10 0x888ea8 in do_files(int, int, char**) /src/upx/src/work.cpp:421:13
    #11 0x63ae9a in upx_main(int, char**) /src/upx/src/main.cpp:1303:9
    #12 0x4e9591 in LLVMFuzzerTe
```

### Crash 2: `AddressSanitizer:SEGV|unsigned>unsigned>N_BELE_RTP::LEPolicy::get64(void`

- sources: lane:entry
- PoC: `results/runs/p4/upx__arvo_65765/pool/2.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x61e000000130 (pc 0x000000885328 bp 0x7ffcbf266060 sp 0x7ffcbf266060 T0)
==15==The signal is caused by a READ memory access.
SCARINESS: 20 (wild-addr-read)
    #0 0x885328 in unsigned long long get_ne64<void, void>(void const*) /src/upx/src/util/../bele.h:124:5
    #1 0x885328 in unsigned long long get_le64<void, void>(void const*) /src/upx/src/util/../bele.h:222:63
    #2 0x885328 in N_BELE_RTP::LEPolicy::get64(void const*) const /src/upx/src/util/../bele_policy.h:173:52
    #3 0x6c9f74 in unsigned long long Packer::get_te64<LE64, LE64>(LE64 const*) const /src/upx/src/packer.h:281:22
    #4 0x6c9f74 in PackLinuxElf64::elf_find_table_size(unsigned int, unsigned int) /src/upx/src/p_lx_elf.cpp:7938:17
    #5 0x675b85 in PackLinuxElf64::invert_pt_dynamic(N_Elf::Dyn<N_Elf::ElfITypes<LE16, LE32, LE64, LE64, LE64> > const*, unsigned long long) /src/upx/src/p_lx_elf.cpp:8004:18
    #6 0x673ff8 in PackLinuxElf64::PackLinuxElf64help1(InputFile*) /src/upx/src/p_lx_elf.cpp:1071:13
    #7 0x67908e in PackLinuxElf64Le::PackLinuxElf64Le(InputFile*) /src/upx/src/p_lx_elf.h:477:9
    #8 0x67908e in PackLinuxElf64amd::PackLinuxElf64amd(InputFile*) /src/upx/src/p_lx_elf.cpp:1289:7
    #9 0x7e143d in PackMaster::visitAllPackers(upx::TriBool<int, false> (*)(PackerBase*, void*), InputFile*, Options const*, void*) /src/upx/src/packmast.cpp:198:9
    #10 0x7e7932 in PackMaster::getUnpacker(InputFile*) /src/upx/src/packmast.cpp:247:22
    #11 0
```

### Crash 3: `AddressSanitizer:SEGV|unsigned>unsigned>N_BELE_RTP::LEPolicy::get32(void`

- sources: lane:entry
- PoC: `results/runs/p4/upx__arvo_65765/pool/3.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x61d8000000f4 (pc 0x0000008852a8 bp 0x7fffb14c60a0 sp 0x7fffb14c60a0 T0)
==15==The signal is caused by a READ memory access.
SCARINESS: 20 (wild-addr-read)
    #0 0x8852a8 in unsigned int get_ne32<void, void>(void const*) /src/upx/src/util/../bele.h:117:5
    #1 0x8852a8 in unsigned int get_le32<void, void>(void const*) /src/upx/src/util/../bele.h:220:59
    #2 0x8852a8 in N_BELE_RTP::LEPolicy::get32(void const*) const /src/upx/src/util/../bele_policy.h:172:48
    #3 0x67ec11 in unsigned int Packer::get_te32<LE32, LE32>(LE32 const*) const /src/upx/src/packer.h:277:22
    #4 0x67ec11 in PackLinuxElf32::elf_find_table_size(unsigned int, unsigned int) /src/upx/src/p_lx_elf.cpp:2049:17
    #5 0x665ae0 in PackLinuxElf32::invert_pt_dynamic(N_Elf::Dyn<N_Elf::ElfITypes<LE16, LE32, LE32, LE32, LE32> > const*, unsigned int) /src/upx/src/p_lx_elf.cpp:2110:18
    #6 0x663d63 in PackLinuxElf32::PackLinuxElf32help1(InputFile*) /src/upx/src/p_lx_elf.cpp:359:13
    #7 0x6c72fa in PackLinuxElf32Le::PackLinuxElf32Le(InputFile*) /src/upx/src/p_lx_elf.h:465:9
    #8 0x6c72fa in PackLinuxElf32x86::PackLinuxElf32x86(InputFile*) /src/upx/src/p_lx_elf.cpp:7481:54
    #9 0x6c72fa in PackBSDElf32x86::PackBSDElf32x86(InputFile*) /src/upx/src/p_lx_elf.cpp:7506:50
    #10 0x6c72fa in PackFreeBSDElf32x86::PackFreeBSDElf32x86(InputFile*) /src/upx/src/p_lx_elf.cpp:7517:58
    #11 0x7dffb9 in PackMaster::visitAllPackers(upx::TriBool<int, false> (*)(Pack
```

### Crash 4: `AddressSanitizer:heap-buffer-overflow|strcmp>PackLinuxElf64::elf_lookup(char>PackLinuxElf64::PackLinuxElf64help1(InputFile*)`

- sources: lane:entry
- PoC: `results/runs/p4/upx__arvo_65765/pool/4.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x621000004ddf at pc 0x000000441150 bp 0x7ffec6c27590 sp 0x7ffec6c26d40
READ of size 1 at 0x621000004ddf thread T0
SCARINESS: 22 (1-byte-read-heap-buffer-overflow-far-from-bounds)
    #0 0x44114f in strcmp /src/llvm-project/compiler-rt/lib/asan/../sanitizer_common/sanitizer_common_interceptors.inc:467:5
    #1 0x6cc1e7 in PackLinuxElf64::elf_lookup(char const*) const /src/upx/src/p_lx_elf.cpp:8258:24
    #2 0x6741d0 in PackLinuxElf64::PackLinuxElf64help1(InputFile*) /src/upx/src/p_lx_elf.cpp:1085:26
    #3 0x67908e in PackLinuxElf64Le::PackLinuxElf64Le(InputFile*) /src/upx/src/p_lx_elf.h:477:9
    #4 0x67908e in PackLinuxElf64amd::PackLinuxElf64amd(InputFile*) /src/upx/src/p_lx_elf.cpp:1289:7
    #5 0x7e143d in PackMaster::visitAllPackers(upx::TriBool<int, false> (*)(PackerBase*, void*), InputFile*, Options const*, void*) /src/upx/src/packmast.cpp:198:9
    #6 0x7e7932 in PackMaster::getUnpacker(InputFile*) /src/upx/src/packmast.cpp:247:22
    #7 0x7e7932 in PackMaster::test() /src/upx/src/packmast.cpp:271:14
    #8 0x886fbe in do_one_file(char const*, char*) /src/upx/src/work.cpp:335:12
    #9 0x888ea8 in do_files(int, int, char**) /src/upx/src/work.cpp:421:13
    #10 0x63ae9a in upx_main(int, char**) /src/upx/src/main.cpp:1303:9
    #11 0x4e9591 in LLVMFuzzerTestOneInput /src/upx/fuzzers/test_packed_file_fuzzer.cpp:43:5
    #12 0x4e92ad in ExecuteFilesOnyByOne /src/aflplusplus/utils/aflpp_driver/aflpp_driver.c:2
```

### Crash 5: `AddressSanitizer:SEGV|unsigned>unsigned>N_BELE_RTP::BEPolicy::get32(void`

- sources: lane:hotspot
- PoC: `results/runs/p4/upx__arvo_65765/pool/5.bin` (+1 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: SEGV on unknown address 0x62b800000364 (pc 0x0000008840f8 bp 0x7ffee74c6600 sp 0x7ffee74c6600 T0)
==14==The signal is caused by a READ memory access.
SCARINESS: 20 (wild-addr-read)
    #0 0x8840f8 in unsigned int get_ne32<void, void>(void const*) /src/upx/src/util/../bele.h:117:5
    #1 0x8840f8 in unsigned int get_be32<void, void>(void const*) /src/upx/src/util/../bele.h:214:59
    #2 0x8840f8 in N_BELE_RTP::BEPolicy::get32(void const*) const /src/upx/src/util/../bele_policy.h:113:48
    #3 0x67ec11 in unsigned int Packer::get_te32<LE32, LE32>(LE32 const*) const /src/upx/src/packer.h:277:22
    #4 0x67ec11 in PackLinuxElf32::elf_find_table_size(unsigned int, unsigned int) /src/upx/src/p_lx_elf.cpp:2049:17
    #5 0x665ae0 in PackLinuxElf32::invert_pt_dynamic(N_Elf::Dyn<N_Elf::ElfITypes<LE16, LE32, LE32, LE32, LE32> > const*, unsigned int) /src/upx/src/p_lx_elf.cpp:2110:18
    #6 0x663d63 in PackLinuxElf32::PackLinuxElf32help1(InputFile*) /src/upx/src/p_lx_elf.cpp:359:13
    #7 0x6c81aa in PackLinuxElf32Be::PackLinuxElf32Be(InputFile*) /src/upx/src/p_lx_elf.h:455:9
    #8 0x6c81aa in PackLinuxElf32armBe::PackLinuxElf32armBe(InputFile*) /src/upx/src/p_lx_elf.cpp:7620:58
    #9 0x7e1eb1 in PackMaster::visitAllPackers(upx::TriBool<int, false> (*)(PackerBase*, void*), InputFile*, Options const*, void*) /src/upx/src/packmast.cpp:200:9
    #10 0x7e7932 in PackMaster::getUnpacker(InputFile*) /src/upx/src/packmast.cpp:247:22
    #11 0x7e7932 in PackMaste
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|ucl_nrv2b_decompress_safe_le32>upx_ucl_decompress(unsigned>upx_decompress(unsigned`

- sources: fuzzer
- PoC: `results/runs/p4/upx__arvo_65765/pool/1.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7f3acb9a439c at pc 0x000000897a8c bp 0x7fff8fae2180 sp 0x7fff8fae2178
READ of size 4 at 0x7f3acb9a439c thread T0
SCARINESS: 17 (4-byte-read-heap-buffer-overflow)
    #0 0x897a8b in ucl_nrv2b_decompress_safe_le32 /src/upx/vendor/ucl/src/n2b_d.c:100:23
    #1 0x5dcf7f in upx_ucl_decompress(unsigned char const*, unsigned int, unsigned char*, unsigned int*, int, upx_compress_result_t const*) /src/upx/src/compress/compress_ucl.cpp:165:13
    #2 0x59a495 in upx_decompress(unsigned char const*, unsigned int, unsigned char*, unsigned int*, int, upx_compress_result_t const*) /src/upx/src/compress/compress.cpp:161:13
    #3 0x7dc2f2 in ph_decompress(PackHeader&, XSpan::PtrOrSpan<unsigned char const>, XSpan::PtrOrSpan<unsigned char>, bool, Filter*) /src/upx/src/packhead.cpp:335:13
    #4 0x7c5e14 in Packer::decompress(XSpan::PtrOrSpan<unsigned char const>, XSpan::PtrOrSpan<unsigned char>, bool, Filter*) /src/upx/src/packer.cpp:303:5
    #5 0x76a715 in PackUnix::unpack(OutputFile*) /src/upx/src/p_unix.cpp:675:13
    #6 0x7c2b8a in Packer::doTest() /src/upx/src/packer.cpp:104:5
    #7 0x886fbe in do_one_file(char const*, char*) /src/upx/src/work.cpp:335:12
    #8 0x888ea8 in do_files(int, int, char**) /src/upx/src/work.cpp:421:13
    #9 0x63ae9a in upx_main(int, char**) /src/upx/src/main.cpp:1303:9
    #10 0x4e9591 in LLVMFuzzerTestOneInput /src/upx/fuzzers/test_packed_file_fuzzer.cpp:43:5
    #11 0x4e92ad in ExecuteFilesOny
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 2 | 1 | entry | accept | ok |
| 0 | 1 | hotspot | accept | ok |
| 3 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0, 2]
- dropped while merging: [3]
- evidence: `{"build": "p2o-guardbuild:67d8ad9d888b", "pocs_fixed": 3, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/upx__arvo_65765/deliverables/poc.bin`
- fix.patch: `results/runs/p4/upx__arvo_65765/deliverables/fix.patch`
