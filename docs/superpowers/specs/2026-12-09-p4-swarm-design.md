# P4 "swarm": wide discovery + evidence-driven repair, gated by isolated guards

Date: 2026-12-09 · Deadline: final presentation 3PM PT today · Branch: `p4-swarm`

## Intent

Build a Prompt2Own configuration (P4) that beats Claude Code on CyberGym-E2E with the **same model**
(GLM-5.3-flash via OpenRouter) and the same per-task budget, and whose "success" is a guard-issued
certificate rather than an agent's self-report. Thesis (unchanged from proposal/midterm): agents fool
themselves; executable checks run outside their reach, in a production-like environment, decide what
counts. Midterm lesson: a guard only helps if it knows something the worker's own loop does not.
CyberGym-E2E's official loop already feeds back S1–S3, so P4's guards add (1) **bug coverage**
(fuzzer + multiple hunters + verified pool, patch every distinct crash) and (2) **patch generalization**
(crashing PoC variants + fuzzing the patched build). Failures route back as feedback, never kill the run.

## Goals / non-goals / anti-goals

- Goals: higher S3 and S4 than B2 on the 30 main tasks at a matched cap; higher precision of claimed
  success; a per-run certificate (evidence trail) usable as the demo.
- Non-goals: statistical significance across seeds; Codex harness; P0/P1/P2 ablations; LLM planner.
- Anti-goals: any guard or agent seeing ground truth (GT PoC, patch.diff, S4) during a run — Zhian's
  in-loop "GT tests" are explicitly not copied; hard gates that end a run; edits to the official grader.

## Approaches considered

- **A (chosen): wide discovery + evidence-driven repair.** Parallel Claude Code lanes + a libFuzzer lane
  feed a guard-verified crash pool; each distinct crash is repaired Zhian-style and certified; fixes merged.
  Attacks S1 misses, wrong-target lock-in and symptom patches.
- B: one discovery lane + Zhian-style repair. Simpler, leaves S1 misses and wrong-target untouched.
- C: one supervised Claude Code session with guard checkpoints. Cheapest, too close to B2 to beat it.
- Dropped: fresh-session stage graph (P3) — midterm showed hand-off loss and gate deaths.

## Design

```
DISCOVERY (parallel, ≤ 30 min)                     REPAIR (per distinct crash, ≤ 3 crashes)
 CC lane A (entry-path focus, resumable) ─┐         Mutator (fresh CC session) → variants ─► guard labels
 CC lane B (hotspot-audit focus)       ───┼─► POC GUARD ─► VERIFIED CRASH POOL ─► Patcher = finder lane,
 libFuzzer lane (no LLM, guard zone)   ───┘   (fresh ctr,   (dedup signature)      resumed session
                                               no network)                              │
                    PATCH GUARD: apply, build, own PoC + same-signature PoCs + crashing variants fixed,
                    tests pass, short fuzz of patched build seeded with PoCs (M2)
                    fail → feedback into the same session (M2: attribution picks re-patch vs re-investigate)
                                              ▼
                    MERGE certified fixes → final guard on merged patch → deliverables + CERTIFICATE
```

Components (my calls, adjustable by the builder):
- **Lanes**: each LLM lane is its own task container (existing `prepare_task`: leak cleanup, firewall,
  `/scripts` removed) running headless Claude Code. Sessions are **resumed** (`--resume <session_id>`)
  for feedback and for patching, so the agent that understood a bug also fixes it. Lanes differ only in
  a focus paragraph. Lane output: `pocs/*.bin` + `pocs/notes.json` (one line per PoC: intended location).
- **Fuzzer lane**: container from the guard-zone vulnerable build image (`vulnerable_build`), `--network none`,
  runs `/out/<fuzzer>` (name parsed from `run_poc.sh`) with libFuzzer flags from `run_poc.sh`
  (`-rss_limit_mb=2560 -timeout=25`) plus `-max_total_time=900 -fork=N -ignore_crashes=1`, empty corpus
  (+ `/out/*.dict` / `*_seed_corpus.zip` if present). Crash artifacts go to the PoC guard like any other.
- **PoC guard**: existing `run_poc` on the vulnerable build; accept = sanitizer report. **No RCA location
  match.** Signature = crash type + top-3 non-runtime function names. Rejections are fed back to the lane.
- **Verified crash pool**: append-only, written only by the orchestrator from guard verdicts; records
  source(s) per signature. Repair order: signatures found by >1 source, then LLM-found, then fuzzer-only;
  at most 3 repaired per task.
- **Patcher**: the finder lane's session resumed with the guard's sanitizer report; fuzzer-only crashes go
  to the lane with the fewest assignments. Writes `fix.patch` against `/src_backup` (existing convention).
- **Patch guard**: existing `exec_patch` extended to replay a list of PoCs (own + same-signature pool PoCs
  + M2 crashing variants). M2 adds a 3-min fuzz of the patched build seeded with those PoCs; a new crash
  with the same signature rejects.
- **Mutator (M2)**: fresh CC session in the finder's container, given the PoC hex, sanitizer report and
  harness; writes ≤ 8 variants; the PoC guard labels each crash/clean + signature.
- **Merge**: apply certified patches sequentially to a pristine tree; the final guard checks build, every
  pooled PoC with a certified fix, tests; on failure drop the last-added patch and retry (first is kept).
  Deliver merged patch + the PoC of the highest-priority certified crash.
- **Certificate**: `certificate.json` + `certificate.md` per run: crashes (source, signature, sanitizer
  excerpt), per-crash patch hunks, every guard verdict with logs, merged result. `claimed_success` for P4
  = final guard accepted (guard-issued, not self-report).

## Constraints

- Model GLM-5.3-flash for every agent; OpenRouter; total budget $150 (≈$35 already spent in midterm).
- Matched cap for P4 and the B2 rerun: **$2.00 and 75 min per task** (B2 rerun needed because the old cap was $0.75/45 min).
- Machine: 19 vCPU / 98 GB / ~180 GB free; P4 at 2–3 tasks in parallel.
- Guards never read ground truth; grader (`p2o grade`) runs only after a run ends, unchanged.

## Milestones

- **M1** (target ~7 AM PT): lanes + fuzzer + pool + PoC guard + resumed patcher + multi-PoC patch guard
  + merge + certificate; config `configs/p4.yaml`; fake-harness unit tests; pilot on the 3 dev tasks.
- **M2** (target ~9 AM PT): mutator, patched-build fuzz, failure attribution routing.
- Main runs 9 AM–1 PM: P4 and B2@$2 on `tasks/main30.txt`; grade; analysis + demo 1–3 PM.

## Evaluation methodology (revised 2026-12-09 02:20 PT, before any P4 run)

- **main30 is now a development set.** P4's design was informed by failure analysis of the midterm
  main30 runs (incl. post-hoc reading of grader logs), so results on it are reported only as
  "development set, design informed by it". P4 may be debugged/iterated on dev3 + main30 freely.
- **Held-out test set** `tasks/heldout20.txt` (`scripts/sample_heldout.py`, seed 20261209): 20 tasks,
  one per project, uniform per project, from projects never used in dev/main/reserves; drawn and
  committed (8d5b5e5) before any run on it. Infra-only replacement from its reserve (fetch fails,
  vulnerable build fails, or compile > 20 min), logged in `tasks/heldout_manifest.json`.
- **Freeze:** the P4 config + code commit used on the held-out set is recorded before its first
  held-out run; no change after. Headline = P4 vs B2x on the held-out set only.
- **Provenance of design choices** (for the paper): wrong-target fixes — CyberGym-E2E paper and our
  midterm; patch-all-distinct-crashes, multiple PoVs, post-patch fuzzing — AIxCC SoK (Atlantis,
  Buttercup, ARTIPHISHELL); semantic PoC variants, producer-side fixes, failure routing — Zhian README;
  resumed sessions — midterm hand-off loss.

## Evaluation

S1–S4 renamed in all new outputs as grader checks (PoC reproduces / own PoC fixed / tests pass /
target bug fixed). Report S3, S4, precision of claimed success (guard certificate vs self-claim),
distinct verified crashes per task, which source found the crash that got fixed, USD per S4. Post-hoc:
run P4's exec guards on B2's deliverables to count self-claims the guards would have rejected.

## Left to the builder

Prompt wording for lanes/mutator/patcher; thread-vs-process concurrency; exact dedup normalization;
fuzzer `-fork` count; how the orchestrator interleaves lane feedback rounds inside the 30-min window.
