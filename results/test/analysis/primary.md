# Primary results (pre-registered, Holm over RQ-A and RQ-B)

Pair: PROMPT2OWN vs CLAUDE-CODE. d is the per-task paired difference of claim scores; mean d carries a paired bootstrap 95% CI (10,000 resamples of tasks, seed 0). Holm adjusts the two raw p-values (family alpha = 0.05). The RQ-A CI is a project-clustered bootstrap of the S4 difference (10,000 resamples of projects, seed 0).

60 of 60 pre-registered tasks finished by both configs enter the tables; 0 excluded.

| RQ | outcome | test | counts | estimate | 95% CI | raw p | Holm p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RQ-A | S4 target bug fixed | exact two-sided McNemar | b (only PROMPT2OWN) = 8, c (only CLAUDE-CODE) = 3 | +0.083 ((b-c)/n) | [-0.017, +0.193] (project-clustered) | 0.2266 | 0.3341 |
| RQ-B | claim score c = +1 true success, 0 abstain, -1 false success | exact two-sided sign test on nonzero d = c(PROMPT2OWN) - c(CLAUDE-CODE) | d>0: 13, d<0: 6, d=0: 41 | mean d = +0.183 | [+0.000, +0.383] | 0.1671 | 0.3341 |

## Minimum detectable effect

With n = 60 paired tasks and realised discordance rate (b+c)/n = 0.183, the smallest |b-c|/n detectable with 80% power by exact two-sided McNemar at alpha = 0.05 is 0.155 (about 9.3 tasks); the observed |b-c|/n is below that threshold, so a non-significant RQ-A result is weak evidence of no effect (observed 0.083).
