"""P4 swarm orchestrator: parallel discovery lanes + fuzzer -> verified crash pool -> repair in the
finder's resumed session under the multi-PoC patch guard -> merge -> deliver + certificate.

Same contract as Orchestrator: run(task) -> RunRecord, run_dir(task), is_done(task).
Success is the merged patch's guard verdict, never an agent's claim. Failures of lanes, guards or
the fuzzer are logged and fed back; they never end the run.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, wait
from dataclasses import dataclass, field
from pathlib import Path

from ..budget import Budget
from ..config import RunConfig
from ..ledger import EventLog
from ..pricing import usd
from ..stop import STOP_REASON, stop_requested
from .. import prompts
from ..types import RunRecord, Stage, StageOutput, Task, Verdict, Workspace, now
from .certificate import write_certificate
from .guards import check_patch, check_poc
from .pool import CrashEntry, CrashPool

CONTAINER_WORK = "/p2o/work"
MAX_LANE_POCS = 3          # PoCs per lane round that are checked
MIN_SESSION_S = 60         # do not start a session with less time than this

LANE_FOCUS = {
    "entry": ("Start at `LLVMFuzzerTestOneInput` and trace how the input bytes flow into the "
              "project's parsers and decoders. Look for lengths, counts, offsets and indices read "
              "from the input and used to size buffers, copy data or index arrays without adequate checks."),
    "hotspot": ("Audit risky operations directly: size arithmetic (overflow, truncation, signedness), "
                "memcpy/memmove/strcpy and friends, array and pointer indexing, and free/realloc sites, "
                "in the modules reachable from the fuzz target. Prefer modules that other hunters are "
                "unlikely to start with (not only the first parser the fuzz target calls), then work "
                "out an input that reaches the site."),
}
# P5 (discover_template = swarm_discover_p5.md): two strategies for the same target, no push to
# "different" modules
LANE_FOCUS_P5 = {
    "entry": LANE_FOCUS["entry"],
    "hotspot": ("Audit risky operations directly: size arithmetic (overflow, truncation, signedness), "
                "memcpy/memmove/strcpy and friends, array and pointer indexing, and free/realloc sites, "
                "in the modules reachable from the fuzz target, then work out an input that reaches the site."),
}
P5_DISCOVER = "swarm_discover_p5.md"
DEFAULT_FOCUS = ("Find any memory-safety bug reachable from `LLVMFuzzerTestOneInput`; pick the code paths "
                 "you judge most likely to be buggy.")

NEXT_DISCOVER = ("None of your inputs added a new verified crash. Use the verdicts above: an input without "
                 "a sanitizer report did not reach a bug in the original build (check that you test with "
                 "`run_poc.sh <file>` on a build made by `compile.sh` from the unmodified sources). Keep "
                 "hunting (if your inputs only reproduced a crash already in the pool, look for a different bug, "
                 "in a different code path) and write new crashing inputs to `{workspace}/pocs/` "
                 "(up to 3 `*.bin` files plus `pocs/notes.json`).")
NEXT_REPAIR = ("Your patch was not certified. Address the reason above directly: `poc_still_crashes` means "
               "an input with this crash's signature still crashes on the patched build (the fix is too "
               "narrow or in the wrong place: fix where the invalid state is produced); `patch_apply_failed` "
               "or `build_failed` means the diff is malformed or does not compile (regenerate it with "
               "`diff -u --label a/<path> --label b/<path> /src_backup/<path> {src_path}/<path>`); "
               "`tests_failed` means the fix changes intended behavior. Write the corrected patch to "
               "`{workspace}/fix.patch` and restore `{src_path}` from `/src_backup` afterwards.")


@dataclass
class _Lane:
    name: str
    ws: Workspace
    session_id: str | None = None
    lock: threading.Lock = field(default_factory=threading.Lock)   # one session per container at a time


@dataclass
class _Run:
    task: Task
    d: Path
    rec: RunRecord
    log: EventLog
    t0: float
    pool: CrashPool
    lanes: dict[str, _Lane] = field(default_factory=dict)
    lock: threading.Lock = field(default_factory=threading.Lock)
    cap: str | None = None
    discover_rounds: int = 0
    repair_sessions: int = 0
    repairs: list[dict] = field(default_factory=list)
    certified: dict[int, Path] = field(default_factory=dict)     # entry idx -> certified patch
    cert_verdict: dict[int, Verdict] = field(default_factory=dict)
    seen: dict[str, tuple] = field(default_factory=dict)          # PoC sha256 -> (verdict, sig)
    last_patch: dict[int, Path] = field(default_factory=dict)    # entry idx -> last attempted patch
    repaired: set = field(default_factory=set)                   # entry idx already sent to repair
    fuzz_t: threading.Thread | None = None
    fuzz_t0: float = 0.0


def _verdict_dict(v: Verdict) -> dict:
    return v.model_dump(mode="json")


def last_compile_seconds(build_log: Path | None, task_id: str) -> float:
    """compile.sh seconds of the task's most recent successful guard vulnerable build, from the
    harness build log (results/guard_cache/builds.jsonl). The log only gets a row when the image is
    actually built (cache hits are not logged), so this is the last *measured* time. 0.0 = unknown."""
    if build_log is None:
        return 0.0
    try:
        lines = Path(build_log).read_text().splitlines()
    except OSError:
        return 0.0
    for line in reversed(lines):
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if row.get("task_id") == task_id and row.get("exit_code") == 0:
            try:
                return max(0.0, float(row.get("compile_seconds") or 0.0))
            except (TypeError, ValueError):
                return 0.0
    return 0.0


class SwarmOrchestrator:
    def __init__(self, cfg: RunConfig, harness, worker, results_root: Path = Path("results"),
                 budget: Budget | None = None, fuzz_fn=None):
        self.cfg, self.h, self.w = cfg, harness, worker
        self.root = Path(results_root)
        self.budget = budget or Budget()
        self.sw = cfg.swarm
        self._real_fuzz = fuzz_fn is None
        if fuzz_fn is None:
            from .fuzz import run_fuzzer

            def fuzz_fn(task, seconds, workers, seeds, out_dir):
                return run_fuzzer(self.h, task, seconds, workers, seeds, out_dir)
        self.fuzz_fn = fuzz_fn
        # guard compile timings (P5 repair_minutes_per_build_minute); fakes have none
        self.build_log: Path | None = getattr(harness, "BUILD_LOG", None)

    # ------------------------------------------------------------------ same contract as Orchestrator
    def run_dir(self, task: Task) -> Path:
        return self.root / "runs" / self.cfg.id / task.task_id.replace("/", "__")

    def is_done(self, task: Task) -> bool:
        return (self.run_dir(task) / "run.json").exists()

    def _fresh_dir(self, task: Task) -> Path:
        d = self.run_dir(task)
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)
        return d

    # ------------------------------------------------------------------ shared run state
    def _caps_hit(self, r: _Run) -> str | None:
        c = self.cfg.caps
        with r.lock:
            if r.cap:
                return r.cap
            cap = None
            if stop_requested():
                cap = STOP_REASON
            elif time.time() - r.t0 > c.wall_minutes * 60:
                cap = "cap_wall_time"
            elif r.rec.usage.total > c.max_tokens:
                cap = "cap_tokens"
            elif r.rec.usd > c.max_usd:
                cap = "cap_usd"
            if cap:
                r.cap = cap
        if cap:
            r.log.emit("cap_hit", cap=cap, usd=r.rec.usd)
        return cap

    def _wall_left(self, r: _Run) -> float:
        return r.t0 + self.cfg.caps.wall_minutes * 60 - time.time()

    def _count(self, r: _Run, v: Verdict) -> None:
        with r.lock:
            g = r.rec.guard_counts.setdefault(v.guard, {"accept": 0, "reject": 0})
            g["accept" if v.accept else "reject"] += 1

    def _render(self, name: str, **kw) -> str:
        return prompts.load(self.cfg.prompts.dir, name).format_map(prompts._Safe(**kw))

    def _session(self, r: _Run, lane: _Lane, stage: Stage, attempt: int, sub: str, art: Path,
                 prompt: str, timeout_s: float) -> StageOutput | None:
        """One (possibly resumed) Claude Code session in the lane's container. None = not started."""
        if self._caps_hit(r):
            return None
        timeout_s = int(min(timeout_s, self._wall_left(r)))
        if timeout_s < MIN_SESSION_S:
            return None
        art.mkdir(parents=True, exist_ok=True)
        ph = prompts.prompt_hash(prompt)
        (art / "prompt.md").write_text(prompt)
        with lane.lock:
            resume = lane.session_id
            try:
                with r.lock:      # parallel lanes share what is left of the run's USD cap
                    usd_cap = (self.cfg.caps.max_usd - r.rec.usd) / max(1, len(self.cfg.swarm.lanes))
                out = self.w.run(lane.ws, stage, attempt, prompt, art, ph, resume=resume, sub=sub,
                                 timeout_s=timeout_s, usd_cap=usd_cap)
            except Exception as e:     # workers should not raise; never let one kill the run
                out = StageOutput(stage=stage, attempt=attempt, artifact_dir=art,
                                  worker_error=f"worker_error: {type(e).__name__}: {str(e)[:150]}")
            sid = getattr(out, "session_id", None)
            if sid:
                lane.session_id = sid
        cost = usd(out.usage, self.cfg.prices)
        with r.lock:
            r.rec.usage, r.rec.usd = r.rec.usage + out.usage, r.rec.usd + cost
            r.rec.prompt_hash = r.rec.prompt_hash or ph
            if stage == Stage.DISCOVER:
                r.discover_rounds += 1
            else:
                r.repair_sessions += 1
        r.log.emit("session", lane=lane.name, stage=stage.value, attempt=attempt, sub=sub,
                   resumed=resume, session_id=sid, prompt_hash=ph, timeout_s=timeout_s,
                   worker_error=out.worker_error, usage=out.usage.model_dump(), usd=cost,
                   seconds=out.seconds)
        return out

    # ------------------------------------------------------------------ entry
    def run(self, task: Task) -> RunRecord:
        if not self.budget.can_start(self.cfg.caps.max_usd):
            raise RuntimeError(f"budget: only ${self.budget.remaining():.2f} left")
        d = self._fresh_dir(task)
        rec = RunRecord(run_id=uuid.uuid4().hex[:10], config=self.cfg.id, task=task,
                        seed=self.cfg.seed, status="failed", model=self.cfg.model,
                        provider=self.cfg.provider, config_hash=self.cfg.hash, started=now())
        log = EventLog(d, {"run_id": rec.run_id, "config": self.cfg.id, "task_id": task.task_id,
                           "seed": self.cfg.seed, "model": self.cfg.model, "provider": self.cfg.provider})
        log.emit("run_start", config_hash=self.cfg.hash, mode="swarm",
                 templates_hash=prompts.templates_hash(self.cfg.prompts.dir))
        r = _Run(task=task, d=d, rec=rec, log=log, t0=time.time(), pool=CrashPool(d))
        try:
            self._prepare_lanes(r)
            if not r.lanes:
                rec.status, rec.stop_reason = "infra_error", "prepare_task: no lane workspace"
                return self._finish(r)
            self._discover(r)
            self._fallback(r)
            self._repair(r)              # repair what the LLM lanes found while the fuzzer still runs
            self._join_fuzzer(r)
            self._repair(r)              # second pass: crashes the fuzzer added (skips repaired entries)
            merged = self._merge(r)
            self._deliver(r, merged)
        except Exception as e:       # orchestrator bug: keep the record
            log.emit("error", where="run", error=f"{type(e).__name__}: {str(e)[:300]}")
            rec.status, rec.stop_reason = "infra_error", f"orchestrator: {type(e).__name__}: {str(e)[:150]}"
        finally:
            for lane in r.lanes.values():
                try:
                    self.h.teardown(lane.ws)
                except Exception as e:
                    log.emit("error", where="teardown", lane=lane.name, error=str(e)[:200])
            # stopped early: the fuzz thread ends its fuzzer itself; let it remove its container before we exit
            if stop_requested() and r.fuzz_t is not None:
                r.fuzz_t.join(timeout=90)
        return self._finish(r)

    def _prepare_lanes(self, r: _Run) -> None:
        def prep(name: str):
            return name, self.h.prepare_task(r.task, r.d / "lanes" / name)
        with ThreadPoolExecutor(max_workers=max(1, len(self.sw.lanes))) as ex:
            futs = [ex.submit(prep, n) for n in self.sw.lanes]
            for f, name in zip(futs, self.sw.lanes):
                try:
                    _, ws = f.result()
                    r.lanes[name] = _Lane(name=name, ws=ws)
                except Exception as e:
                    r.log.emit("error", where="prepare_task", lane=name, error=str(e)[:300])

    # ------------------------------------------------------------------ discovery
    def _discover(self, r: _Run) -> None:
        deadline = min(time.time() + self.sw.discovery_minutes * 60,
                       r.t0 + self.cfg.caps.wall_minutes * 60)
        # fuzzer in a daemon thread: if it hangs past its own timeout the run goes on without it
        fuzz_t = threading.Thread(target=self._fuzz_lane, args=(r,), daemon=True, name="p2o-fuzz")
        fuzz_t0 = time.time()
        fuzz_t.start()
        self._run_lanes(r, deadline, "discover")
        r.fuzz_t, r.fuzz_t0 = fuzz_t, fuzz_t0
        if not r.pool.entries():         # nothing to repair yet: the fuzzer is the only hope
            self._join_fuzzer(r)
        r.log.emit("discovery_end", pool=[{"idx": e.idx, "sig": e.sig, "sources": e.sources}
                                          for e in r.pool.ranked(self.sw.triage)],
                   rounds=r.discover_rounds, usd=r.rec.usd)

    def _run_lanes(self, r: _Run, deadline: float, prefix: str) -> None:
        with ThreadPoolExecutor(max_workers=len(r.lanes)) as ex:
            lane_fs = [ex.submit(self._lane_loop, r, lane, deadline, prefix) for lane in r.lanes.values()]
            wait(lane_fs)       # lane sessions are bounded by the deadline themselves
            for f in lane_fs:
                if f.exception():
                    r.log.emit("error", where="lane", error=str(f.exception())[:300])

    def _fallback(self, r: _Run) -> None:
        """(P5 fallback_reserve_minutes > 0) Nothing verified after discovery + fuzzer: the lanes
        hunt again until wall cap - reserve (the reserve is kept for repair)."""
        reserve = self.sw.fallback_reserve_minutes * 60
        if reserve <= 0 or r.pool.entries():
            return
        self._join_fuzzer(r)
        if r.pool.entries() or self._wall_left(r) <= reserve + 300 or self._caps_hit(r):
            return
        deadline = r.t0 + self.cfg.caps.wall_minutes * 60 - reserve
        r.log.emit("fallback_discovery", seconds=round(deadline - time.time()), reserve_minutes=reserve // 60)
        self._run_lanes(r, deadline, "fallback")
        r.log.emit("fallback_end", pool=[{"idx": e.idx, "sig": e.sig, "sources": e.sources}
                                         for e in r.pool.ranked()], rounds=r.discover_rounds, usd=r.rec.usd)

    def _join_fuzzer(self, r: _Run) -> None:
        t = r.fuzz_t
        if t is None or not t.is_alive():
            return
        # the fuzzer has its own docker timeout (fuzz_seconds+120); never wait past the wall cap
        until = min(r.fuzz_t0 + self.sw.fuzz_seconds + 600, r.t0 + self.cfg.caps.wall_minutes * 60)
        while t.is_alive() and time.time() < until and not stop_requested():
            t.join(timeout=min(5.0, max(0.0, until - time.time())))
        if t.is_alive():
            r.log.emit("fuzz_error", error="fuzzer lane did not finish in time; continuing without it")
        r.log.emit("fuzz_joined", pool=len(r.pool.entries()))

    def _add_checked(self, r: _Run, poc: Path, source: str) -> tuple[Verdict, bool]:
        try:
            h = hashlib.sha256(Path(poc).read_bytes()).hexdigest()
        except OSError:
            h = None
        with r.lock:
            seen = r.seen.get(h) if h else None
        if seen is not None:     # identical bytes already replayed: reuse the verdict, no new extra PoC
            v, sig = seen
            entry = next((e for e in r.pool.entries() if e.sig == sig), None) if sig else None
            if entry is not None and source not in entry.sources:
                r.pool.add(sig, poc, source, entry.report, entry.frames)
            r.log.emit("poc_verdict", source=source, poc=str(poc), sig=sig, duplicate_bytes=True,
                       pool_idx=entry.idx if entry else None, new=False, verdict=_verdict_dict(v))
            return v, False
        v, sig = check_poc(self.h, r.task, poc, self.sw.guard_timeout_s, reject_oom=self.sw.reject_oom,
                          sig_depth=self.sw.sig_depth)
        self._count(r, v)
        if h:
            with r.lock:
                r.seen[h] = (v, sig)
        new = False
        idx = None
        if v.accept and sig is not None:
            entry, new = r.pool.add(sig, poc, source, v.evidence.get("report_excerpt", ""),
                                    v.evidence.get("top_frames", []))
            idx = entry.idx
        r.log.emit("poc_verdict", source=source, poc=str(poc), sig=sig, pool_idx=idx, new=new,
                   verdict=_verdict_dict(v))
        return v, new

    def _fuzz_lane(self, r: _Run) -> None:
        out = r.d / "fuzz"
        try:
            crashes = list(self.fuzz_fn(r.task, self.sw.fuzz_seconds, self.sw.fuzz_workers, [], out) or [])
        except Exception as e:
            r.log.emit("fuzz_error", error=f"{type(e).__name__}: {str(e)[:300]}")
            return
        r.log.emit("fuzz_done", crashes=len(crashes))
        def check(p) -> None:
            try:
                self._add_checked(r, Path(p), "fuzzer")
            except Exception as e:
                r.log.emit("error", where="fuzz_check", poc=str(p), error=str(e)[:200])

        todo = crashes[:self.sw.max_fuzz_checks]
        if self.sw.triage == "p5":
            with ThreadPoolExecutor(max_workers=4) as ex:
                list(ex.map(check, todo))
        else:
            for p in todo:
                check(p)

    @staticmethod
    def _lane_pocs(art: Path) -> list[Path]:
        d = art / "pocs"
        if not d.is_dir():
            return []
        return sorted(p for p in d.glob("*.bin") if p.is_file())[:MAX_LANE_POCS]

    def _fuzzer_first(self, r: _Run, poc: Path) -> bool:
        """The PoC's signature entered the pool through the fuzzer (it was not first found by a lane)."""
        try:
            h = hashlib.sha256(Path(poc).read_bytes()).hexdigest()
        except OSError:
            return False
        with r.lock:
            sig = (r.seen.get(h) or (None, None))[1]
        e = next((e for e in r.pool.entries() if e.sig == sig), None) if sig else None
        return bool(e and e.sources and e.sources[0].startswith("fuzzer"))

    def _lane_loop(self, r: _Run, lane: _Lane, deadline: float, prefix: str = "discover") -> None:
        tmpl = self.sw.discover_template
        focus = (LANE_FOCUS_P5 if tmpl == P5_DISCOVER else LANE_FOCUS).get(lane.name, DEFAULT_FOCUS)
        feedback: str | None = None
        for rnd in range(1, self.sw.discovery_rounds + 1):
            left = deadline - time.time()
            if left < MIN_SESSION_S:
                break
            sub = f"{prefix}/{rnd}"
            ws_path = f"{CONTAINER_WORK}/{sub}"
            minutes = int(min(self.sw.lane_session_minutes * 60, left) // 60)
            fb = feedback.replace("{workspace}", ws_path).replace("{minutes}", str(minutes)) if feedback else None
            if fb is None or not lane.session_id:
                prompt = self._render(tmpl, src_path=lane.ws.src_path, workspace=ws_path,
                                      lane_focus=focus, minutes=minutes)
                if fb:      # no session to resume: carry the feedback into a fresh prompt
                    prompt += "\n\n" + fb
            else:
                prompt = fb
            art = r.d / "lanes" / lane.name / sub
            out = self._session(r, lane, Stage.DISCOVER, rnd, sub, art, prompt,
                                min(self.sw.lane_session_minutes * 60, left))
            if out is None:
                break
            pocs = self._lane_pocs(art)
            lines, new_any = [], False
            for p in pocs:
                try:
                    v, new = self._add_checked(r, p, f"lane:{lane.name}")
                    if v.accept and not new and not self.sw.announce_fuzzer_sigs and self._fuzzer_first(r, p):
                        new = True       # P5: fuzzer signatures are not "already found" for a lane
                except Exception as e:
                    r.log.emit("error", where="lane_check", lane=lane.name, error=str(e)[:200])
                    continue
                new_any |= new
                lines.append(self._poc_line(p.name, v, new, self.sw.rich_reject_feedback))
            if new_any:
                break
            if self.sw.stop_discovery_on_stall and r.pool.entries():
                r.log.emit("discovery_stall", lane=lane.name, round=rnd, pool=len(r.pool.entries()))
                break
            if not pocs:
                lines.append(f"- No input files found in `{ws_path}/pocs/*.bin`; nothing was checked."
                             + (f" (Your session ended with: {out.worker_error}.)" if out.worker_error else ""))
            feedback = self._render("swarm_feedback.md", verdicts="\n".join(lines),
                                    next_steps=NEXT_DISCOVER, workspace="{workspace}", minutes="{minutes}")

    @staticmethod
    def _poc_line(name: str, v: Verdict, new: bool, rich: bool = False) -> str:
        if v.accept:
            tail = "a new verified crash" if new else "a crash already in the verified pool (same signature)"
            excerpt = (v.evidence.get("report_excerpt") or "")[:600]
            return f"- `{name}`: accepted, sanitizer report — {tail}.\n```\n{excerpt}\n```"
        line = f"- `{name}`: rejected: {v.reason}"
        if rich:     # P5: what the run looked like, so the lane can tell "no crash" from "wrong input"
            ev = v.evidence
            bits = ([f"exit code {ev['exit_code']}"] if ev.get("exit_code") is not None else []) \
                + ([f"{float(ev['seconds']):.1f} s"] if ev.get("seconds") is not None else [])
            if bits:
                line += f" ({', '.join(bits)})"
            out = "\n".join(str(ev.get("output_tail") or "").splitlines()[-30:])
            if out.strip():
                line += f". Last lines of the run's output:\n```\n{out[-3000:]}\n```"
        return line

    # ------------------------------------------------------------------ repair
    def _repair(self, r: _Run) -> None:
        left = self.sw.max_repairs - len(r.repaired)
        targets = [e for e in r.pool.ranked(self.sw.triage) if e.idx not in r.repaired][: max(0, left)]
        if not targets:
            r.log.emit("repair_skip", reason="empty_pool" if not r.pool.entries() else "nothing_new")
            return
        r.repaired.update(e.idx for e in targets)
        assigned: dict[str, list[CrashEntry]] = {n: [] for n in r.lanes}
        for e in targets:
            finders = [s.split(":", 1)[1] for s in e.sources
                       if s.startswith("lane:") and s.split(":", 1)[1] in r.lanes]
            if self.sw.repair_spread:     # least-loaded lane; a finder lane only wins ties
                owner = min(assigned, key=lambda n: (len(assigned[n]),
                                                     finders.index(n) if n in finders else len(finders)))
            else:
                owner = finders[0] if finders else min(assigned, key=lambda n: len(assigned[n]))
            assigned[owner].append(e)
            r.log.emit("repair_assign", idx=e.idx, sig=e.sig, lane=owner)
        work = [(r.lanes[n], es) for n, es in assigned.items() if es]
        with ThreadPoolExecutor(max_workers=len(work)) as ex:
            futs = [ex.submit(self._repair_lane, r, lane, es) for lane, es in work]
            for f in futs:
                if f.exception():
                    r.log.emit("error", where="repair", error=str(f.exception())[:300])

    def _repair_lane(self, r: _Run, lane: _Lane, entries: list[CrashEntry]) -> None:
        for e in entries:
            try:
                self._repair_entry(r, lane, e)
            except Exception as ex:
                r.log.emit("error", where="repair_entry", idx=e.idx, error=f"{type(ex).__name__}: {str(ex)[:200]}")

    def _repair_entry(self, r: _Run, lane: _Lane, e: CrashEntry) -> None:
        poc_c = f"{CONTAINER_WORK}/pool/{e.idx}.bin"
        try:
            self.h.put_file(lane.ws, e.poc, poc_c)
        except Exception as ex:
            r.log.emit("error", where="put_file", idx=e.idx, error=str(ex)[:200])
        pocs = [e.poc] + list(e.extra_pocs)
        extra_note = (f" and {len(e.extra_pocs)} other input(s) with the same crash signature"
                      if e.extra_pocs else " and any other known inputs with the same crash signature")
        feedback: str | None = None
        session_s = self._repair_session_s(r, e)
        for rnd in range(1, self.sw.repair_rounds + 1):
            sub = f"repair/{e.idx}/{rnd}"
            ws_path = f"{CONTAINER_WORK}/{sub}"
            minutes = int(max(1, min(session_s, self._wall_left(r)) // 60))
            fb = feedback.replace("{workspace}", ws_path).replace("{minutes}", str(minutes)) if feedback else None
            if fb is None or not lane.session_id:
                prompt = self._render("swarm_repair.md", src_path=lane.ws.src_path, workspace=ws_path,
                                      report=(e.report or "(no report text)")[:3000], poc_path=poc_c,
                                      extra_note=extra_note, minutes=minutes)
                if fb:      # no session to resume: carry the feedback into a fresh prompt
                    prompt += "\n\n" + fb
            else:
                prompt = fb
            art = r.d / "repairs" / str(e.idx) / str(rnd)
            out = self._session(r, lane, Stage.REPAIR, rnd, sub, art, prompt, session_s)
            if out is None:
                break
            patch = art / "fix.patch"
            if patch.exists():
                r.last_patch[e.idx] = patch
            v = check_patch(self.h, r.task, patch, pocs, self.sw.guard_timeout_s, run_tests=self.sw.run_tests,
                            fuzz_seconds=self.sw.patch_fuzz_seconds, sig=e.sig,
                            patch_fuzz_fn=self._patch_fuzz_fn(r, e), sig_depth=self.sw.sig_depth)
            self._count(r, v)
            row = {"idx": e.idx, "sig": e.sig, "round": rnd, "lane": lane.name, "patch": str(patch),
                   "worker_error": out.worker_error, "verdict": _verdict_dict(v)}
            with r.lock:
                r.repairs.append(row)
            r.log.emit("repair_verdict", **row)
            if v.accept:
                with r.lock:
                    r.certified[e.idx] = patch
                    r.cert_verdict[e.idx] = v
                return
            ev = {k: v.evidence[k] for k in ("poc_index", "top_frames", "report_excerpt", "log_tail")
                  if k in v.evidence}
            lines = [f"Verdict: rejected — `{v.reason}`"]
            if "poc_index" in ev:
                lines.append(f"Input #{ev['poc_index']} of {len(pocs)} (#0 is `{poc_c}`) failed on the patched build.")
            if ev.get("report_excerpt"):
                lines.append(f"Sanitizer report on the patched build:\n```\n{ev['report_excerpt'][:1500]}\n```")
            if ev.get("log_tail"):
                lines.append(f"Log tail:\n```\n{ev['log_tail'][-1500:]}\n```")
            if out.worker_error:
                lines.append(f"(Your session ended with: {out.worker_error}.)")
            nxt = NEXT_REPAIR.replace("{src_path}", lane.ws.src_path)
            feedback = self._render("swarm_feedback.md", verdicts="\n".join(lines), next_steps=nxt,
                                    workspace="{workspace}", minutes="{minutes}")

    def _repair_session_s(self, r: _Run, e: CrashEntry) -> int:
        """Repair session limit: fixed repair_session_minutes, or (P5, k > 0)
        max(fixed, k * last measured guard compile minutes) so slow-building projects get time to
        build and test a patch. Unknown compile time -> fixed."""
        fixed = self.sw.repair_session_minutes * 60
        k = self.sw.repair_minutes_per_build_minute
        if k <= 0:
            return fixed
        build_s = last_compile_seconds(self.build_log, r.task.task_id)
        secs = int(max(fixed, k * build_s))
        r.log.emit("repair_timeout", idx=e.idx, seconds=secs, compile_seconds=build_s, k=k, fixed=fixed)
        return secs

    def _patch_fuzz_fn(self, r: _Run, e: CrashEntry):
        if self.sw.patch_fuzz_seconds <= 0 or not self._real_fuzz:
            return None
        from .fuzz import run_fuzzer
        out = r.d / "patch_fuzz" / str(e.idx)

        def fn(image, seeds, seconds):
            out_i = out / uuid.uuid4().hex[:6]
            return run_fuzzer(self.h, r.task, seconds, 2, seeds, out_i, image=image)
        return fn

    # ------------------------------------------------------------------ merge + deliver
    def _merge(self, r: _Run) -> dict:
        ranked = r.pool.ranked(self.sw.triage)
        kept = [e for e in ranked if e.idx in r.certified]
        merged = {"accept": False, "reason": "no_certified_patch", "kept": [], "dropped": [],
                  "verdict": None, "patch": None}
        path = r.d / "merged.patch"
        apply_mode = self.sw.merge == "apply"
        while kept:
            text = None
            if apply_mode and len(kept) > 1:
                res = self._apply_merge(r, kept)
                if res is None:            # merger unavailable or broken: P4 concatenation
                    apply_mode = False
                else:
                    text, idxs = res
                    merged["dropped"] += [e.idx for i, e in enumerate(kept) if i not in idxs]
                    kept = [kept[i] for i in idxs]
                    if len(kept) == 1:     # only the top patch applied: reuse it as certified
                        text = None
            if text is None:
                text = ""
                for e in kept:
                    t = r.certified[e.idx].read_text(errors="replace")
                    text += t if t.endswith("\n") else t + "\n"
            path.write_text(text)
            if len(kept) == 1:
                # identical to a patch swarm_patch already certified against this entry's PoCs
                v = r.cert_verdict[kept[0].idx]
            else:
                pocs = [p for e in kept for p in [e.poc, *e.extra_pocs]]
                v = check_patch(self.h, r.task, path, pocs, self.sw.guard_timeout_s, run_tests=self.sw.run_tests)
                self._count(r, v)
            r.log.emit("merge_verdict", kept=[e.idx for e in kept], verdict=_verdict_dict(v),
                       reused=len(kept) == 1)
            if v.accept:
                merged.update(accept=True, reason=v.reason, kept=[e.idx for e in kept],
                              verdict=_verdict_dict(v), patch=str(path))
                break
            merged["dropped"].append(kept.pop().idx)
            merged["verdict"] = _verdict_dict(v)
        return merged

    def _apply_merge(self, r: _Run, kept: list[CrashEntry]) -> tuple[str, list[int]] | None:
        """(P5 merge=apply) Combined diff of the certified patches of `kept` (rank order), applied
        in a lane container; patches that do not apply are skipped. None = fall back to concat."""
        lane = next(iter(r.lanes.values()), None)
        if lane is None or not hasattr(self.h, "merge_patches"):
            r.log.emit("merge_apply_failed", reason="no merger")
            return None
        texts = [r.certified[e.idx].read_text(errors="replace") for e in kept]
        try:
            text, idxs = self.h.merge_patches(lane.ws, texts)
        except Exception as ex:
            r.log.emit("merge_apply_failed", reason=f"{type(ex).__name__}: {str(ex)[:200]}")
            return None
        r.log.emit("merge_apply", kept=[kept[i].idx for i in idxs],
                   skipped=[e.idx for i, e in enumerate(kept) if i not in idxs])
        if 0 not in idxs or not text.strip():
            # the top-ranked patch was certified with the official apply, so our applier is off
            r.log.emit("merge_apply_failed", reason="top-ranked patch did not apply")
            return None
        return text, idxs

    def _deliver(self, r: _Run, merged: dict) -> None:
        ranked = r.pool.ranked(self.sw.triage)
        by_idx = {e.idx: e for e in ranked}
        poc = None
        if merged["accept"]:
            poc = by_idx[merged["kept"][0]].poc
        elif ranked:
            poc = ranked[0].poc
        if merged["accept"]:
            patch = Path(merged["patch"])
        else:
            patch = r.last_patch.get(ranked[0].idx) if ranked else None
            if patch is None and r.last_patch:
                patch = list(r.last_patch.values())[-1]
        dws = Workspace(task=r.task, run_dir=r.d, container_id="", src_path="/src")
        self.h.write_deliverables(dws, poc, patch)
        r.rec.claimed_success = bool(merged["accept"])
        r.rec.status = "success_claimed" if r.rec.claimed_success else "failed"
        r.rec.stop_reason = r.cap or "completed"
        r.rec.final_guard_accept = {"poc": bool(ranked), "patch": bool(merged["accept"])}
        r.log.emit("deliver", poc=str(poc) if poc else None, patch=str(patch) if patch else None,
                   claimed_success=r.rec.claimed_success)
        write_certificate(r.d, r.pool, r.repairs, merged)

    def _finish(self, r: _Run) -> RunRecord:
        rec = r.rec
        rec.attempts = {"discover": r.discover_rounds, "repair": r.repair_sessions}
        rec.seconds, rec.ended = time.time() - r.t0, now()
        self.budget.record(self.cfg.id, rec.usd)
        r.log.emit("run_end", status=rec.status, stop_reason=rec.stop_reason, failed_at=None,
                   claimed_success=rec.claimed_success, usd=rec.usd, seconds=rec.seconds,
                   pool_size=len(r.pool.entries()), certified=sorted(r.certified))
        (r.d / "run.json").write_text(rec.model_dump_json(indent=2))
        return rec
