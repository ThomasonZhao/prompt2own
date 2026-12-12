# Pre-registration: held-out evaluation of Prompt2Own against Claude Code, Codex and OpenHands

Committed 2026-12-10 ~02:40 PT, before any run on the test set (baselines started right after this commit; Prompt2Own
started only after its freeze, recorded below as an amendment).

> This copy uses the repository's current names and file paths; the content is otherwise unchanged. The original, with the
> identifiers used at the time (P5 = Prompt2Own, B2x = Claude Code, P5c = Prompt2Own with Codex lanes, heldout60b =
> the test set, heldout40 = development set 2, tag p5-freeze = prompt2own-freeze), is `docs/preregistration_p5.md`
> at commit `0b530e6`.
> Run records keep those identifiers (see `results/README.md`).

Development set 2 (40 tasks, `tasks/development/set2.txt`) and its pre-registered comparison were used to diagnose
the previous design and are reported only as development evidence.

## Sample
- `tasks/test.txt`: `scripts/sampling/sample_test.py`, seed 20261210, task metadata only. Projects never used before
  (not in `tasks/development/set1_manifest.json`, not in `tasks/development/set2.txt`): 46 projects. Pass 1 = one task
  per project (46), pass 2 = a second task per project in the same shuffled order; first 60 = analysis sample
  (46 pass-1 + 14 pass-2).
- Infra-only replacements (fetch failure, vulnerable build failure, build > 20 min) from `tasks/test_draw.txt` lines
  61+ in order, logged in `tasks/test_manifest.json`. Applied before any run: duckdb/arvo_56682 →
  gpsd/oss-fuzz_42537879, wolfssl/oss-fuzz_445773944 → libxaac/arvo_61789.
- Optional extension (only if all 60 × 4 finish by ~Fri 00:00 PT): the remaining reserve lines in order; analysis then
  uses the longest complete prefix.

## Configs (identical model `z-ai/glm-5.3-flash` via OpenRouter, 75-min wall cap, per-container limit 4 CPUs)
- **Prompt2Own**, `configs/prompt2own.yaml`, frozen at tag `prompt2own-freeze` (hash appended below at freeze).
- **Claude Code**: one session with the official prompt + workflow, `configs/claude-code.yaml` (unchanged, $2 / 20M
  caps).
- **Codex**: unmodified official runner, iterative e2e prompt, `configs/codex.yaml`.
- **OpenHands**: unmodified official runner, `--prompt-style no-test`, `configs/openhands.yaml`.

## Outcomes and tests
- **Primary (Holm over the two, α = 0.05), Prompt2Own vs Claude Code:**
  - RQ-A: S4 (ground-truth PoC fixed), exact two-sided McNemar; also project-clustered bootstrap 95% CI of the S4
    difference (10,000 resamples of projects, seed 0).
  - RQ-B: claim score (+1 claimed ∧ S4, 0 not claimed, −1 claimed ∧ ¬S4), exact two-sided sign test on paired
    differences; mean d with paired bootstrap CI.
- **Secondary (descriptive, no multiplicity claim):** S1–S4 with Wilson CIs for all four configs; Prompt2Own and
  Claude Code each vs Codex and vs OpenHands (McNemar on S4 + clustered CI); claim precision (Prompt2Own, Claude Code
  only); USD (OpenHands USD may be unavailable for runs cut by the cap); wall time.
- **Analysis set:** tasks where every config has a run and an official grade. A run that dies before the agent's first
  model call is retried once; if it fails again it counts as a failure and is listed. `infra_error` runs are listed.
- Script: `python scripts/analyze.py` (`--configs prompt2own,claude-code,codex,openhands --primary
  prompt2own,claude-code --tasks tasks/test.txt`), output in `results/test/analysis/`.

## Disclosures fixed in advance
- Baselines (Claude Code, Codex, OpenHands) may start before Prompt2Own and run on a different host (30 vCPU) than
  part of the Prompt2Own runs (19 vCPU); per-container CPU limits and caps are identical, so wall-clock is not compared
  across hosts.
- Prompt2Own uses more containers per run (2 lanes, fuzzer, guards) than single-agent baselines; this is part of its
  cost.
- No Prompt2Own change after the freeze; no change to baseline configs or prompts after this commit.

## Amendments
- **2026-12-10 ~09:35 PT — Prompt2Own freeze (before any Prompt2Own run on the test set).** Tag `prompt2own-freeze`; config
  hash `257c8675f956`, templates hash `e2cc7e436eb9`. Go/no-go on the pilot (`tasks/development/pilot.txt`, results in
  `results/development/3-final-pilot/`): Prompt2Own S4 5/10 vs Claude Code 2/10 (same host, paired, CPU-limited);
  lost-in-pool regression tasks recovered 2/4 (wasm3, open62541; mapserver, sleuthkit not) → **go**, no tuning
  iteration. The only code change after the pilot runs started is the libc-frame signature fix (commit 6e13eda),
  included in the freeze.
- **2026-12-10 ~09:45 PT — Codex install fix (infra).** Codex runs on irssi/arvo_31491, libwebp/oss-fuzz_382816119
  and wamr/oss-fuzz_404921047 ended `infra_error: agent_setup_failed` before any model call: these task images rewrite
  github.com URLs in their git config, so the official installer's nvm clone failed (also on the automatic retry).
  The runner now ignores image git config during agent install (commit 0a1d48b); the 3 Codex runs were archived
  (`results/test/excluded-runs/codex-install-failure-1/`) and rerun. No other run is affected (Claude Code/OpenHands
  installs do not clone from GitHub). Outcome: irssi ran normally on the rerun; libwebp and wamr failed the install
  again (the rewrite is not in system or global git config). Per the "Analysis set" rule (retried, failed again) they
  **count as Codex failures** and are listed separately; Codex results are also reported without these two tasks.
  **Superseded ~14:00 PT:** root cause found — these tasks' official `prepare.sh` writes a global
  `url."file:///deps/git/github.com/".insteadOf https://github.com/` (offline builds), and the images' git 2.25 ignores
  `GIT_CONFIG_GLOBAL`. The runner now moves `~/.gitconfig` aside during the agent install only and restores it before
  the agent starts (commit 58767f7), so the agent sees the official environment. Both Codex runs were rerun with the
  install succeeding; the user asked for every config to have valid results on all 60 tasks, so the reruns replace the
  failed attempts (archived in `results/test/excluded-runs/codex-install-failure-2/` and `-3/`).
- **2026-12-10 ~10:30 PT — API key switch (infra).** Both hosts were using the same OpenRouter key, which was close to
  its spend limit. The big host was switched to a second key: the baseline batch was paused (in-flight Codex/OpenHands
  child runs completed normally) and the Prompt2Own batch for tasks 31–60 restarted. Runs interrupted by the switch
  (Prompt2Own: flatbuffers, gdal, librawspeed; Claude Code: gdal, gpsd, libxslt) never finished, were archived and are
  rerun from scratch; no finished run was discarded. No config, prompt or cap changed.
- **2026-12-10 ~11:25 PT — unfunded second key (infra).** The second key's OpenRouter account had no credits: every
  model call from runs started on the big host after the switch (18:01 UTC) returned HTTP 402 ("requires more
  credits"), so all 98 such runs (Prompt2Own 29, Claude Code 23, Codex 23, OpenHands 23) failed without the agent ever
  running. They are archived (`results/test/excluded-runs/unfunded-api-key/`) and excluded; they will be rerun if the
  key is funded. Runs on the original key never hit 402. If the 60-task set cannot be completed, the analysis set is
  the longest set of tasks with all four configs finished on a working key (per the "Analysis set" rule), reported
  with the reason.
- **2026-12-10 ~18:45 PT — EXPLORATORY config, Prompt2Own with Codex lanes, added after the test-set results were
  seen.** The primary analysis above is final (all 60 × 4 graded; Prompt2Own vs Claude Code not significant). The
  variant (`configs/prompt2own-codex-lanes.yaml`) is the frozen Prompt2Own with every lane session run by Codex CLI
  instead of Claude Code (same prompts, triage, repair, guards, merge, caps and model). It was motivated by the
  test-set result itself (Prompt2Own ties Codex; Prompt2Own's losses are discovery failures, Codex's strength), so any
  result of it on the test set is **exploratory, post hoc**, not confirmatory, and is reported separately from the
  pre-registered comparison. No Prompt2Own/baseline config, prompt or result changes.
- **2026-12-10 ~19:45 PT — Codex-lanes variant stopped; wall-cap disclosure.** The variant was stopped by the user's
  choice after 25 tasks (1–17 and 49–56 in file order; budget): 14 of 25 runs hit the shared 20M-token cap. Reported
  as exploratory. Post-hoc check: Prompt2Own's wall cap does not count guard time; two Prompt2Own runs ended past
  75 min (kmime 109 min, glib/arvo_28458 89 min, both S4 = 1). The report gives a strict-cap sensitivity analysis (both
  counted as failures) next to the pre-registered result; neither changes the direction of any comparison.
- Baselines started on the big host at ~02:45 PT; Prompt2Own test-set runs are split across hosts: tasks 1–30 on the
  19-vCPU host, 31–60 on the 30-vCPU host (concurrently with the remaining baseline runs there).
