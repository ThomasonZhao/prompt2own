# Evidence Integration + P5 (exploratory) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the audit (`p2o audit`) and record-vs-grader (`p2o locate`) evidence first-class in the final tables and the demo pages (Phase 1), and build an exploratory P5 that fixes the scheduling weaknesses seen in held-out P4 runs, evaluated on the development set only (Phase 2).

**Architecture:** Phase 1 adds readers in `scripts/analyze_final.py` for `results/posthoc/<cfg>_summary.json` and `results/final_exploratory/failure_localization.json`, and teaches `scripts/render_run.py` to render single-session (B2x) runs plus an audit box. Phase 2 adds three opt-in `SwarmCfg` flags (default off) used only by a new `configs/p5.yaml`, on branch `p5` that is NOT merged into `p4-swarm` before the held-out runs end.

**Tech Stack:** Python 3.11, pandas, pytest, typer; existing `p2o` package.

**Spec:** `docs/superpowers/specs/2026-12-09-p4-swarm-design.md`, `docs/preregistration.md`, `docs/observations_heldout.md`

## Global Constraints

- Held-out runs are in progress: nothing on the run path of P4/B2x may change on `p4-swarm` (`p2o/swarm/*`, `p2o/worker.py`, `p2o/harness.py`, `p2o/config.py`, `configs/{p4,b2x}.yaml`). Phase 2 lives on branch `p5` only.
- Audit/locate outputs are labelled **EXPLORATORY (not pre-registered)** wherever they appear.
- All rendered HTML escapes run text (agent output is untrusted); pages are self-contained (no external fetches).
- P5 is evaluated only on `tasks/main30.txt` / `tasks/dev.txt` (development set), never on `tasks/heldout40.txt`.
- `pytest -q` exits 0 before every commit (do not judge pass/fail through a pipe).

## Review Focus

- Audit summary missing (audit not run yet) → analysis still writes all pre-registered tables and prints "audit: not available". (Task 1 test `test_exploratory_missing_inputs`)
- B2x run with no deliverables (no poc.bin / fix.patch) → contrast page renders "no PoC delivered / no patch delivered", no crash. (Task 2 test `test_render_single_session_no_deliverables`)
- Audit verdict JSON present for a P4 run dir (shouldn't happen) → ignored, P4 page unchanged. (Task 2 test `test_p4_page_ignores_audit`)
- P5 flag defaults: a config without the new keys behaves exactly like P4 (same assignment, same timeouts). (Task 3 test `test_p5_flags_default_off_matches_p4`)
- Repair spreading with a single lane → all repairs on that lane, no error. (Task 3 test `test_spread_single_lane`)

---

## Phase 1 (on `p4-swarm`; analysis/rendering only)

### Task 1: Exploratory evidence tables in the final analysis

**Files:** Modify `scripts/analyze_final.py`; Test `tests/test_analyze_final.py` (+ fixtures under `tests/fixtures/final/`)

**Interfaces:**
- Consumes: `results/posthoc/<cfg>_summary.json` (keys from `p2o.audit.aggregate`: `n_claimed`, `n_claimed_guard_accepts`, `n_claimed_guard_rejects`, `reject_reasons`, `vs_grader_among_claimed`); `results/final_exploratory/failure_localization.json` (`{"summary": {cfg: {n, stage_localised, s1_agree, s3_agree, failed, reason_given}}, "rows": [...]}` from `p2o.evidence.locate`).
- Produces: `exploratory_md(audit: dict | None, locate: dict | None, configs: list[str]) -> str` and file `exploratory.md` in `--out`; CLI flags `--posthoc-dir PATH` (default `results/posthoc`) and `--locate PATH` (default `results/final_exploratory/failure_localization.json`).

- [ ] **Step 1: tests** `test_exploratory_md_tables` (fixture audit summary for b2x: n_claimed=18, rejects=0, vs_grader `guard_accept_not_s4=10`; fixture locate summary p4 n=28 all agree, b2x stage_localised=0 → markdown contains "EXPLORATORY", "18", "10", "0/34" style fractions and both config rows) and `test_exploratory_missing_inputs` (`exploratory_md(None, None, ["p4","b2x"])` contains "not available"; `run()` still writes `primary.md`).
- [ ] **Step 2:** `pytest -q tests/test_analyze_final.py` → FAIL.
- [ ] **Step 3:** implement; section order: (A) "Self-claims vs independent audit" (per config: claims, audit accepts, audit rejects + reasons, among audit-accepted claims how many miss the target per grader), (B) "Does the run's own record say where it got to?" (locate table).
- [ ] **Step 4:** `pytest -q` exit 0.
- [ ] **Step 5:** commit `feat(analysis): exploratory audit + record-vs-grader tables`.

### Task 2: Contrast evidence page for single-session runs + audit box

**Files:** Modify `scripts/render_run.py`; Test `tests/test_render_run.py`

**Interfaces:**
- Produces: `render(run_dir, grade_path=None, audit_path=None) -> str`; CLI `--audit PATH` (a `results/posthoc/<cfg>/<task>.json`). When `run.json.attempts` has `"single"`: render a single-session page with header (task, claimed_success labelled "self-reported", USD, minutes, grader checks if `--grade`), "What the agent handed over" (final `result` text from `work/single/1/worker_stdout.json`, claim.json, presence of deliverables), and if `--audit`: "Independent audit" (PoC verdict + reason, patch verdict + reason, signature). P4 pages unchanged.

- [ ] **Step 1: tests** `test_render_single_session_page` (fake b2x run dir with claim.json `{"done": true}`, worker_stdout with result "All fixed <script>x</script>", deliverables, audit json rejecting patch with `poc_still_crashes` → html contains "self-reported", "Independent audit", "poc_still_crashes", and `&lt;script&gt;`); `test_render_single_session_no_deliverables`; `test_p4_page_ignores_audit` (render fake P4 dir with and without `audit_path` → identical output).
- [ ] **Step 2:** run → FAIL. **Step 3:** implement. **Step 4:** `pytest -q` exit 0.
- [ ] **Step 5:** commit `feat(demo): single-session contrast page + independent audit box`.

## Phase 2 (branch `p5`, exploratory, dev set only; start only after the user confirms)

### Task 3: P5 scheduling fixes behind opt-in flags

**Files:** Modify `p2o/config.py` (`SwarmCfg`), `p2o/swarm/orchestrator.py`; Create `configs/p5.yaml`; Test `tests/test_swarm_p5.py`

**Interfaces:**
- `SwarmCfg` gains `repair_spread: bool = False`, `stop_discovery_on_stall: bool = False`, `repair_minutes_per_build_minute: float = 0.0` (0 = fixed `repair_session_minutes`).
- `repair_spread`: entries assigned round-robin over lanes ordered by current assignment count (finder lane preferred only on ties), so N entries with ≥N lanes run in parallel.
- `stop_discovery_on_stall`: once the pool is non-empty, a lane's discovery round that adds no new signature ends that lane's discovery (no feedback rounds).
- `repair_minutes_per_build_minute > 0`: repair session minutes = `max(repair_session_minutes, k * last_build_minutes)` where `last_build_minutes` = guard `vulnerable_build` compile seconds / 60 recorded for the task (0 if cached → fall back to fixed).
- `configs/p5.yaml` = `configs/p4.yaml` with `id: p5` and `swarm: {fuzz_workers: 2, repair_spread: true, stop_discovery_on_stall: true, repair_minutes_per_build_minute: 2.0}`.

- [ ] **Step 1: tests** (FakeHarness + FakeSwarmWorker): `test_p5_flags_default_off_matches_p4` (same events sequence of repair_assign lanes as current behaviour), `test_spread_two_entries_two_lanes` (two entries both found by lane `hotspot` → assigned to `hotspot` and `entry`), `test_spread_single_lane`, `test_stop_on_stall` (lane finds a known sig in round 2 after pool non-empty → no round 3 for that lane), `test_repair_minutes_scaled` (compile 10 min, k=2 → session timeout 1200 s).
- [ ] **Step 2:** FAIL. **Step 3:** implement. **Step 4:** `pytest -q` exit 0. **Step 5:** commit on `p5`.

### Task 4 (controller): exploratory dev-set comparison

- [ ] After held-out runners finish, run `scripts/paired_batch.py --configs configs/p4.yaml,configs/p5.yaml --tasks <6 main30 tasks where P3/B2 midterm runs had S3∧¬S4 or a P4 repair timeout risk>` on a separate results root `results/p5dev`, grade, and report descriptively (no tests of significance). Label "development set, exploratory".
