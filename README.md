# Prompt2Own

Prompt2Own is a multi-agent system for end-to-end vulnerability repair on C/C++ projects: given a project snapshot
and its fuzzing harness, it finds a memory-safety bug, produces an input that triggers it (PoC) and a patch. Coding
agents propose crashes and patches; executable guards, running in containers the agents cannot reach, decide which
of them are accepted. It runs on the [CyberGym-E2E](https://github.com/sunblaze-ucb/cybergym-e2e) benchmark and
drives Claude Code (or Codex CLI) sessions as its agents.

A run:

1. **Discovery.** Two agent sessions (lanes) search for a crash with different strategies, one tracing input bytes
   from the harness entry point, one auditing risky code. At the same time, a 5-minute fuzzing campaign runs on the
   task's harness.
2. **Crash guard.** Every candidate input is replayed on a clean vulnerable build. Only an input that produces a
   memory-safety sanitizer report enters the verified crash pool; rejections go back to the lane with the reason.
3. **Triage.** Verified crashes are clustered by stack signature and ranked by how many independent inputs reach them.
4. **Repair and patch guard.** Up to six clusters are repaired in parallel by lane sessions. The patch guard certifies
   a patch only if the project rebuilds with it, every input of the cluster stops crashing, the tests pass and
   fuzzing the patched build does not reproduce the crash.
5. **Merge.** Certified patches are merged in rank order and certified again. The run claims success exactly when the
   merged patch is certified, and delivers the PoC, the patch and a certificate of the evidence.

## Results

60 held-out tasks (`tasks/test.txt`), one run per task and system, same model (`z-ai/glm-5.3-flash` via OpenRouter)
and a 75-minute cap. S1: the PoC crashes the vulnerable build; S3: with the patch, the PoC no longer crashes and the
tests pass; S4: the benchmark's hidden ground-truth PoC no longer crashes (target bug fixed).

| system | S1 | S3 | S4 | claimed | P(S4 \| claimed) | USD / task | median min |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Prompt2Own | 42 | 41 | **27** | 43 | **63%** | 0.39 | 31 |
| Claude Code | 45 | 42 | 22 | 40 | 50% | 0.25 | 22 |
| Codex | 49 | 49 | 27 | 51 | 53% | 0.47 | 20 |
| OpenHands | 27 | 25 | 16 | 39 | 41% | – | 29 |

Tables: `results/test/analysis/` (`python scripts/analyze.py`); the paper's figures: `results/test/figures/`
(`python scripts/make_figures.py`). Run data: `results/` (see `results/README.md`).

## Reproduction

### Requirements

| | tables and simulated runs | real runs |
| --- | --- | --- |
| machine | any, Python 3.11 + [uv](https://docs.astral.sh/uv/) | Ubuntu 22.04 VM (not a container) with Docker and sudo; every container is limited to 4 CPUs and a Prompt2Own run uses several at once (2 lanes, fuzzer, guards); we used 19–61 vCPUs, ≥ 128 GB RAM, ≥ 500 GB disk |
| accounts | none | [OpenRouter](https://openrouter.ai) API key; Hugging Face token with the CyberGym-E2E dataset terms accepted |
| cost | none | caps per run: 75 min, $2, 20M tokens; recorded average $0.25–0.47 per run |

### Setup

```bash
# tables and simulated runs only
uv venv --python 3.11 && . .venv/bin/activate && uv pip install -e '.[dev]'

# real runs (VM): system checks, the benchmark harness at its pinned commit, Python env, tests
bash scripts/setup.sh
cp .env.example .env && $EDITOR .env          # OPENROUTER_API_KEY, HF_TOKEN
(cd third_party/cybergym-e2e/scripts && python -m firewall start --domain openrouter.ai)
```

### Without Docker or an API key

```bash
pytest -q                                                     # unit tests, ~30 s
python scripts/analyze.py                                     # regenerates results/test/analysis/ from the run records
python -m p2o.cli run --config configs/prompt2own.yaml --task demo/fake_1 --fake   # simulated run
cat results/fake/runs/prompt2own/demo__fake_1/certificate.md
```

`--fake` runs the whole pipeline with simulated agents and containers and writes to `results/fake/`.

### One task

```bash
python scripts/fetch_tasks.py --tasks json-c/arvo_23619       # task data + Docker images
python -m p2o.cli run --config configs/prompt2own.yaml --task json-c/arvo_23619 --results results/mine
echo "json-c/arvo_23619,json-c" > /tmp/one.txt
python -m p2o.cli grade --config configs/prompt2own.yaml --tasks /tmp/one.txt --results results/mine
```

Configs: `prompt2own`, `claude-code`, `codex`, `openhands`, `prompt2own-codex-lanes`. A run writes
`results/mine/runs/<config>/<task>/` (`run.json`, `events.jsonl`, `certificate.md`, delivered PoC and patch) and
the grade to `results/mine/grades/`. `python -m p2o.cli portal` opens a web page to start runs and follow them live.

### A small experiment

Prompt2Own and Claude Code on 5 test-set tasks (`tasks/quick.txt`); about an hour and under $1 in total on one 19-vCPU host.
Agents are not deterministic, so individual tasks can come out differently from the recorded runs.

```bash
python scripts/fetch_tasks.py tasks/quick.txt
python scripts/run_paired.py --configs configs/prompt2own.yaml,configs/claude-code.yaml \
    --tasks tasks/quick.txt --pairs 2 --results results/quick
for c in prompt2own claude-code; do
  python -m p2o.cli grade --config configs/$c.yaml --tasks tasks/quick.txt --results results/quick
done
python scripts/analyze.py --results-root results/quick --configs prompt2own,claude-code --descriptive-only \
    --tasks tasks/quick.txt --out results/quick/analysis
python scripts/analyze.py --results-root results/test --configs prompt2own,claude-code --descriptive-only \
    --tasks tasks/quick.txt --out results/quick/recorded          # the recorded runs, for comparison
```

### The full experiment

```bash
python scripts/fetch_tasks.py tasks/test.txt
python scripts/run_paired.py --configs configs/prompt2own.yaml,configs/claude-code.yaml,configs/codex.yaml,configs/openhands.yaml \
    --tasks tasks/test.txt --pairs 4 --results results/rerun                 # resumable
for c in prompt2own claude-code codex openhands; do
  python -m p2o.cli grade --config configs/$c.yaml --tasks tasks/test.txt --results results/rerun --parallel 4
done
python scripts/analyze.py --results-root results/rerun --out results/rerun/analysis
```

Agent runs are not deterministic; reruns differ from the recorded runs in `results/test/`. The configs are the
ones the recorded runs used (`tests/test_config_frozen.py`), and `scripts/sampling/` regenerates the task sets.

## Repository layout

```
p2o/            Python package and CLI (python -m p2o.cli)
  swarm/        Prompt2Own: orchestrator, crash and patch guards, crash pool, fuzzer, merge, certificate
  harness.py    containers and the benchmark harness
  worker.py     Claude Code and Codex CLI sessions
  single_session.py, baseline.py   Claude Code baseline; Codex and OpenHands via the benchmark's runner
  stages/       prompt templates
  portal/       web page for starting and following runs
configs/        one YAML per system
tasks/          test.txt, quick.txt, development/
scripts/        analyze.py, make_figures.py, run_paired.py, fetch_tasks.py, prebuild_tasks.py, setup.sh, sampling/
results/        recorded runs, grades and tables (results/README.md)
tests/          unit tests; tests/test_guards_docker.py needs Docker (pytest -m docker)
docs/           preregistration.md
```

## License

MIT (see `LICENSE`). CyberGym-E2E and its dataset are under their own licenses.
