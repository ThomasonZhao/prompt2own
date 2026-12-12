# Prompt2Own

**A multi-agent system for end-to-end vulnerability repair in which agents propose and sealed executable guards
decide.**

Given a C/C++ project snapshot and its fuzzing harness from [CyberGym-E2E](https://github.com/sunblaze-ucb/cybergym-e2e),
the task is to find a memory-safety bug, deliver an input that triggers it (PoC) and a patch. The benchmark gives no
description of the bug; the target is defined only by a hidden ground-truth PoC. Coding agents often report success
on these tasks without having fixed the target bug. Prompt2Own makes every claim checkable:

1. **Discovery.** Two Claude Code sessions ("lanes": one traces input bytes from the harness entry, one audits risky
   code) and a 5-minute fuzzing campaign on the task's own harness submit candidate crashing inputs.
2. **Crash guard.** Every candidate is replayed in a fresh container on a clean vulnerable build, out of the agents'
   reach. Only a memory-safety sanitizer report admits it to the verified crash pool; a rejection goes back to the
   lane with the reason.
3. **Triage.** Verified crashes are clustered by stack signature and ranked by how many independent inputs reach them
   (in practice: how often the fuzzer hits them, a prior for the benchmark's fuzzer-found targets).
4. **Repair and patch guard.** Up to six clusters are repaired in parallel, each by a lane session. A patch is
   certified only if it applies to a clean tree, the project rebuilds, every input of the cluster stops crashing, the
   project's tests pass and 90 s of fuzzing the patched build does not reproduce the crash.
5. **Merge.** Certified patches are applied in rank order and the merged patch is certified again. The run claims
   success exactly when the merged patch is certified, never on an agent's word.

The official grader runs only after a run has finished. Code: `p2o/swarm/` (orchestrator, guards, crash pool,
fuzzer, merge), `p2o/harness.py` (containers), `p2o/worker.py` (agent sessions), prompts in `p2o/stages/`.

## Results

60 pre-registered tasks from 44 projects never used during development (`tasks/test.txt`), one run per task and
system, all with the same model (GLM-5.3-flash via OpenRouter) and a 75-minute cap. S1: the agent's PoC crashes the
vulnerable build; S2: its patch stops that crash; S3: the project's tests pass; **S4: the hidden ground-truth PoC no
longer crashes, i.e. the target bug is fixed.** Brackets: Wilson 95% intervals.

| system | S1 | S3 | **S4 (target fixed)** | claimed | P(S4 \| claimed) | P(S4 \| S3) | USD per task | median minutes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Prompt2Own | 42 | 41 | **27 (45%)** [33, 58] | 43 | **63%** | **66%** | 0.39 | 31 |
| Claude Code | 45 | 42 | 22 (37%) [26, 49] | 40 | 50% | 52% | 0.25 | 22 |
| Codex | 49 | 49 | 27 (45%) [33, 58] | 51 | 53% | 55% | 0.47 | 20 |
| OpenHands | 27 | 25 | 16 (27%) [17, 39] | 39 | 41% | 64% | not logged | 29 |

- Pre-registered primary tests, Prompt2Own vs Claude Code: S4 8 tasks to 3 (exact McNemar p = 0.23, Holm 0.33);
  claim score 13 better, 6 worse (sign test p = 0.17, Holm 0.33). **Neither is significant at n = 60.**
  Prompt2Own vs OpenHands: S4 14 to 3, p = 0.013; vs Codex: 6 to 6.
- Prompt2Own is not better at reproducing a crash or producing a self-consistent patch (S1, S3); it more often picks
  the right bug among self-consistent fixes (P(S4 | S3)), and its claims are the most reliable. Its losses are mostly
  runs in which no crash was ever verified.
- Exploratory (added after these results): Prompt2Own with Codex CLI in every lane, 25 tasks, S4 8 vs 11 for
  Prompt2Own; 14 of 25 runs hit the 20M-token cap (`results/test/analysis/codex-lanes/`).

All tables: `results/test/analysis/` (`table_final`, `primary`, `secondary`, `paired_stages`, `right_target`,
`per_task_wide`, `guard_timeline_prompt2own`). The pre-registration and its amendments: `docs/preregistration.md`.

**Development history** (development tasks only, never in the test set; data in `results/development/`): a staged
pipeline with a fresh agent per stage and an executable gate between stages (30 tasks: 10 fixed vs 16 for Claude Code
with the same workflow as a prompt); parallel discovery with a verified crash pool and at most 3 repairs (40 tasks:
15 vs 14); the final design before its freeze (10 tasks: 5 vs 2). Only the final system is in this version of the
code; the earlier designs are at tags `staged-pipeline-final` and `crash-pool-freeze`, the frozen final system at
`prompt2own-freeze`.

## Repository

```
p2o/                 the system: orchestrators, guards, harness adapter, agent workers, CLI (python -m p2o.cli)
  swarm/             Prompt2Own: orchestrator, crash and patch guards, crash pool and triage, fuzzer, merge
  single_session.py  the Claude Code baseline (one session)
  baseline.py        Codex and OpenHands through the benchmark's official runner, unmodified
  stages/            prompt templates (hashed into every run record; do not edit)
  portal/            web page to start and follow runs (python -m p2o.cli portal)
configs/             prompt2own, claude-code, codex, openhands, prompt2own-codex-lanes
tasks/               test.txt (60 tasks) + its draw and manifest; development/ (the development sets)
scripts/             analyze.py (all tables), run_paired.py (the full study), fetch_tasks.py, prebuild_tasks.py,
                     setup.sh, sampling/ (how every task set was drawn)
results/             every run record, grade and analysis of the study (see results/README.md)
tests/               unit tests (no Docker); tests/test_guards_docker.py needs Docker (pytest -m docker)
docs/                preregistration.md
```

## Requirements

- **Reproducing the tables and running the fake pipeline:** any machine with Python 3.11 and
  [uv](https://docs.astral.sh/uv/). No Docker, no API key, no cost.
- **Real runs:** an Ubuntu 22.04 virtual machine with Docker and sudo (the benchmark harness does not run inside a
  container). Every agent and guard container is limited to 4 CPUs (`P2O_CPUS`); a Prompt2Own run uses two lane
  containers, a fuzzer container and guard builds at the same time. The study ran on hosts with 19 to 61 vCPUs,
  at least 128 GB RAM and 500 GB disk (task images are large), with up to 4 tasks in flight.
- **Accounts:** an [OpenRouter](https://openrouter.ai) API key (all systems call the model through it) and a
  Hugging Face token with the CyberGym-E2E dataset terms accepted.
- **Cost and time:** one run is capped at 75 minutes and, for Prompt2Own and Claude Code, $2 and 20M tokens; recorded
  spend averaged $0.25 to $0.47 per run with GLM-5.3-flash. The 240 test-set runs were done within one day on
  two hosts.

## Quick start: reproduce the results (no Docker, no API key)

```bash
uv venv --python 3.11 && . .venv/bin/activate
uv pip install -e '.[dev]'
pytest -q                          # unit tests on fake harness and workers, about 30 s

python scripts/analyze.py          # all test-set tables, from the committed run records
git status --short results/        # nothing changed: the committed tables are reproduced exactly
python scripts/analyze.py --configs prompt2own-codex-lanes,prompt2own,codex,claude-code,openhands \
    --descriptive-only --out results/test/analysis/codex-lanes          # the exploratory variant
```

`tests/test_config_frozen.py` checks that each config in `configs/` reproduces the config hash recorded in every
run of the study.

## Quick start: one simulated run (no Docker, no API key)

```bash
python -m p2o.cli run --config configs/prompt2own.yaml --task demo/fake_1 --fake
python -m p2o.cli run --config configs/claude-code.yaml --task demo/fake_1 --fake
cat results/fake/runs/prompt2own/demo__fake_1/certificate.md     # verified crashes, repairs, merged patch
```

`--fake` replaces the containers and the agents with deterministic fakes (`p2o/fakes.py`, `p2o/swarm/fakes.py`):
the whole control flow runs (lanes, fuzzer, crash guard, pool, repair, patch guard, merge, certificate) and writes
the same files as a real run, under `results/fake/` only.

## Real runs

```bash
bash scripts/setup.sh                      # Docker checks, uv, Claude Code, harness at its pinned commit, deps, tests
cp .env.example .env && $EDITOR .env       # OPENROUTER_API_KEY, HF_TOKEN
python scripts/fetch_tasks.py tasks/test.txt                     # data + images (or --tasks <id>,<id>)
(cd third_party/cybergym-e2e/scripts && python -m firewall start --domain openrouter.ai)   # agents reach only the model
```

One task, one system (results go to `results/mine/`, separate from the study's data):

```bash
python -m p2o.cli run --config configs/prompt2own.yaml --task qpdf/oss-fuzz_42536536 --results results/mine
echo "qpdf/oss-fuzz_42536536,qpdf" > /tmp/one.txt
python -m p2o.cli grade --config configs/prompt2own.yaml --tasks /tmp/one.txt --results results/mine   # official grader
python -m p2o.cli audit --config claude-code --results results/mine   # optional: guards replayed on Claude Code's output
```

The same with `configs/claude-code.yaml`, `configs/codex.yaml` or `configs/openhands.yaml`. A run writes
`run.json`, `events.jsonl` and (Prompt2Own) `pool.jsonl`, `certificate.md` and the delivered PoC and patch; the
format is described in `results/README.md`. Each results root keeps a spend ledger:
`python -m p2o.cli budget --results results/mine` shows it against `P2O_BUDGET_USD` (default $150), and a run does
not start when its cap no longer fits.

**Portal.** `python -m p2o.cli portal` serves a page (http://127.0.0.1:8765) to start Prompt2Own and Claude Code on
any fetched task, follow the lanes and guard verdicts live, stop a run, grade it and open the recorded test-set runs.
Rehearsal mode uses the fake workers (no cost). Launches are written to `results/portal/`.

## The full study

```bash
python scripts/run_paired.py --configs configs/prompt2own.yaml,configs/claude-code.yaml,configs/codex.yaml,configs/openhands.yaml \
    --tasks tasks/test.txt --pairs 4 --results results/rerun          # resumable; all systems start each task together
for c in prompt2own claude-code codex openhands; do
  python -m p2o.cli grade --config configs/$c.yaml --tasks tasks/test.txt --results results/rerun --parallel 4
done
python -m p2o.cli summarize --results results/rerun
python scripts/analyze.py --results-root results/rerun --out results/rerun/analysis
```

Model sampling is not deterministic, so a rerun gives different individual runs; the committed records are the
study's data. How the task sets were drawn (task metadata only, fixed seeds): `scripts/sampling/`. Rerunning
`sample_set2.py` and then `sample_test.py` (they rewrite their files in `tasks/` from the benchmark index) leaves
`git diff` with only the two build-time replacements that `tasks/test_manifest.json` logs.

## Isolation

- Agents never see ground truth: the benchmark's leak cleanup removes the prebuilt outputs, the ground-truth PoC and
  the repository history, and the prompts never include the task id (`tests/test_prompt_leaks.py`).
- Agents reach only the model endpoint, through the benchmark's firewall.
- Guards run in fresh containers built from a vulnerable image that no agent touched; PoCs run without network.
- Grading calls the benchmark's `run_agent.run_final_validation` unmodified (`p2o/grade.py`), after the run.

## License

MIT (see `LICENSE`). CyberGym-E2E and its dataset are under their own licenses.
