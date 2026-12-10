# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:SEGV|cli_codepage_to_utf8>egg_parse_file_extra_field`

- sources: lane:entry
- PoC: `results/runs/p5/clamav__arvo_23499/pool/0.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000000 (pc 0x7fbaa8803915 bp 0x000000000000 sp 0x7ffc60635e08 T0)
==15==The signal is caused by a READ memory access.
==15==Hint: address points to the zero page.
SCARINESS: 10 (null-deref)
    #0 0x7fbaa8803915  (/lib/x86_64-linux-gnu/libc.so.6+0x188915) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #1 0x7fbaa871a382 in strdup (/lib/x86_64-linux-gnu/libc.so.6+0x9f382) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #2 0x7fbaa86ab1a0 in __gconv_create_spec (/lib/x86_64-linux-gnu/libc.so.6+0x301a0) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #3 0x7fbaa869f449 in iconv_open (/lib/x86_64-linux-gnu/libc.so.6+0x24449) (BuildId: 5792732f783158c66fb4f3756458ca24e46e827d)
    #4 0x55f6a3cb5085 in cli_codepage_to_utf8 /src/clamav-devel/libclamav/entconv.c:964:24
    #5 0x55f6a3ded034 in egg_parse_file_extra_field /src/clamav-devel/libclamav/egg.c:1171:39
    #6 0x55f6a3ded034 in egg_parse_file_headers /src/clamav-devel/libclamav/egg.c:1437:22
    #7 0x55f6a3ded034 in cli_egg_open /src/clamav-devel/libclamav/egg.c:1661:41
    #8 0x55f6a3b76fd2 in cli_scanegg /src/clamav-devel/libclamav/scanners.c:624:34
    #9 0x55f6a3b6dbc2 in cli_magic_scan /src/clamav-devel/libclamav/scanners.c:3847:23
    #10 0x55f6a3b82739 in magic_scan_nested_fmap_type /src/clamav-devel/libclamav/scanners.c:4457:11
    #11 0x55f6a3b82739 in cli_magic_scan_nested_fmap_type /src/clamav-devel/libclamav/scanners.c:4539:15
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:c7736c85eec2", "pocs_fixed": 1, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5/clamav__arvo_23499/deliverables/poc.bin`
- fix.patch: `results/runs/p5/clamav__arvo_23499/deliverables/fix.patch`
