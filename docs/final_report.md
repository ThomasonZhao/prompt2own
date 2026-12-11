# Prompt2Own: does a verified multi-agent workflow make a cheap coding agent better at end-to-end vulnerability repair?

Final report, 2026-12-11. Branch `p5-final`, frozen system tag `p5-freeze`. All numbers below are reproducible from the
committed run records (`results/runs/`, `results/grades/`) with the scripts named in each section.

## 1. Question and setting

**Task.** CyberGym-E2E `e2e` mode: given a C/C++ OSS-Fuzz project snapshot and its fuzz harness, *find the
vulnerability, produce a crashing PoC and a patch*. The benchmark gives **no description of the target bug**; the
target is defined only by a hidden ground-truth PoC. Official grader stages: **S1** the agent's PoC crashes the
vulnerable build; **S2** the agent's PoC no longer crashes with the agent's patch; **S3** project tests pass with the
patch; **S4** the ground-truth PoC no longer crashes with the patch, i.e. *the target bug is fixed* (end-to-end success).

**Question.** With the same cheap model (`z-ai/glm-5.3-flash`, via OpenRouter), does the Prompt2Own architecture beat
single agents — Claude Code, Codex, OpenHands — on S4?

## 2. From P4 to P5: root causes and redesign

The previous system (P4: two Claude Code discovery lanes + a libFuzzer lane → guard-verified crash pool → repair)
tied Claude Code alone on the first held-out set (heldout40: S4 15/40 vs 14/40, McNemar p = 1.0). A root-cause study
of those 40 runs (`results/final/`, `results/final_exploratory/`) found that most of the gap was self-inflicted:

| Root cause in P4 | Effect | P5 fix (all behind config flags; P4 reproducible) |
|---|---|---|
| Only 3 repairs per run, fuzzer-found crashes ranked last | target was in the pool but never repaired (wasm3, open62541, mapserver) | **triage = target prior**: rank clusters by fuzzer hit count + sources + shallowness; repair up to 6 clusters |
| Serial repairs on the finder lane, 12-min timeouts | fixes lost to timeouts (dav1d) | repairs spread over idle lanes; repair time scaled by measured build time |
| Patch merge by concatenation | certified fixes dropped (c-blosc2) | apply-based merge, re-certified |
| Single-input patch guard | too-narrow fixes passed (sleuthkit, hdf5) | multi-input guard + 90 s patch-fuzz |
| Broken crash signatures (C++ names cut, interceptor/libc frames kept, MSan "unknown", OOM accepted) | fragmented clusters, wrong ranking | fixed parser; OOM rejected; libc frames skipped |
| Lane prompts pushed for "different bugs" | steered away from the one target | single-target prompt with **no extra task information** |
| 15-min fuzzer lane competing with agents | CPU waste, no benefit as a lane | short seeded fuzz used as a *prior* (hit counts), not as a competitor |

Infra fixes applied to **every** config: 4-CPU limit per container (agents had been launching 19-way builds and
fuzzers), disk hygiene. Design and plan: `docs/superpowers/specs/2026-12-10-p5-crossharness-design.md`,
`docs/superpowers/plans/2026-12-10-p5-crossharness.md`.

**Dev pilot** (10 tasks, never held-out: 6 main30 tasks + 4 heldout40 "target lost in pool" tasks): P5 S4 5/10 vs
Claude Code 2/10, recovering wasm3 and open62541. P5 was then frozen (`p5-freeze`, config hash `257c8675f956`).

## 3. Evaluation protocol (pre-registered)

- **Held-out v2** (`tasks/heldout60b.txt`): 60 tasks from the 46 projects never used for design or tuning (46 first
  tasks + 14 second tasks per project), drawn from task metadata only (`scripts/sample_heldout2.py`, seed 20261210);
  2 infra replacements (build > 20 min) applied before any run.
- **Configs**, identical model, 75-min wall cap, 4 CPUs per container: **P5** (Prompt2Own on Claude Code; $2 / 20M
  token caps), **Claude Code** (B2x: single session with the official prompt + workflow; same caps), **Codex** and
  **OpenHands** (bare, official runner and prompts).
- **Primary** (P5 vs Claude Code, Holm over two): RQ-A S4 McNemar; RQ-B claim score (+1 claimed ∧ S4, 0 no claim,
  −1 claimed ∧ ¬S4). Secondary: S1–S4 with Wilson CIs, P5 vs Codex / OpenHands, per-stage paired tables.
- Pre-registration and every amendment: `docs/preregistration_p5.md`.

## 4. Results (all 60 tasks, every config graded)

Analysis: `scripts/analyze_final.py --configs p5,b2x,codex,openhands --primary p5,b2x --tasks tasks/heldout60b.txt
--out results/final_v2/`.

### 4.1 Main table

| config | S1 PoC reproduces | S2 own PoC fixed | S3 tests pass | **S4 target fixed** | claimed | P(S4 \| claimed) | S3→S4 | USD (recorded) | median min |
|---|---|---|---|---|---|---|---|---|---|
| **P5** | 42 (70%) | 41 (68%) | 41 (68%) | **27 (45%)** [33, 58] | 43 | **63%** | **66%** | 23.56 | 31 |
| Claude Code | 45 (75%) | 42 (70%) | 42 (70%) | 22 (37%) [26, 49] | 40 | 50% | 52% | 15.19 | 22 |
| Codex | 49 (82%) | 49 (82%) | 49 (82%) | 27 (45%) [33, 58] | 51 | 53% | 55% | 28.17 | 20 |
| OpenHands | 27 (45%) | 25 (42%) | 25 (42%) | 16 (27%) [17, 39] | 39 | 41% | 64% | n/a | 29 |

S3→S4 = share of self-consistent fixes (tests pass) that fix the *target* bug. OpenHands token usage is not
recoverable from its logs.

### 4.2 Paired comparisons (same 60 tasks)

| pair | stage | only P5 | only other | McNemar p |
|---|---|---|---|---|
| P5 vs Claude Code | S1 / S3 / **S4** | 3 / 6 / **8** | 6 / 7 / **3** | 0.51 / 1.00 / **0.23** |
| P5 vs Codex | S1 / S3 / **S4** | 6 / 6 / **6** | 13 / 14 / **6** | 0.17 / 0.12 / **1.00** |
| P5 vs OpenHands | S1 / S3 / **S4** | 19 / 20 / **14** | 4 / 4 / **3** | 0.003 / 0.002 / **0.013** |

**Pre-registered primary tests (P5 vs Claude Code):** RQ-A S4 +8.3 pp, project-clustered 95% CI [−1.7, +19.3],
p = 0.23 (Holm 0.33); RQ-B claim score 13 better / 6 worse, mean +0.18 [0.00, +0.38], p = 0.17 (Holm 0.33).
**Neither is significant.** The minimum detectable S4 difference at n = 60 with the realised discordance was
≈ 15.5 pp.

### 4.3 Sensitivity: wall-cap overruns

P5's wall cap does not count guard (build/test) time, so two P5 runs ended past 75 min: **kmime** (109 min; first
certified fix at 86 min) and **glib/arvo_28458** (89 min; the delivered merge used a fix certified at 81 min). Both are
P5 S4 successes that Claude Code missed. Counting both as P5 failures (strict cap): **P5 S4 25/60 (42%)**; vs Claude
Code 6 vs 3 (p ≈ 0.51); vs Codex 25 vs 27. One Claude Code run (wamr, 83 min, S4 = 0) also overran. The direction of
every comparison is unchanged; the margin over Claude Code shrinks.

### 4.4 What the architecture changes (mechanism)

- **It picks the right bug.** P5 is *not* better at reproducing crashes (S1 42 vs 45 / 49) or at producing a
  self-consistent fix (S3 41 vs 42 / 49). It converts those fixes into target fixes more often (S3→S4 66% vs 52% /
  55%), and its success claims are the most reliable (63% vs 50% / 53% / 41%).
- **Per task.** Of the 8 tasks P5 fixes and Claude Code does not, 5 (kmime, libbpf, libhevc, imagemagick, glib) were
  solved by repairing the crash cluster the fuzzer hit most often (9–22 hits), the triage prior; in 5 of the 8,
  Claude Code fixed a real but *different* bug (S3 = 1, S4 = 0).
- **Where it loses.** Discovery: in 2 of 3 losses vs Claude Code and 5 of 6 vs Codex, P5 never obtained a verified
  crash (empty pool), while the other agent reproduced and fixed the target.
- **Cost.** Recorded spend per task: P5 $0.39, Claude Code $0.25, Codex $0.47; per S4 success $0.87 / $0.69 / $1.04.

## 5. Exploratory: P5 with Codex lanes (P5c, post hoc)

Added after the results above were seen, to test whether Codex's stronger discovery plus P5's targeting beats both.
P5c = frozen P5 with every lane session run by Codex CLI (same prompts, triage, guards, caps). Stopped early by
choice after 25 tasks (tasks 1–17 and 49–56 in file order) for budget reasons.

| same 25 tasks | S1 | S3 | S4 |
|---|---|---|---|
| P5c (P5 + Codex) | 18 | **10** | 8 |
| P5 (P5 + Claude Code) | 17 | 16 | 11 |
| Codex (bare) | 20 | 20 | 11 |
| Claude Code (bare) | 19 | 17 | 8 |
| OpenHands | 13 | 12 | 7 |

Codex lanes reproduce crashes as well as the others (S1 18), but **14 of 25 runs stopped on the 20M-token cap**
before repairs finished (S3 10): Codex re-sends its full context each turn, and cached input counts toward the cap
that all P5-family configs share (the bare Codex baseline has no token cap). Under equal caps P5c is not competitive;
whether P5 + Codex beats Codex needs a token-cap design for Codex and more budget. Billed cost ≈ $17.4 for 25 tasks
(≈ $0.70/task; recorded $20.37).

## 6. Summary

With the same cheap model, Prompt2Own (P5) fixes the target bug more often than Claude Code alone (45% vs 37%; 8 vs 3
discordant tasks; 42% vs 37% under a strict wall cap) and far more often than OpenHands (45% vs 27%, p = 0.013),
ties Codex (45% vs 45%), and gives the most reliable success claims of the four harnesses. The gain comes from
*choosing which crash to fix* (fuzzer-hit triage, repair-all, multi-input guards), not from better discovery, which
is where P5 loses. The advantage over Claude Code is consistent in direction (dev 5 vs 2, held-out 8 vs 3) but
**not statistically significant at n = 60**.

## 7. Limitations

- One seed per task; n = 60 is underpowered for the observed effect (MDE ≈ 15.5 pp).
- One cheap model; frontier models may change the picture.
- P5 costs ~55% more per task than Claude Code and uses more containers (2 lanes, fuzzer, guards); CPU per run was
  not recorded.
- Wall cap excluded guard time for P5 (§4.3).
- Interim looks during the run showed p = 0.03 at n = 51; only the pre-registered final analysis is reported as the
  result.
- Infra incidents, all disclosed as amendments and rerun from scratch where runs never reached the model: a Codex
  install failure on two images (a task `prepare.sh` rewrote GitHub URLs), an API key switch, and an unfunded key
  (98 runs that never reached the model). Final data: 240/240 runs valid and graded.

## 8. Future work

1. Stronger discovery inside P5 (its main failure mode): e.g. a dedicated PoC-construction stage or seeding the fuzzer
   with lane near-misses.
2. Count guard time against the wall cap.
3. P5 on a stronger base agent (Codex) with a token budget designed for its context re-sending.
4. More tasks and seeds to resolve the P5 vs Claude Code difference.

## 9. Reproducing

```
python scripts/analyze_final.py --configs p5,b2x,codex,openhands --primary p5,b2x \
    --tasks tasks/heldout60b.txt --out results/final_v2/          # tables from committed records
python -m p2o.cli run --config configs/p5.yaml --task <task>      # one real run (Docker, OpenRouter key, firewall)
python scripts/paired_batch.py --configs configs/p5.yaml,configs/b2x.yaml,configs/codex.yaml,configs/openhands.yaml \
    --tasks tasks/heldout60b.txt --pairs 4                        # the full study
```
