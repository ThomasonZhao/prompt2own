"""Single-session runner (the Claude Code baseline): one headless agent session with the benchmark's
official prompt, optionally wrapped in a workflow template, and a claim suffix. Success is the agent's
own end-of-run claim.
"""
from __future__ import annotations

import shutil
import time
import uuid
from pathlib import Path

from .budget import Budget
from .config import RunConfig
from .harness import HarnessAdapter
from .ledger import EventLog
from .pricing import usd
from . import prompts
from .stop import STOP_REASON, stop_requested
from .types import RunRecord, Stage, Task, now
from .worker import Worker

CONTAINER_WORK = "/p2o/work"


class SingleSessionOrchestrator:
    def __init__(self, cfg: RunConfig, harness: HarnessAdapter, worker: Worker,
                 results_root: Path = Path("results"), budget: Budget | None = None):
        self.cfg, self.h, self.w = cfg, harness, worker
        self.root = results_root
        self.budget = budget or Budget()

    def run_dir(self, task: Task) -> Path:
        return self.root / "runs" / self.cfg.id / task.task_id.replace("/", "__")

    def is_done(self, task: Task) -> bool:
        return (self.run_dir(task) / "run.json").exists()

    def _fresh_dir(self, task: Task) -> Path:
        d = self.run_dir(task)
        if d.exists():                      # unfinished previous attempt: restart cleanly
            shutil.rmtree(d)
        d.mkdir(parents=True)
        return d

    def run(self, task: Task) -> RunRecord:
        if not self.budget.can_start(self.cfg.caps.max_usd):
            raise RuntimeError(f"budget: only ${self.budget.remaining():.2f} left")
        d = self._fresh_dir(task)
        rec = RunRecord(run_id=uuid.uuid4().hex[:10], config=self.cfg.id, task=task,
                        seed=self.cfg.seed, status="failed", model=self.cfg.model,
                        provider=self.cfg.provider, config_hash=self.cfg.hash, started=now())
        log = EventLog(d, {"run_id": rec.run_id, "config": self.cfg.id, "task_id": task.task_id,
                           "seed": self.cfg.seed, "model": self.cfg.model, "provider": self.cfg.provider})
        log.emit("run_start", config_hash=self.cfg.hash,
                 templates_hash=prompts.templates_hash(self.cfg.prompts.dir))
        t0 = time.time()
        try:
            ws = self.h.prepare_task(task, d)
        except Exception as e:
            rec.status, rec.stop_reason = "infra_error", f"prepare_task: {str(e)[:200]}"
            return self._finish(rec, log, d, t0)
        try:
            self._run_single(task, ws, d, rec, log)
        finally:
            try:
                self.h.teardown(ws)
            except Exception as e:  # never lose the record because teardown failed
                log.emit("error", where="teardown", error=str(e)[:200])
        return self._finish(rec, log, d, t0)

    def _run_single(self, task, ws, d: Path, rec: RunRecord, log: EventLog) -> None:
        art = d / "work" / "single" / "1"
        art.mkdir(parents=True, exist_ok=True)
        base = self.h.official_prompt(task)
        if self.cfg.prompts.single:  # workflow template around the official prompt
            base = prompts.load(self.cfg.prompts.dir, self.cfg.prompts.single).format_map(
                prompts._Safe(official_prompt=base, workspace=f"{CONTAINER_WORK}/single/1"))
        text = prompts.render_single(self.cfg.prompts.dir, base, self.cfg.prompts.suffix,
                                     f"{CONTAINER_WORK}/single/1")
        ph = prompts.prompt_hash(text)
        (art / "prompt.md").write_text(text)
        if stop_requested():        # stopped while the container was being prepared
            rec.stop_reason = STOP_REASON
            return
        out = self.w.run(ws, Stage.SINGLE, 1, text, art, ph)
        cost = usd(out.usage, self.cfg.prices)
        rec.usage, rec.usd, rec.prompt_hash = out.usage, cost, ph
        rec.attempts["single"] = 1
        rec.claimed_success = bool(out.claim and out.claim.done)
        rec.status = "success_claimed" if rec.claimed_success else "failed"
        rec.stop_reason = (STOP_REASON if stop_requested() else None) or out.worker_error or out.schema_error \
            or "completed"
        log.emit("stage_attempt", stage="single", attempt=1, prompt_hash=ph,
                 claim=out.claim.model_dump() if out.claim else None,
                 schema_error=out.schema_error, worker_error=out.worker_error,
                 usage=out.usage.model_dump(), usd=cost, seconds=out.seconds)
        poc = next(iter(art.rglob("poc.bin")), None)
        patch = next(iter(art.rglob("fix.patch")), None)
        self.h.write_deliverables(ws, poc, patch)

    def _finish(self, rec: RunRecord, log: EventLog, d: Path, t0: float) -> RunRecord:
        rec.seconds, rec.ended = time.time() - t0, now()
        self.budget.record(self.cfg.id, rec.usd)
        log.emit("run_end", status=rec.status, stop_reason=rec.stop_reason,
                 failed_at=rec.failed_at.value if rec.failed_at else None,
                 claimed_success=rec.claimed_success, usd=rec.usd, seconds=rec.seconds)
        (d / "run.json").write_text(rec.model_dump_json(indent=2))
        return rec
