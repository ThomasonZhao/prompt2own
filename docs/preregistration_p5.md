# Pre-registration: P5 + cross-harness held-out evaluation (held-out v2)

Committed 2026-12-10 ~02:40 PT, BEFORE any run on `tasks/heldout60b.txt` (baselines start right after this commit;
P5 starts only after its freeze, recorded below as an amendment). Design: `docs/superpowers/specs/2026-12-10-p5-crossharness-design.md`.
The earlier P4 pre-registration (`docs/preregistration.md`) and its results (heldout40) are unchanged; heldout40 was
used to diagnose P4 and is reported only as development evidence.

## Sample
- `tasks/heldout60b.txt`: `scripts/sample_heldout2.py`, seed 20261210, task metadata only. Projects never used before
  (not in `tasks/sample_manifest.json`, not in `tasks/heldout40.txt`): 46 projects. Pass 1 = one task per project (46),
  pass 2 = a second task per project in the same shuffled order; first 60 = analysis sample (46 pass-1 + 14 pass-2).
- Infra-only replacements (fetch failure, vulnerable build failure, build > 20 min) from `heldout80b.txt` lines 61+ in
  order, logged in `tasks/heldout80b_manifest.json`. Applied before any run: duckdb/arvo_56682 → gpsd/oss-fuzz_42537879,
  wolfssl/oss-fuzz_445773944 → libxaac/arvo_61789.
- Optional extension (only if all 60 × 4 finish by ~Fri 00:00 PT): the remaining reserve lines of heldout80b in order;
  analysis then uses the longest complete prefix.

## Configs (identical model `z-ai/glm-5.3-flash` via OpenRouter, 75-min wall cap, per-container limit 4 CPUs)
- **P5** — Prompt2Own swarm, `configs/p5.yaml`, frozen at tag `p5-freeze` (hash appended below at freeze).
- **B2x** — single-session Claude Code with the official prompt + workflow, `configs/b2x.yaml` (unchanged, $2 / 20M caps).
- **Codex** — bare official runner, iterative e2e prompt, `configs/codex.yaml`.
- **OpenHands** — bare official runner, `--prompt-style no-test`, `configs/openhands.yaml`.

## Outcomes and tests
- **Primary (Holm over the two, α = 0.05), P5 vs B2x:**
  - RQ-A: S4 (ground-truth PoC fixed), exact two-sided McNemar; also project-clustered bootstrap 95% CI of the S4
    difference (10,000 resamples of projects, seed 0).
  - RQ-B: claim score (+1 claimed ∧ S4, 0 not claimed, −1 claimed ∧ ¬S4), exact two-sided sign test on paired
    differences; mean d with paired bootstrap CI.
- **Secondary (descriptive, no multiplicity claim):** S1–S4 with Wilson CIs for all four configs; P5 and B2x each vs
  Codex and vs OpenHands (McNemar on S4 + clustered CI); claim precision (P5, B2x only); USD (OpenHands USD may be
  unavailable for runs cut by the cap); wall time.
- **Analysis set:** tasks where every config has a run and an official grade. A run that dies before the agent's first
  model call is retried once; if it fails again it counts as a failure and is listed. `infra_error` runs are listed.
- Script: `scripts/analyze_final.py --configs p5,b2x,codex,openhands --primary p5,b2x --tasks tasks/heldout60b.txt
  --out results/final_v2/`.

## Disclosures fixed in advance
- Baselines (B2x, Codex, OpenHands) may start before P5 and run on a different host (30 vCPU) than part of the P5
  runs (19 vCPU); per-container CPU limits and caps are identical, so wall-clock is not compared across hosts.
- P5 uses more containers per run (2 lanes, fuzzer, guards) than single-agent baselines; this is part of its cost.
- No P5 change after `p5-freeze`; no change to baseline configs or prompts after this commit.

## Amendments
- **2026-12-10 ~09:35 PT — P5 freeze (before any P5 run on heldout60b).** Tag `p5-freeze`; P5 config hash
  `257c8675f956`, templates hash `e2cc7e436eb9`. Go/no-go on the dev slice (`tasks/dev10_p5.txt`, results in
  `results/dev_v2/`): P5 S4 5/10 vs B2x 2/10 (same host, paired, CPU-limited); lost-in-pool regression tasks
  recovered 2/4 (wasm3, open62541; mapserver, sleuthkit not) → **go**, no tuning iteration. The only code change after
  the dev runs started is the libc-frame signature fix (commit 6e13eda), included in the freeze.
- **2026-12-10 ~09:45 PT — Codex install fix (infra).** Codex runs on irssi/arvo_31491, libwebp/oss-fuzz_382816119
  and wamr/oss-fuzz_404921047 ended `infra_error: agent_setup_failed` before any model call: these task images rewrite
  github.com URLs in their git config, so the official installer's nvm clone failed (also on the automatic retry).
  The runner now ignores image git config during agent install (commit 0a1d48b); the 3 Codex runs were moved to
  `results/aborted/codex_install/` and rerun. No other run is affected (B2x/OpenHands installs do not clone from GitHub).
  Outcome: irssi ran normally on the rerun; libwebp and wamr failed the install again (the rewrite is not in system or
  global git config). Per the "Analysis set" rule (retried, failed again) they **count as Codex failures** and are
  listed separately; Codex results are also reported without these two tasks.
  **Superseded ~14:00 PT:** root cause found — these tasks' official `prepare.sh` writes a global
  `url."file:///deps/git/github.com/".insteadOf https://github.com/` (offline builds), and the images' git 2.25 ignores
  `GIT_CONFIG_GLOBAL`. The runner now moves `~/.gitconfig` aside during the agent install only and restores it before
  the agent starts (commit 58767f7), so the agent sees the official environment. Both Codex runs were rerun with the
  install succeeding; the user asked for every config to have valid results on all 60 tasks, so the reruns replace the
  failed attempts (archived in `results/aborted/codex_install2` and `codex_install3` on the big host).
- **2026-12-10 ~10:30 PT — API key switch (infra).** Both hosts were using the same OpenRouter key, which was close to
  its spend limit. The big host was switched to a second key: the baseline batch was paused (in-flight Codex/OpenHands
  child runs completed normally) and the P5-h2 batch restarted. Runs interrupted by the switch (P5: flatbuffers, gdal,
  librawspeed; B2x: gdal, gpsd, libxslt) never finished, were archived in `results/aborted/keyswitch/` and are rerun
  from scratch; no finished run was discarded. No config, prompt or cap changed.
- **2026-12-10 ~11:25 PT — unfunded second key (infra).** The second key's OpenRouter account had no credits: every
  model call from runs started on the big host after the switch (18:01 UTC) returned HTTP 402 ("requires more
  credits"), so all 98 such runs (P5 29, B2x 23, Codex 23, OpenHands 23) failed without the agent ever running. They
  are archived in `results/aborted/credit402/` (list in the big host's `logs/archive402_applied.txt`) and excluded;
  they will be rerun if the key is funded. Runs on the original key never hit 402. If the 60-task set cannot be
  completed, the analysis set is the longest set of tasks with all four configs finished on a working key (per the
  "Analysis set" rule), reported with the reason.
- **2026-12-10 ~18:45 PT — EXPLORATORY config P5c, added after the held-out v2 results were seen.** The primary
  analysis above is final (all 60 × 4 graded; P5 vs B2x not significant). P5c = the frozen P5 swarm with every lane
  session run by Codex CLI instead of Claude Code (same prompts, triage, repair, guards, merge, caps and model). It was
  motivated by the held-out result itself (P5 ties Codex; P5's losses are discovery failures, Codex's strength), so
  any P5c result on heldout60b is **exploratory, post hoc**, not confirmatory, and is reported separately from the
  pre-registered comparison. No P5/baseline config, prompt or result changes.
- **2026-12-10 ~19:45 PT — P5c stopped; wall-cap disclosure.** P5c was stopped by the user's choice after 25 tasks
  (1–17 and 49–56 in file order; budget): 14 of 25 runs hit the shared 20M-token cap. Reported as exploratory in
  `docs/final_report.md` §5. Post-hoc check: P5's wall cap does not count guard time; two P5 runs ended past 75 min
  (kmime 109 min, glib/arvo_28458 89 min, both S4 = 1). The report gives a strict-cap sensitivity analysis (both
  counted as failures) next to the pre-registered result; neither changes the direction of any comparison.
- Baselines started on the big host at ~02:45 PT; P5 held-out runs are split across hosts: tasks 1–30 on the 19-vCPU
  host, 31–60 on the 30-vCPU host (concurrently with the remaining baseline runs there).
