# Run data

Every number in the paper is computed from the files in this directory. Each experiment directory is a
*results root*: `runs/<system>/<task>/` holds one run, `grades/<system>/<task>.json` its official grade, and
`summary.csv` one row per run (`python -m p2o.cli summarize --results <root>`). Task ids are written with
`__` instead of `/` in file names (`curl/arvo_66012` -> `curl__arvo_66012`).

```
test/                         held-out test set, 60 tasks (tasks/test.txt): the paper's main results
  runs/, grades/              prompt2own, claude-code, codex, openhands (60 tasks each)
                              prompt2own-codex-lanes (exploratory variant, 25 tasks)
  analysis/                   tables from `python scripts/analyze.py` (main comparison)
  analysis/codex-lanes/       the same tables for the exploratory variant on its 25 tasks
  figures/                    the paper's figures (`python scripts/make_figures.py`)
  excluded-runs/              runs that failed for infrastructure reasons and were rerun from scratch
  logs/                       batch and grading logs of the test-set runs
development/                  reported only as development data (none of these tasks is in the test set)
  1-staged-pipeline/          first design on development set 1 (tasks/development/set1.txt, 30 tasks)
  2-crash-pool/               second design on development set 2 (tasks/development/set2.txt, 40 tasks)
  3-final-pilot/              final design before the freeze (tasks/development/pilot.txt, 10 tasks)
    first-attempt/            an earlier, ungraded pilot of a draft of the final design (6 tasks)
```

## Systems

| directory | system | used in |
| --- | --- | --- |
| `prompt2own` | Prompt2Own, the final system (`configs/prompt2own.yaml`) | test set, final pilot |
| `claude-code` | Claude Code, one session, official prompt plus the root cause -> PoC -> patch workflow (`configs/claude-code.yaml`) | test set, final pilot, development set 2 |
| `codex`, `openhands` | Codex and OpenHands, run unmodified by the benchmark's official runner (`configs/codex.yaml`, `configs/openhands.yaml`) | test set |
| `prompt2own-codex-lanes` | exploratory: Prompt2Own with Codex CLI in every lane session (`configs/prompt2own-codex-lanes.yaml`) | test set (25 tasks) |
| `staged-pipeline` | first design: a fresh agent per stage (root cause, PoC, patch) and an executable gate between stages | development set 1 |
| `claude-code-official-prompt` | Claude Code with the benchmark's official prompt only | development set 1 |
| `claude-code-workflow-prompt` | Claude Code with the official prompt plus the workflow (lower caps than `claude-code`) | development set 1 |
| `crash-pool` | second design: parallel discovery and a fuzzer, verified crash pool, at most 3 repairs | development set 2 |
| `prompt2own-draft` | a draft of the final design | final pilot, first attempt |

The code for the first two designs is not part of this repository version; their run records are kept as data.

## What a run directory holds

| file | content |
| --- | --- |
| `run.json` | the run record: status, stop reason, claimed success, token usage, USD, seconds, model, config hash, prompt hash |
| `events.jsonl` | every orchestrator event with a timestamp: agent sessions, guard verdicts (`poc_verdict`, `repair_verdict`, `merge_verdict`), caps, delivery |
| `pool.jsonl` | Prompt2Own: every crash the crash guard accepted, with its signature and source (`lane:entry`, `lane:hotspot`, `fuzzer`) |
| `certificate.json`, `.md` | Prompt2Own: the verified crash clusters, repair attempts, merge and the final claim |
| `merged.patch`, `deliverables/` | the delivered patch and PoC (`deliverables/poc.bin`, `deliverables/fix.patch`) that the grader scored |
| `ledger.jsonl` | staged pipeline only: the facts each gate accepted |

A grade file holds the official grader's four checks: `s1` the agent's PoC crashes the vulnerable build, `s2` it
no longer does with the agent's patch, `s3` the project's tests pass, `s4` the hidden ground-truth PoC no longer
crashes (the target is fixed). Agent transcripts, fuzzer corpora and build directories are not in the repository.

## Recorded identifiers

Run records keep the identifiers used while the study ran. `run.json` field `config` and the guard names in
`events.jsonl` (`swarm_poc` = crash guard, `swarm_patch` = patch guard; `exec_poc` / `exec_patch` = the staged
pipeline's gates) are unchanged. `tests/test_config_frozen.py` checks that each committed config reproduces the
`config_hash` recorded in its runs.

| recorded `config` | directory | config hash |
| --- | --- | --- |
| `p5` | `prompt2own` | `257c8675f956` (test set, final pilot) |
| `p5c` | `prompt2own-codex-lanes` | `30a86c791481` |
| `b2x` | `claude-code` | `aadaca083931` (test set, final pilot); `3c618bbf3fb4` (development set 2, an earlier version of the config) |
| `codex`, `openhands` | `codex`, `openhands` | `c595badc8e43`, `81d32fd274dc` |
| `p3` | `staged-pipeline` | `fb41ddb16869` |
| `b1`, `b2` | `claude-code-official-prompt`, `claude-code-workflow-prompt` | `f58ddb8f09a3`, `21157656666c` |
| `p4` | `crash-pool` | `687e6463e551` |

The development analyses (`development/*/analysis/`, `development/2-crash-pool/audit/`) were written while the
study ran and use these recorded identifiers in their tables.

## Notes

- `test/excluded-runs/`: `codex-install-failure-*` are Codex runs whose agent install failed in the task
  container (a task's `prepare.sh` rewrote GitHub URLs); `unfunded-api-key/` are runs started while the API key
  had no credit, so they never reached the model. All of them were rerun from scratch; the reruns are in
  `test/runs/`. The pre-registration amendments (`docs/preregistration.md`) list each incident.
- `development/2-crash-pool/audit/`: Prompt2Own's guards replayed on Claude Code's deliverables after the runs
  (`python -m p2o.cli audit`).
- `development/1-staged-pipeline/analysis/ground-truth-signatures/`: crash signatures of the ground-truth PoCs of
  a few tasks, used only after the runs to check which bug an agent had fixed.
- `*/smoke/`: smoke-test runs on the tuning tasks before each development study.
- `development/3-final-pilot/first-attempt/`: not graded; two `events.jsonl` files there contain an interleaved
  line from concurrent writes and are kept as recorded, so this directory has no `summary.csv`.
