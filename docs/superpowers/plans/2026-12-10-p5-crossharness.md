# P5 + Cross-Harness Evaluation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build P5 (fixed swarm), CPU-limited infra, bare Codex/OpenHands baselines and a fresh held-out set, then run
the held-out comparison P5 / B2x / Codex / OpenHands before Fri 2026-12-11 12:00 PT.

**Architecture:** P5 = P4 swarm (`p2o/swarm/`) with every change behind a `SwarmCfg` flag (defaults = P4) plus a new
`configs/p5.yaml`. Infra: a CPU-limit shim around the official `utils.start_container`. Baselines: a thin wrapper that
runs the official `run_agent.py` for `codex` / `openhands` and writes records in our layout.

**Tech Stack:** Python 3.11, pydantic, typer, pytest (fake harness/worker in `p2o/fakes.py`, `p2o/swarm/fakes.py`),
Docker, official CyberGym-E2E harness at `third_party/cybergym-e2e` (never edited).

**Spec:** `docs/superpowers/specs/2026-12-10-p5-crossharness-design.md`

## Global Constraints

- Model `z-ai/glm-5.3-flash` for every config; caps 75 min wall; P2O configs also $2 and 20M tokens.
- Per-container CPU limit C (env `P2O_CPUS`, default 4) for every agent and guard container of every config; grading
  (`p2o/grade.py` → `run_final_validation`) is not limited and not modified.
- `third_party/` files are never edited; `configs/p4.yaml`, `configs/b2x.yaml` and the P4 templates stay byte-identical
  (their hashes are frozen). New templates get new file names.
- No agent prompt contains information beyond the official prompt (no "OSS-Fuzz found it" hint).
- No tuning on the new held-out set; dev = `tasks/p5dev6.txt` + heldout40 {wasm3, open62541, mapserver, sleuthkit}.
- Every task: unit test on fakes, `pytest -q` green, commit. Run all commands from the task's worktree with
  `.venv/bin/python`. Never read or print `.env`.

**Cut from the spec (builder call):** guard ccache (§5.6/§6) — OSS-Fuzz build scripts vary in how they take `CC`,
so a `ccache clang` wrapper risks false `build_failed`; CPU limits are the main speed win. Saving fuzzer stdout is optional.

## Review Focus

- MSan / UBSan reports (`WARNING: MemorySanitizer`, `runtime error:`) must get a real crash type, not `unknown`.
- C++ frames with spaces/templates (`N_BELE_RTP::LEPolicy::get64(void const*) const`) must not be cut at the first space.
- An ASan "out of memory" / "rss limit" report must be rejected by the PoC guard, never pooled or repaired.
- Two certified patches touching the same file must merge into one applicable diff (no `patch_apply_failed` from concatenation).
- A container started while another holds the same cpuset still gets `--cpus C` (oversubscription is allowed, unlimited is not).

Each line is pinned by a test in the owning task (Tasks 2, 2, 2, 4, 1).

---

## Parallel tracks

| Track | Tasks | Worktree branch | Depends on |
|---|---|---|---|
| Infra | 1 | `p5-infra` | — |
| Signatures/triage | 2, 3 | `p5-sig` | — |
| Orchestrator | 4, 5, 6 | `p5-orch` | interface of Task 3 (fixed below) |
| Baselines | 7 | `p5-base` | Task 1 |
| Held-out set | 8 | `p5-heldout` | — |
| Runs/analysis (coordinator) | 9, 10, 11 | `p5-final` | all |

Branches are cut from `p5-final` and merged back by the coordinator.

---

### Task 1: CPU-limit shim

**Files:** Create `p2o/cpulimit.py`; Modify `p2o/harness.py` (call `cpulimit.install(self.u)` in the real harness
`__init__`), `p2o/cli.py` (nothing else needed if harness installs it); Test `tests/test_cpulimit.py`

**Interfaces:**
- Produces: `install(utils_module, cpus: int | None = None) -> None` — idempotent; wraps
  `utils_module.start_container` so that after the original returns a container id it runs
  `docker update --cpus <C> --cpuset-cpus <set> <cid>`. `C = cpus or int(os.environ.get("P2O_CPUS", "4"))`;
  `C <= 0` disables. Cpusets are contiguous blocks of C cores handed out round-robin over
  `os.cpu_count() // C` blocks (shared blocks allowed). A failing `docker update` logs a warning and keeps the container.
- Produces: `cpuset_for(slot: int, cpus: int, ncpu: int) -> str` (e.g. `cpuset_for(1, 4, 19) == "4-7"`).

- [ ] Step 1: tests — `test_cpuset_blocks` (`cpuset_for(0,4,19)=="0-3"`, `cpuset_for(4,4,19)=="0-3"` wraps after 4 blocks);
  `test_install_calls_docker_update` (fake utils with `start_container` returning `"cid1"`, monkeypatched
  `subprocess.run` records argv; assert `["docker","update","--cpus","4","--cpuset-cpus","0-3","cid1"]`);
  `test_install_idempotent` (install twice → one update per start); `test_disabled_when_zero` (P2O_CPUS=0 → no update);
  `test_update_failure_keeps_container` (run returns rc=1 → start still returns `"cid1"`).
- [ ] Step 2: run `pytest tests/test_cpulimit.py -v` → FAIL (module missing).
- [ ] Step 3: implement `p2o/cpulimit.py`; call `install(self.u)` where the real harness imports the official `utils`.
- [ ] Step 4: `pytest -q` → all pass. Manual check: `docker run -d --rm ubuntu sleep 60` through the wrapped function in a
  python one-liner, then `docker exec <cid> nproc` prints `4`.
- [ ] Step 5: commit `feat(infra): per-container CPU limit shim (P2O_CPUS, default 4)`.

### Task 2: Sanitizer parsing and crash signatures

**Files:** Modify `p2o/harness.py` (`parse_sanitizer`), `p2o/guards/exec_poc.py` (`crash_type`), `p2o/swarm/pool.py`
(`crash_signature`), `p2o/swarm/guards.py` (`check_poc` rejection); Test `tests/test_sigs_p5.py`
(fixtures: real report snippets from `results/runs/p4/*/` events — upx, harfbuzz, mapserver, zlib, libheif)

**Interfaces:**
- `crash_type(report) -> str | None` now also matches `WARNING: MemorySanitizer: <type>` and UBSan
  `runtime error:` (→ `"UndefinedBehaviorSanitizer:<first word after 'runtime error:'>"`); "attempting double-free"
  → `"AddressSanitizer:double-free"`; ASan "out of memory" → `"AddressSanitizer:out-of-memory"`.
- `is_resource_exhaustion(report: str | None) -> bool` in `p2o/guards/exec_poc.py`: true for ASan out-of-memory,
  `rss limit`, `malloc limit`, libFuzzer out-of-memory/timeout.
- `parse_sanitizer` keeps the full function name up to the ` /` or ` (` that starts the location (C++ names with spaces
  and templates kept), drops frames whose function is a sanitizer interceptor (`printf_common`, names containing
  `Interceptor`, `__interceptor_`, `internal_`) or whose location is under `compiler-rt/` / `sanitizer_common/`.
- `crash_signature(report, frames, depth: int = 3)` unchanged signature; P5 passes `depth=2` via
  `SwarmCfg.sig_depth: int = 3`.
- `check_poc` returns `reject(..., "resource_exhaustion")` when `is_resource_exhaustion(report)`, only if
  `SwarmCfg.reject_oom: bool = False` is on (pass as kwarg `reject_oom`). Leaks and stack-overflow stay accepted
  (spec deviation, builder call: OSS-Fuzz targets can be leaks/stack-overflows).

- [ ] Step 1: tests with exact assertions: upx frame → `N_BELE_RTP::LEPolicy::get64(void const*) const`;
  mapserver report → signature skips `printf_common`, starts `msSetError`; zlib MSan → type
  `MemorySanitizer:use-of-uninitialized-value`; double free → `AddressSanitizer:double-free`; libheif OOM →
  `is_resource_exhaustion` True and `check_poc(..., reject_oom=True)` reason `resource_exhaustion`; P4 default path
  (`reject_oom=False`, depth 3) yields the old signature string for a plain C report (regression).
- [ ] Step 2: run → FAIL. Step 3: implement. Step 4: `pytest -q` green. Step 5: commit `fix(swarm): sanitizer parsing, signatures, OOM rejection (P5 flags)`.

### Task 3: Triage ranking (target prior)

**Files:** Modify `p2o/swarm/pool.py`, `p2o/config.py` (`SwarmCfg`); Test `tests/test_pool_triage.py`

**Interfaces:**
- `CrashEntry.hits: int = 1` — incremented on every `add` with the same signature (beyond the extra-PoC cap too).
- `CrashPool.ranked(policy: str = "p4") -> list[CrashEntry]`; `"p5"` key =
  `(-(e.hits + len(set(e.sources))), depth(e), e.first_seen)`, `depth` = number of project frames before
  `LLVMFuzzerTestOneInput` in `e.frames` (unknown → 99). `"p4"` = current behaviour exactly.
- `SwarmCfg.triage: str = "p4"`; `SwarmCfg.max_fuzz_checks: int = 12` (P4 constant becomes this default);
  fuzzer crash replays run with `ThreadPoolExecutor(max_workers=4)` when `triage == "p5"`.

- [ ] Step 1: tests — fuzzer entry with hits=5 outranks a lane entry with hits=1 under `p5`, and the order is the old one
  under `p4`; equal score → shallower first; `hits` counts adds past `MAX_EXTRA_POCS`.
- [ ] Step 2–4: fail → implement → `pytest -q` green. Step 5: commit `feat(swarm): p5 triage ranking by hits/sources/depth`.

### Task 4: Mechanical patch merge

**Files:** Modify `p2o/swarm/orchestrator.py` (`_merge`), `p2o/config.py`; Test `tests/test_swarm_merge.py` (fake harness)

**Interfaces:**
- `SwarmCfg.merge: str = "concat"` (`"apply"` for P5).
- `merge_patches(patches: list[str], apply_fn) -> tuple[str, list[int]]` in new `p2o/swarm/merge.py`: applies patches in
  order with `apply_fn(text) -> bool` (forward-only, skip on failure) and returns the combined diff plus indices kept.
  Real `apply_fn` runs in a lane container: `cd /src && patch -p1 --forward --batch` from a pristine copy, final diff via
  `diff -ruN --label a/<p> --label b/<p> /src_backup/<p> /src/<p>` over the touched files.
- Under `"apply"`, `_merge` builds the combined diff once, then runs the existing re-check/drop-lowest loop on it.

- [ ] Step 1: tests — two patches editing different hunks of the same file merge into one diff that `patch --dry-run`
  accepts (use a temp dir and the real `patch` binary on the host); a conflicting second patch is skipped and its index
  is not in `kept`; `"concat"` keeps P4 behaviour (existing tests unchanged).
- [ ] Step 2–4: fail → implement → green. Step 5: commit `feat(swarm): apply-based patch merge (P5)`.

### Task 5: P5 discovery prompt, richer reject feedback, fallback rounds

**Files:** Create `p2o/stages/swarm_discover_p5.md`; Modify `p2o/swarm/orchestrator.py`, `p2o/types.py`
(`PoCRun.output_tail: str = ""`), `p2o/harness.py` (`run_poc` fills last 30 lines), `p2o/config.py`;
Test `tests/test_swarm_p5_flow.py`, extend `tests/test_prompt_leaks.py` to the new template.

**Interfaces:**
- `SwarmCfg.discover_template: str = "swarm_discover.md"`; P5 uses `swarm_discover_p5.md`: same structure as the P4 file
  but "find **the** vulnerability reachable from the fuzz target" and step 4 says "write the input that reproduces it as
  soon as you have one; you may add up to 2 more candidates if unsure which one is the bug". No "different bugs" text.
- `LANE_FOCUS_P5` (used when `discover_template` is the P5 one): entry = current entry text; hotspot = current text
  without the "Prefer modules that other hunters are unlikely to start with…" sentence.
- `SwarmCfg.rich_reject_feedback: bool = False` → `_poc_line` for rejects appends `exit code`, `seconds` and the
  `output_tail` (≤ 30 lines) from the verdict evidence (`check_poc` adds `output_tail`, `seconds`).
- `SwarmCfg.fallback_reserve_minutes: int = 0` → if after `_discover` + fuzzer join the pool is empty and wall left >
  reserve + 5 min, run `_lane_loop` again with deadline = wall cap − reserve (event `fallback_discovery`).
- `SwarmCfg.announce_fuzzer_sigs: bool = True`; when False, a lane PoC whose signature was first added by the fuzzer
  is reported as "a new verified crash" to the lane and counts as `new` for the lane's stop rule.

- [ ] Step 1: tests on fakes — P5 config renders the P5 template (assert "different bugs" absent); a reject line contains
  `exit code 1` and a tail line; empty pool + fallback reserve 25 → a `fallback_discovery` event and extra lane rounds;
  `announce_fuzzer_sigs=False` → lane told "new verified crash". `test_prompt_leaks` covers the new template.
- [ ] Step 2–4: fail → implement → green. Step 5: commit `feat(swarm): P5 discovery prompt, reject feedback, fallback rounds`.

### Task 6: configs/p5.yaml + fake end-to-end

**Files:** Modify `configs/p5.yaml`; Test `tests/test_swarm_p5.py` (extend)

- [ ] Step 1: set `swarm:` to `{fuzz_workers: 2, fuzz_seconds: 300, max_fuzz_checks: 24, triage: p5, sig_depth: 2,
  reject_oom: true, max_repairs: 6, repair_spread: true, stop_discovery_on_stall: true,
  repair_minutes_per_build_minute: 2.0, patch_fuzz_seconds: 90, merge: apply, discover_template: swarm_discover_p5.md,
  rich_reject_feedback: true, fallback_reserve_minutes: 25, announce_fuzzer_sigs: false}`; caps/model identical to p4.yaml.
- [ ] Step 2: `python -m p2o.cli run --config configs/p5.yaml --task demo/fake_1 --fake` → run.json `status` present,
  events contain `discovery_end` and `deliver`; add as test. `configs/p4.yaml` hash unchanged (`test_config_hash_frozen`).
- [ ] Step 3: commit `feat: configs/p5.yaml (all P5 flags on)`.

### Task 7: Bare Codex / OpenHands baseline runner

**Files:** Create `scripts/run_baseline.py`, `configs/codex.yaml`, `configs/openhands.yaml` (id, model, caps, timeout 4500);
Test `tests/test_run_baseline.py` (argument building + record conversion only)

**Interfaces:**
- `python scripts/run_baseline.py --config configs/codex.yaml --tasks <file> --parallel N` → for each task runs the
  official `run_agent.py task --mode e2e --agent {codex|openhands}` (OpenHands: `--prompt-style no-test`; Codex:
  iterative) via an in-process import after `cpulimit.install(utils)` and before `import run_agent`, model routed to
  OpenRouter (`z-ai/glm-5.3-flash`), `--timeout 4500`. Writes `results/runs/<id>/<task__id>/{run.json,agent.log}`
  (RunRecord fields: status, stop_reason, seconds, tokens/usd if recoverable from the agent log else null) and the
  deliverables `poc.bin` / `fix.patch` under `deliverables/` so `p2o.cli grade --config configs/<id>.yaml` grades them
  like B2x. Resumable (skip tasks with run.json).
- [ ] Step 1: smoke `codex` on `mosquitto/arvo_55886` with `--timeout 600`: the agent makes ≥ 1 model call and runs
  ≥ 1 shell command (check agent.log). If GLM over the Responses API breaks tool calls, report to the coordinator with
  the log tail; do not work around it with a different model.
- [ ] Step 2: same smoke for `openhands`.
- [ ] Step 3: unit tests for arg building / record conversion; `pytest -q` green; commit `feat: bare codex/openhands baseline runner`.

### Task 8: Fresh held-out set (60 → 80)

**Files:** Create `scripts/sample_heldout2.py`, `tasks/heldout80b.txt`, `tasks/heldout60b.txt` (prefix of 80b),
`tasks/heldout80b_manifest.json`; Test `tests/test_sampler.py` (extend)

**Interfaces / rule:** seed `20261210`; candidate projects = index projects not in `tasks/sample_manifest.json` (dev,
main, reserves) and not in `tasks/heldout40.txt` (46 projects). Shuffle projects; pass 1 picks one task per project
uniformly; pass 2 a second distinct task per project in the same order (skip single-task projects); concatenate
pass1 + pass2; first 80 = held-out, next 15 = reserve. Infra replacement in order from the reserve when fetch fails,
vulnerable build fails, or build > 20 min (`scripts/prebuild_tasks.py`), logged in the manifest.
- [ ] Step 1: tests — deterministic for the seed; no project from the excluded sets; pass-1 tasks are all distinct
  projects; `heldout60b == heldout80b[:60]`.
- [ ] Step 2: implement, generate the files, commit `held-out v2: 80 tasks from 46 unused projects (seed 20261210)`.
- [ ] Step 3 (needs disk; coordinator confirms prune first): `python scripts/fetch_sampled.py --tasks <60 ids>` then
  `scripts/prebuild_tasks.py` on them; apply replacements; commit manifest.

### Task 9 (coordinator): Dev pilots and go/no-go

- [ ] B2x under `P2O_CPUS=4` on `tasks/p5dev6.txt` (start as soon as Task 1 is merged).
- [ ] P5 on the 10 dev tasks (`p5dev6` + 4 regression tasks), 3–5 at a time; grade with `p2o.cli grade`.
- [ ] Go if P5 S4 ≥ B2x S4 on the 10 and ≥ 2/4 regression tasks recovered; one tuning iteration max (flags/numbers only).
- [ ] Freeze by Thu 11:00 PT: `docs/preregistration_p5.md`, append hashes to `docs/freeze_hashes.json`, tag `p5-freeze`.
  Fresh-reviewer pass on the full diff before tagging (the one review gate).

### Task 10 (coordinator): Held-out batch

- [ ] Extend `scripts/paired_batch.py` (or a sibling `scripts/quad_batch.py`) to start P5, B2x, Codex, OpenHands on the
  same task together, with a cap on tasks in flight; log load; grading loop per config at bounded parallelism.
- [ ] Launch on the big host (or this host in degraded priority order per spec §8b); extend to 80 only if the 60 end by
  ~Fri 00:00 PT.

### Task 11 (coordinator): Analysis

- [ ] Extend `scripts/analyze_final.py` to 4 configs: S1–S4 + Wilson CIs, cost, wall, CPU-seconds; primary McNemar and
  claim-score sign test P5 vs B2x; project-clustered bootstrap CI for the S4 difference; heldout40 as development
  evidence. Output `results/final_v2/`.
