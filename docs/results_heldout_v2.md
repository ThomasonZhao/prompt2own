# Held-out v2 results: Prompt2Own P5 vs Claude Code, Codex, OpenHands

60 CyberGym-E2E tasks (`tasks/heldout60b.txt`, never used for design), one run per config per task, all graded by
the official grader. Same model for every harness (`z-ai/glm-5.3-flash` via OpenRouter), 75-min wall cap, 4 CPUs per
container. Pre-registration: `docs/preregistration_p5.md` (incl. amendments). Full tables: `results/final_v2/`.

## Main table (all 60 tasks, every config)

| config | S1 PoC reproduces | S2 own PoC fixed | S3 tests pass | **S4 target bug fixed** | claimed | P(S4 \| claimed) | S3→S4 | USD | median min |
|---|---|---|---|---|---|---|---|---|---|
| **P5 (Prompt2Own)** | 42 (70%) | 41 (68%) | 41 (68%) | **27 (45%)** | 43 | **63%** | **66%** | 23.56 | 31 |
| Claude Code (B2x) | 45 (75%) | 42 (70%) | 42 (70%) | 22 (37%) | 40 | 50% | 52% | 15.19 | 22 |
| Codex | 49 (82%) | 49 (82%) | 49 (82%) | 27 (45%) | 51 | 53% | 55% | 28.17 | 20 |
| OpenHands | 27 (45%) | 25 (42%) | 25 (42%) | 16 (27%) | 39 | 41% | 64% | n/a* | 29 |

S3→S4 = share of self-consistent fixes (tests pass) that also fix the *target* bug. *OpenHands token usage is not
recoverable from its logs.

## Paired S4 (same tasks)

| pair | only P5 | only other | S4 diff | 95% CI (project-clustered) | McNemar p |
|---|---|---|---|---|---|
| P5 vs Claude Code (primary, RQ-A) | 8 | 3 | +8.3 pp | [−1.7, +19.3] | 0.23 (Holm 0.33) |
| P5 vs Codex | 6 | 6 | 0 | [−11.3, +11.3] | 1.00 |
| P5 vs OpenHands | 14 | 3 | +18.3 pp | [+3.4, +33.3] | 0.013 |

Primary RQ-B (claim score, P5 vs Claude Code): 13 tasks better, 6 worse, mean +0.18 [0.00, +0.38], p = 0.17
(Holm 0.33). Neither pre-registered primary test is significant; the minimum detectable S4 difference at n = 60
with the realised discordance was ≈ 15.5 pp, the observed one is 8.3 pp.

## What the architecture changes

- **Picking the right bug.** P5 is not better at reproducing a crash (S1 42 vs 45 / 49) or at producing a
  self-consistent fix (S3 41 vs 42 / 49). It is better at making that fix the *target* fix: 66% of its S3 fixes are
  S4, vs 52% (Claude Code) and 55% (Codex). Its success claims are the most trustworthy (63% vs 50% / 53% / 41%).
- **Mechanism, task by task.** Of the 8 tasks P5 solves and Claude Code does not, 5 (kmime, libbpf, libhevc,
  imagemagick, glib) were solved by repairing the crash cluster the fuzzer hit most often (9–22 hits) — the
  "fuzzer hits as a target prior" triage; in 5 of the 8, Claude Code fixed a real but *different* bug (S3 = 1, S4 = 0).
- **Where P5 loses.** Its losses are discovery failures: in 2 of 3 losses vs Claude Code and 5 of 6 vs Codex, P5
  never obtained a verified crash (empty pool). Better discovery (e.g. a stronger PoC-writing stage) is the obvious
  next lever.
- **Cost.** P5 spends $0.39 per task vs $0.25 (Claude Code) and $0.47 (Codex); $0.87 per solved task vs $0.69 / $1.04.

## Honest summary

With the same cheap model, the Prompt2Own architecture fixes the target bug more often than Claude Code alone
(45% vs 37%, 8 vs 3 discordant tasks) and much more often than OpenHands (45% vs 27%, significant), ties Codex on
S4, and gives the most reliable success claims of all four harnesses. The advantage over Claude Code is consistent in
direction (dev set 5 vs 2, held-out 8 vs 3) but not statistically significant at n = 60.

## Sensitivity and exploratory follow-up

- **Strict wall cap.** Two P5 S4 successes (kmime 109 min, glib/arvo_28458 89 min) ended past the 75-min cap because
  guard time is not counted. Counting both as failures: P5 S4 25/60 (42%), vs Claude Code 6 vs 3 (p ≈ 0.51), vs
  Codex 25 vs 27. Directions unchanged.
- **P5c (P5 with Codex lanes, exploratory, 25 tasks):** S4 8 vs P5 11 / Codex 11 on the same tasks; 14 of 25 runs hit
  the shared 20M-token cap before repairs finished. See `docs/final_report.md` §5.

## Run integrity

All 240 runs completed with a working API key; no infra exclusions remain. Infra incidents (all disclosed as
amendments): Codex install failure on two images (git `insteadOf` written by the task's `prepare.sh`; fixed and
rerun), an API key switch, and an unfunded second key (98 runs that never reached the model, archived and rerun).
