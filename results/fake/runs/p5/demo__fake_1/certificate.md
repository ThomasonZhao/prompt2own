# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|parse`

- sources: fuzzer, lane:entry, lane:hotspot
- PoC: `results/fake/runs/p5/demo__fake_1/pool/0.bin` (+2 same-signature PoCs)

```
==1==ERROR: AddressSanitizer: heap-buffer-overflow
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "FIX", "pocs_fixed": 3, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/fake/runs/p5/demo__fake_1/deliverables/poc.bin`
- fix.patch: `results/fake/runs/p5/demo__fake_1/deliverables/fix.patch`
