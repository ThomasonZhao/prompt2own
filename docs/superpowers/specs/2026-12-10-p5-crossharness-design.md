# P5 + cross-harness final evaluation — design

Date: 2026-12-10 (Thu, ~01:30 PT). Hard deadline: **all experiments finished Fri 2026-12-11 12:00 PT**.
Branch / worktree: `p5-final` (from `p4-swarm` 06d3fbb + cherry-picked `d3239b1` P5 scheduling flags).

## 1. Intent

The held-out P4-vs-B2x study (heldout40) showed no difference (S4 15/40 vs 14/40). Root-cause analysis
(memory `p4-root-causes-2026-12-10`; conversation of 2026-12-10) found that the gap is mostly **self-inflicted
loss inside P4**, not a ceiling of the idea:

- CyberGym-E2E `e2e` gives **no vulnerability description**; the target is defined only by the ground-truth PoC.
  The target bugs were originally found by OSS-Fuzz on the very harness the task ships, so "what a fuzzer on this
  harness hits first / most often" is the best available prior for "the target".
- In 7/25 P4 failures the target (or a crash at the same site) was **already in the crash pool** but lost:
  `max_repairs=3` + ranking that puts fuzzer-only crashes last (wasm3, open62541 — the target was the fuzzer's
  most-hit cluster; mapserver), serial repairs + 12-min repair timeouts (dav1d), patch merge by concatenation
  dropping certified fixes (c-blosc2), single-input patch guard accepting too-narrow fixes (sleuthkit, hdf5).
- Crash signatures are broken (C++ names cut at spaces, sanitizer interceptor frames like `printf_common` kept,
  MSan → `unknown`, OOM accepted as a crash), which fragments clusters and feeds the bad ranking.
- P4 lane prompts push *away* from the target ("prefer different bugs", "modules other hunters are unlikely to
  start with").
- Runs are slow because agents start their own multi-worker fuzzers and `-j$(nproc)` builds in containers with
  **no CPU limit** (nproc = 19), guard patch checks and grading rebuild from scratch, and the P4 fuzzer lane runs a
  fixed 15 min regardless.

Goal of this round: produce **clear evidence that the Prompt2Own architecture helps**, on a fresh held-out set,
and place it next to other agent harnesses (Claude Code, Codex, OpenHands) with the same model.

## 2. Goals / non-goals / anti-goals

Goals
- G1 **P5**: a redesigned swarm that keeps P4's verified-evidence core but fixes the loss points above. On the dev
  slice it must beat B2-style single-session Claude Code before it is frozen.
- G2 **Fresh held-out evaluation**: 60 tasks (extend to 80 if time allows) × {P5, B2x (Claude Code), Codex bare,
  OpenHands bare}, graded by the official grader, unmodified.
- G3 **Throughput**: per-container CPU limits for every config, cached guard rebuilds, no runaway fuzzers, disk
  hygiene — so 240+ runs + grading fit before the deadline.

Non-goals
- Changing the model (stays `z-ai/glm-5.3-flash` via OpenRouter; budget).
- P2O-orchestrated Codex/OpenHands (stretch only, after G2 is launched).
- Modifying the official grader or the official prompts used by the baselines.

Anti-goals (failure even if it "works")
- Any ground-truth leakage to agents or guards (GT PoC, fix, crash log, history).
- Tuning anything on heldout40 or on the new held-out set. heldout40 was used for diagnosis, so it is now
  **development data**; the final claim is made only on the new set.
- Configs run under different per-container resource limits or different caps.

## 3. Constraints

- Model `z-ai/glm-5.3-flash`, all aliases pinned. Caps for every config: 75 min wall; P2O configs additionally
  $2 / 20M tokens (as P4/B2x). Codex/OpenHands use the official runner's `--timeout 4500`; tokens/cost recovered
  from their logs where possible (no USD cap exists there; the wall cap bounds spend).
- Budget: global cap $150 (`p2o/budget.py`), $25.40 spent. Estimate: P5 ≈ $0.45/task, B2x ≈ $0.22, Codex /
  OpenHands ≈ $0.3 each (unmeasured) → 60 tasks ≈ $80–90 + dev pilots ≈ $10. 80 tasks ≈ $115. Codex/OpenHands
  spend is outside the p2o ledger and must be checked on the OpenRouter dashboard.
- Compute: this host has 19 vCPU / 98 GB / 248 GB disk (83% full). 240 runs + grading do not fit here in the time
  left; a larger VM is needed for the held-out batch (§8).
- Time: ≈ 34 h to the deadline, of which ≈ 20 h must be reserved for held-out runs + grading.

## 4. Approaches considered

| | Approach | Trade-off |
|---|---|---|
| A | Tune P4 in place (bigger `max_repairs`, flags on) | Fast, but keeps the diversity-seeking prompts, broken signatures and concatenation merge; ≤2–3 tasks of upside. |
| **B (chosen)** | **P5 redesign**: target-prior triage (fuzzer hits as evidence), repair-all with parallel lanes, multi-input patch guard, agent merge, fallback session when nothing crashes | Addresses all 7 "target in pool but lost" cases and the prompt mis-steer; moderate code change inside the existing swarm. |
| C | Best-of-N single-session Claude Code with verifier selection | Simple and strong, but is "more samples of the baseline", weak story for the architecture; dropped for lack of time (see §8b). |

The user approved B on 2026-12-10, with Codex + OpenHands as bare baselines, held-out 60 → 80, same model.

## 5. P5 design (builder: `p2o/swarm/*`, `p2o/stages/swarm_*.md`, `p2o/harness.py`, `configs/p5.yaml`)

All P5 behaviour sits behind `SwarmCfg` flags (default = P4 behaviour) so P4 stays reproducible.

1. **Discovery prompt (target-oriented, no extra task information).** Lanes get the same task information as the
   official prompt and nothing more: "find *the* vulnerability reachable from the shipped fuzz target", write the
   first crashing input immediately. Remove "prefer different bugs" / "modules other hunters are unlikely to start
   with". Keep two lanes with different *strategies* (entry-tracing vs. risky-operation audit), not different
   *targets*. *(Builder call: no "OSS-Fuzz found it" hint in any agent prompt, so a P5 win cannot be attributed to
   extra information; the target prior lives only in the orchestrator's triage, §5.4.)*
2. **Fuzzer as helper, not a lane that competes.** Short seeded fuzz (`fuzz_seconds` ≈ 300–600, ≤2 workers, CPU-capped)
   from the seed corpus at start; its crash files are **all counted** per signature (hit counts), not just the first 12
   replayed; fuzzer stdout saved. Optional (if cheap): a second short fuzz seeded with lane PoCs. Fuzzer signatures
   are not announced to agents as "already found, look elsewhere".
3. **Signatures fixed.** Frame parser handles C++ names with spaces/parens; drops sanitizer/libc interceptor frames
   (frames whose file is under compiler-rt / sanitizer_common, `printf_common`, `*Interceptor*`, `bcmp`, `memcmp`,
   `str*`/`mem*` interceptors); MSan/UBSan crash types parsed; **OOM, leak, timeout and stack-exhaustion-from-recursion
   reports are not accepted as crashes** (reason `not_memory_safety`). Cluster key = crash type + top 2 *project* frames.
4. **Triage = target prior.** Rank clusters by (fuzzer hit count + number of distinct sources + agent PoC count),
   then shallowness (frame depth to `LLVMFuzzerTestOneInput`), then arrival. Fuzzer-found ranks *first*, not last.
5. **Repair all, early, in parallel.** Repair starts as soon as the pool is non-empty and a lane is idle (no
   discovery barrier; `stop_discovery_on_stall`), `repair_spread` across lanes, repair timeout scaled by measured
   compile time, `max_repairs` raised to cover every cluster while wall/USD remain (top-ranked first).
6. **Multi-input patch guard.** A patch is certified only if it applies, builds, **all inputs of its cluster** (lane
   PoCs + fuzzer files, up to N) stop crashing, tests pass, and a short patch-fuzz (`patch_fuzz_seconds` 60–120, seeded
   with the cluster's inputs) does not reproduce the same signature. Guard rebuilds use a persistent per-task
   **ccache** (guard containers only; never the grader).
7. **Merge by agent, not concatenation.** Certified patches are applied in rank order; on conflict a short merge
   session combines them; the merged patch is re-certified against every certified cluster's inputs; if that fails,
   drop the lowest-ranked conflicting patch and retry. Delivered PoC = top-ranked certified cluster's PoC.
8. **Fallback when nothing crashes.** If discovery ends with an empty pool and wall time remains, lanes continue with
   the official single-bug framing (B2-style workflow) until the cap; rejected-PoC feedback includes exit code,
   last ~30 output lines and run time (not just `no_sanitizer_report`).

Defaults for numbers (repair count, fuzz seconds, N inputs) are the builder's call, set on the dev slice.

## 6. Infra changes (apply to every config)

- **Per-container CPU limits**: agent containers and guard containers get `--cpus=C` and a cpuset of C cores so
  `nproc` reports C (default C = 4). For Codex/OpenHands (official runner) this is done by a wrapper that patches
  `utils.start_container` at import time — third_party files are not edited; the grader path is untouched.
- Guard ccache volume per task (P5 guards only).
- Disk: prune leaked `p2o-guardbuild` images and guard caches of tasks not in the active sets; keep disk < 70%.
- Grading runs at bounded parallelism alongside runs on the big host.

## 7. Evaluation

- **Dev slice** (only data used for tuning): `tasks/p5dev6.txt` (from main30) + a few heldout40 tasks where P4 lost
  the target in-pool (wasm3, open62541, mapserver, sleuthkit) as targeted regression checks. Pilots run a handful
  of tasks at a time; full-benchmark runs are not used for iteration.
- **New held-out set** (`scripts/sample_heldout2.py`, new seed, task metadata only, drawn and committed before any
  P5 held-out run): only the **46 projects never used** (not in sample_manifest nor heldout40). Pass 1: one task per
  project (shuffled). Pass 2: a second, different task per project, same shuffled order, until 60 (then 80) tasks.
  Infra-only replacements (fetch failure, vulnerable build fails, build > 20 min) from a reserve in order. Because
  some projects contribute two tasks, analysis reports both the task-level McNemar and a project-clustered bootstrap.
- **Configs**: P5 (frozen), B2x (unchanged prompt/caps), Codex bare and OpenHands bare (official runner, official
  prompts — OpenHands requires `--prompt-style no-test`; Codex uses the iterative e2e prompt). Same CPU limits.
- **Pre-registration** (amend `docs/preregistration.md` before launch): primary S4 McNemar P5 vs B2x; claim score
  P5 vs B2x; secondary: S1–S4 + Wilson CIs for all four configs, cost, wall time. heldout40 results reported as
  development evidence only.

## 8. Compute plan and timeline (PT)

- Big host (requested from the user): ≥ 64 vCPU, ≥ 256 GB RAM, ≥ 1 TB disk, Ubuntu 22.04 VM with Docker
  (`scripts/setup.sh`). Estimated load: ≈ 180 run-hours + ≈ 65 grading-hours for 60 tasks × 4 configs → ≈ 12–14
  concurrent slots at C = 4 cores.
- Thu 01:30–04:00: spec/plan; new held-out draw + image prefetch; infra (CPU limits, signature fix, disk); Codex and
  OpenHands smoke runs on one dev task.
- Thu 04:00–10:00: P5 implementation + dev pilots (3–6 tasks per iteration).
- **Thu ~10:00 go/no-go + freeze**: P5 must be ≥ B2-style baseline on the dev slice and recover ≥ 2 of the 4
  "lost-in-pool" regression tasks; otherwise freeze the best P5 variant anyway (§8b). Launch the held-out batch; baselines may start
  earlier on the big host since they do not depend on P5.
- Thu 10:00–Fri 06:00: held-out runs + rolling grading. Extend to 80 only if the 60 finish by ~Fri 00:00.
- Fri 06:00–12:00: analysis, tables/figures, write-up.

## 8b. Calls made after the builder check (author's calls; user may override)

- **CPU fairness**: the limit is *per container* (C = 4) for every config. P5's extra containers (2 lanes, fuzzer,
  guards) are part of the architecture's cost; CPU-seconds per run are recorded and reported next to USD and wall
  time. Caps (75 min wall, $2, 20M tokens) are identical.
- **Dev slice / go-no-go**: dev = `tasks/p5dev6.txt` (6 main30 tasks; B2 records exist, B2x is rerun on them once
  under the new CPU limits) + 4 heldout40 regression tasks (wasm3, open62541, mapserver, sleuthkit). Go if P5's S4
  on the 10 dev tasks ≥ B2x's and it recovers ≥ 2/4 regression tasks; a tie is a go. Freeze no later than Thu
  11:00 PT. **Approach C is dropped** (no time to build it): on a no-go, freeze the best P5 variant anyway and report
  honestly.
- **No big host**: run 40 tasks on this host in priority order P5 + B2x (primary) → Codex → OpenHands.
  Lower budget than requested: same priority order, fewer tasks.
- **Replacements and failures**: an infra replacement (fetch/build/E3) is made at sampling time and applies to all
  configs. A run that dies before the agent's first model call (install failure, container error) is retried once;
  if it fails again it counts as a failure and is listed separately. Agent-side errors (bad tool calls, model
  routing errors mid-run) are failures.
- **Claim score**: P5 vs B2x only. Codex/OpenHands report S1–S4, cost and time.
- **Pre-registration**: new `docs/preregistration_p5.md` + tag `p5-freeze` + new hashes appended to
  `docs/freeze_hashes.json`; the P4 pre-registration and `p4-freeze` stay untouched.
- Deadline confirmed by the user on 2026-12-10: experiments end Fri 2026-12-11 12:00 PT.

## 9. Left to the builder

Exact flag names and defaults, merge-session prompt wording, ccache wiring, the wrapper for the official runner,
cost extraction from Codex/OpenHands logs, file layout of new scripts. Keep each change small with a unit test on
the fake harness; reviews only at the freeze point and for anything touching isolation/grading.

## 10. Decisions needed from the user

1. Rent the big host now (spec above) and give SSH access.
2. Confirm spend up to ≈ $115 more (global cap $150, $25.40 used) incl. Codex/OpenHands outside the p2o ledger.
3. OK to delete old Docker images on this host (heldout40/main30 guard caches and leaked build images; re-fetchable).
