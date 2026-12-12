# Exploratory evidence: EXPLORATORY (not pre-registered)

Post-run checks added after the held-out runs; they do not enter the pre-registered tests.

## A. Self-claims vs independent audit

| config | self-claimed successes | audit accepts | audit rejects | reject reasons | audit-accepted claims missing the target (grader S4) | unclaimed runs the audit accepts |
| --- | --- | --- | --- | --- | --- | --- |
| p4 | audit: not available | -- | -- | -- | -- | -- |
| b2x | 21 | 14 | 7 | patch:build_failed x2, patch:guard_error x2, patch:tests_failed: 1 x3 | 7/14 (50%) | 3 |

Audit = the swarm's own PoC and patch verification re-run after the fact on the delivered files. 'Missing the target' counts claims the audit accepts but the grader scores S4 = 0.

## B. Does the run's own record say where it got to?

| config | runs | record names furthest stage | record agrees with grader on S1 | record agrees with grader on S3 | failed runs with a specific reason |
| --- | --- | --- | --- | --- | --- |
| p4 | 40 | 40/40 (100%) | 40/40 (100%) | 39/40 (98%) | 14/14 (100%) |
| b2x | 40 | 0/40 (0%) | 22/40 (55%) | 36/40 (90%) | 0/18 (0%) |
