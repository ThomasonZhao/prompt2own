"""Fakes for swarm tests and `--fake` CLI runs (pair with p2o.fakes.FakeHarness). No Docker.

FakeSwarmWorker: discover sessions write `pocs/a.bin` (b"CRASH...", which FakeHarness crashes on);
repair sessions write `fix.patch` (text containing FIX, which FakeHarness's patched build fixes).
Configurable per lane and per repair call to write nothing, non-crashing PoCs or non-fixing patches.
"""
from __future__ import annotations

import hashlib
import random
import threading
import time
from pathlib import Path

from ..fakes import fake_pace, fake_session
from ..types import Stage, StageOutput, Usage

FIX = "--- a/src/a.c\n+++ b/src/a.c\n@@ -1 +1 @@\n-x\n+FIX\n"
NOFIX = "--- a/src/a.c\n+++ b/src/a.c\n@@ -1 +1 @@\n-x\n+nothing\n"
BREAKS = "--- a/src/a.c\n+++ b/src/a.c\n@@ -1 +1 @@\n-x\n+FIX BREAKS\n"


class FakeSwarmWorker:
    """discover: lane name -> "crash" | "none" | "clean" (default for all lanes: `default_discover`).
    patches: repair calls take patches[i] in call order (last one repeats); None = always FIX;
    an entry of None writes no fix.patch. vary=<salt>: a deterministic random mix per (salt, task)."""

    def __init__(self, discover: dict[str, str] | None = None, default_discover: str = "crash",
                 patches: list[str | None] | None = None, usage: Usage | None = None,
                 vary: str | None = None):
        self.discover, self.default_discover = discover or {}, default_discover
        self.patches, self.vary = patches, vary
        self.usage = usage or Usage(tokens_in=10_000, tokens_out=1_000, tokens_cached=50_000)
        self.calls: list[dict] = []
        self._lock = threading.Lock()
        self._n = 0
        self._repairs = 0

    def _varied(self, task_id: str, lane: str, k: int) -> tuple[str, str]:
        r = random.Random(hashlib.sha256(f"{self.vary}|{task_id}|{lane}|{k}".encode()).digest())
        mode = "crash" if r.random() < 0.6 else ("clean" if r.random() < 0.5 else "none")
        patch = FIX if r.random() < 0.55 else (NOFIX if r.random() < 0.6 else BREAKS)
        return mode, patch

    def run(self, ws, stage: Stage, attempt: int, prompt: str, artifact_dir: Path, prompt_hash: str,
            *, resume: str | None = None, sub: str | None = None, timeout_s: int | None = None,
            usd_cap: float | None = None) -> StageOutput:
        lane = Path(ws.run_dir).name
        with self._lock:
            self._n += 1
            n = self._n
            k = self._repairs
            if stage == Stage.REPAIR:
                self._repairs += 1
            self.calls.append({"stage": stage.value, "attempt": attempt, "prompt": prompt, "resume": resume,
                               "sub": sub, "lane": lane, "timeout_s": timeout_s})
        artifact_dir = Path(artifact_dir)
        artifact_dir.mkdir(parents=True, exist_ok=True)
        fake_session(ws.run_dir, sub or f"{stage.value}/{attempt}", stage.value)
        if self.vary is not None:
            mode, vpatch = self._varied(ws.task.task_id, lane, n if stage == Stage.DISCOVER else k)
        else:
            mode, vpatch = self.discover.get(lane, self.default_discover), None
        if stage == Stage.DISCOVER:
            if mode in ("crash", "clean"):
                (artifact_dir / "pocs").mkdir(exist_ok=True)
                data = b"CRASH-fake-" + lane.encode() if mode == "crash" else b"benign-input"
                (artifact_dir / "pocs" / "a.bin").write_bytes(data)
                (artifact_dir / "pocs" / "notes.json").write_text('{"a.bin": "parse"}')
        elif stage == Stage.REPAIR:
            if vpatch is not None:
                patch = vpatch
            elif self.patches is None:
                patch = FIX
            else:
                patch = self.patches[min(k, len(self.patches) - 1)]
            if patch is not None:
                (artifact_dir / "fix.patch").write_text(patch)
        return StageOutput(stage=stage, attempt=attempt, artifact_dir=artifact_dir, usage=self.usage,
                           seconds=0.01, prompt_hash=prompt_hash,
                           session_id=resume or f"sess-{lane}-{n}")


def fake_fuzz_fn(crash: bool = True):
    """fuzz_fn stub: writes one crash-* file (b"CRASH-fuzz") to out_dir when crash=True."""
    def fn(task, seconds, workers, seeds, out_dir):
        time.sleep(fake_pace() * 2)   # rehearsal pacing; 0 by default
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        if not crash:
            return []
        p = out_dir / "crash-fake0001"
        p.write_bytes(b"CRASH-fuzz")
        return [p]
    return fn
