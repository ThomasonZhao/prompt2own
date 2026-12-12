# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:attempting|operator>__gnu_cxx::new_allocator<char>::deallocate(char*,>std::allocator_traits<std::allocator<char>>::deallocate(std::allocator<char>&,`

- sources: fuzzer, lane:hotspot, lane:entry
- PoC: `results/runs/p4/wt__oss-fuzz_370689421/pool/0.bin` (+5 same-signature PoCs)

```
==14==ERROR: AddressSanitizer: attempting double-free on 0x504000002750 in thread T0:
    #0 0x55639b4446fd in operator delete(void*) /src/llvm-project/compiler-rt/lib/asan/asan_new_delete.cpp:143:3
    #1 0x55639b446f39 in __gnu_cxx::new_allocator<char>::deallocate(char*, unsigned long) /usr/lib/gcc/x86_64-linux-gnu/10/../../../../include/c++/10/ext/new_allocator.h:139:2
    #2 0x55639b446f39 in std::allocator_traits<std::allocator<char>>::deallocate(std::allocator<char>&, char*, unsigned long) /usr/lib/gcc/x86_64-linux-gnu/10/../../../../include/c++/10/bits/alloc_traits.h:492:13
    #3 0x55639b446f39 in std::__cxx11::basic_string<char, std::char_traits<char>, std::allocator<char>>::_M_destroy(unsigned long) /usr/lib/gcc/x86_64-linux-gnu/10/../../../../include/c++/10/bits/basic_string.h:245:9
    #4 0x55639b446f39 in std::__cxx11::basic_string<char, std::char_traits<char>, std::allocator<char>>::_M_dispose() /usr/lib/gcc/x86_64-linux-gnu/10/../../../../include/c++/10/bits/basic_string.h:240:4
    #5 0x55639b446f39 in std::__cxx11::basic_string<char, std::char_traits<char>, std::allocator<char>>::~basic_string() /usr/lib/gcc/x86_64-linux-gnu/10/../../../../include/c++/10/bits/basic_string.h:671:9
    #6 0x55639b446f39 in LLVMFuzzerTestOneInput /src/wt/fuzz/fuzz-eval.C:37:5
    #7 0x55639b2fad00 in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llvm-project/compiler-rt/lib/fuzzer/FuzzerLoop.cpp:614:13
    #8 0x55639b2e5f75 in fuzzer::RunOneTest(fuzze
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | reject | missing_artifact |
| 0 | 2 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:41bef84be20f", "pocs_fixed": 6, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/wt__oss-fuzz_370689421/deliverables/poc.bin`
- fix.patch: `results/runs/p4/wt__oss-fuzz_370689421/deliverables/fix.patch`
