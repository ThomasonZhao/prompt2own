# Primary results (pre-registered, Holm over RQ-A and RQ-B)

Pair: P4 vs B2X. d is the per-task paired difference of claim scores; mean d carries a paired bootstrap 95% CI (10,000 resamples of tasks, seed 0). Holm adjusts the two raw p-values (family alpha = 0.05).

40 of 40 pre-registered tasks finished by both configs enter the tables; 0 excluded.

| RQ | outcome | test | counts | estimate | 95% CI | raw p | Holm p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RQ-A | S4 target bug fixed | exact two-sided McNemar | b (only P4) = 4, c (only B2X) = 3 | +0.025 ((b-c)/n) | -- | 1.0000 | 1.0000 |
| RQ-B | claim score c = +1 true success, 0 abstain, -1 false success | exact two-sided sign test on nonzero d = c(P4) - c(B2X) | d>0: 8, d<0: 3, d=0: 29 | mean d = +0.150 | [-0.075, +0.375] | 0.2266 | 0.4531 |

## Minimum detectable effect

At n = 40 and realised discordance rate (b+c)/n = 0.175, no effect size reaches 80% power (no discordant tasks, or too few for the exact test to ever reject).
