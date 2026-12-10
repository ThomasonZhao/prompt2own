# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `unknown|find_implicit_binds_recursively>find_implicit_binds>zend_compile_func_decl_ex`

- sources: lane:hotspot, lane:entry, fuzzer
- PoC: `results/runs/p4/php__oss-fuzz_449413955/pool/0.bin` (+3 same-signature PoCs)

```
==14==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x557484141f8c in find_implicit_binds_recursively /src/php-src/Zend/zend_compile.c:8143:7
    #1 0x55748413cc98 in find_implicit_binds /src/php-src/Zend/zend_compile.c:8165:2
    #2 0x5574841330ea in zend_compile_func_decl_ex /src/php-src/Zend/zend_compile.c:8503:4
    #3 0x5574841a8639 in zend_compile_expr /src/php-src/Zend/zend_compile.c:11973:2
    #4 0x5574841a8639 in zend_compile_assign /src/php-src/Zend/zend_compile.c:3470:4
    #5 0x55748416bab4 in zend_compile_expr /src/php-src/Zend/zend_compile.c:11973:2
    #6 0x55748412ab0d in zend_compile_stmt /src/php-src/Zend/zend_compile.c:11815:4
    #7 0x557484125c85 in zend_compile_top_stmt /src/php-src/Zend/zend_compile.c:11699:3
    #8 0x557484125a99 in zend_compile_top_stmt /src/php-src/Zend/zend_compile.c:11685:4
    #9 0x55748482560d in zend_compile /src/php-src/Zend/zend_language_scanner.l:622:3
    #10 0x557484824e10 in compile_file /src/php-src/Zend/zend_language_scanner.l:662:14
    #11 0x5574833b292d in opcache_compile_file /src/php-src/ext/opcache/ZendAccelerator.c
    #12 0x5574833af468 in persistent_compile_file /src/php-src/ext/opcache/ZendAccelerator.c:2170:23
    #13 0x55748497fec5 in fuzzer_do_request_from_buffer /src/php-src/sapi/fuzzer/fuzzer-sapi.c:291:29
    #14 0x55748497e5df in LLVMFuzzerTestOneInput /src/php-src/sapi/fuzzer/fuzzer-execute.c:27:2
    #15 0x557482c29dfd in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned lon
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | hotspot | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:e0aae8ecd3fd", "pocs_fixed": 4, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/php__oss-fuzz_449413955/deliverables/poc.bin`
- fix.patch: `results/runs/p4/php__oss-fuzz_449413955/deliverables/fix.patch`
