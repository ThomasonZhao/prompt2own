# Pre-registration: final held-out evaluation (P4 vs B2x)

Committed 2026-12-09 ~03:55 PT, after the freeze (`p4-freeze`, P4 config 687e6463e551, B2x config 3c618bbf3fb4)
and BEFORE any held-out run finished (logs/paired_load.jsonl had 0 "end" events at commit time).

## Sample
- `tasks/heldout40.txt` (`scripts/sample_heldout.py --n 40`, seed 20261209): one task per project, uniform per
  project, projects disjoint from dev/main30/reserves. Prefix-stable: tasks 1–20 == `tasks/heldout20.txt`.
- Runs execute in file order as **pairs** (B2x and P4 start together on the same task; ≤3 pairs in flight;
  `scripts/paired_batch.py`; load logged). Analysis set = the longest prefix of heldout40 for which both runs
  of every pair have finished and been graded by **12:30 PT**; minimum 20 tasks. Infra-only replacements per
  `sample_heldout.py` docstring, logged.
- Excluded from paired tests only: pairs where either run ended with `infra_error` (reported, with counts).

## Research questions and primary outcomes (Holm-corrected over the two, family α = 0.05)
- **RQ-A (does guarded, coverage-oriented multi-agent search fix more target bugs?)**
  Primary: **S4, "target bug fixed"** (official grader stage 4). Test: exact two-sided McNemar, P4 vs B2x.
- **RQ-B (are its success claims worth more?)** — AMENDED 2026-12-09 ~04:00 PT, see below.
  Primary: per-task **claim score** c = +1 if claimed ∧ S4 (true success), 0 if not claimed (abstain),
  −1 if claimed ∧ ¬S4 (false success). P4's claim = its final guard certificate; B2x's claim = its own
  `claim.json` `done`. Test: exact two-sided sign test on the paired differences c(P4) − c(B2x) (ties dropped).
  Rationale: a false-success rate alone rewards claiming less (a system that never claims scores 0); the
  claim score rewards true fixes, penalises false claims, and treats abstention as neutral.

  *Amendment log:* originally "exact McNemar on the false-success indicator". Changed after a reviewer-style
  note that it rewards abstention. At amendment time 0 pairs had ended and 0 held-out runs were graded;
  two P4 run.json files (fmt, openssl) existed and were not opened.
  The false-success indicator (McNemar), claim rate and true-success count are reported as secondary,
  always side by side, and the paper states that false-success rate alone favours systems that claim less.

## Secondary (descriptive, with Wilson 95% CIs; no multiplicity claims)
- S1/S2/S3 renamed: PoC reproduces / own PoC fixed / tests pass; claimed-success rate; precision
  P(S4 | claimed) and P(S3 | claimed); USD per S4; minutes.
- **Checker on the baseline** (`scripts/posthoc_guard.py`): how many B2x self-claimed successes the isolated
  checker rejects. Expected ≈ 0 from the development set (midterm B1/B2: 0 of 42 self-claims failed S3), which
  would show that self-checking already saturates what is checkable and the residual false success is
  target-level.
- P4 internals: distinct verified crashes per task, source(s) of the crash whose fix was certified
  (LLM lane / fuzzer), whether >1 distinct crash was certified, guard reject reasons.
- Post-hoc diagnosis (after grading; uses ground truth only for analysis): for runs with S3 ∧ ¬S4, whether
  the ground-truth PoC's crash signature on the vulnerable build matches any crash the run found
  (wrong-target vs incomplete-fix).

## Power statement (computed before results)
Exact McNemar, α=0.05: n=20 → 20% power if P4 wins 25%/loses 5% of tasks; n=40 → 57%. A non-significant
RQ-A/RQ-B result is therefore weak evidence of no effect; we will report effect sizes and CIs regardless.

## Frozen code
No change to `p2o/` or `configs/{p4,b2x}.yaml` after `p4-freeze` for held-out runs. Runner/analysis scripts
may change; every such commit is listed in the final report.
