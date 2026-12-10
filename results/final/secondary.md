# Secondary results (descriptive, no multiplicity adjustment)

False-success rate alone favours systems that claim less, so it is always shown with the claim rate and the true-success count (claimed and S4). Rates are k/n = percent [Wilson 95% CI].

| config | n | claim rate | false-success rate | true successes (claimed and S4) | mean claim score |
| --- | --- | --- | --- | --- | --- |
| p4 | 40 | 26/40 = 65 [50, 78] | 11/40 = 28 [16, 43] | 15 | +0.10 |
| b2x | 40 | 22/40 = 55 [40, 69] | 12/40 = 30 [18, 45] | 10 | -0.05 |

## Paired rate differences (p4 - b2x)

Paired bootstrap 95% CI (10,000 resamples of tasks, seed 0).

| metric | p4 rate | b2x rate | difference | 95% CI |
| --- | --- | --- | --- | --- |
| PoC reproduces (S1) | 0.68 | 0.65 | +0.025 | [-0.075, +0.125] |
| own PoC fixed (S2) | 0.62 | 0.65 | -0.025 | [-0.150, +0.100] |
| tests pass (S3) | 0.62 | 0.65 | -0.025 | [-0.150, +0.100] |
| target bug fixed (S4) | 0.38 | 0.35 | +0.025 | [-0.100, +0.150] |
| false success (claimed, not S4) | 0.28 | 0.30 | -0.025 | [-0.125, +0.075] |
